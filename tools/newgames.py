# 10.54 new pre-orders and new games in the PlayStation Store (his pick "3"): every morning the store's PS5 game list sorted by
# release date (newest and upcoming first: pre-orders sit at the top) is read for Turkey and Ukraine; games, editions and bundles
# from ~1500 TL are kept; anything not seen before gets today's date → pub/newgames.json. The app shows "🆕 Yeni gələnlər"
# with the new ones marked, so he can make the pre-order poster first.
import json, re, time, os, urllib.request, urllib.parse, datetime, concurrent.futures
HS = "4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35"; CAT = "4cbf39e2-5749-4970-ba81-93a489e4570c"
UA = {"User-Agent": "Mozilla/5.0 Chrome/131", "content-type": "application/json"}
KEEP = ("FULL_GAME", "GAME_BUNDLE", "PREMIUM_EDITION")
def num(t):
    t = re.sub(r"[^\d,.]", "", str(t or ""))
    if not t: return 0
    t = t.replace(".", "").replace(",", ".") if "," in t else t.replace(".", "") if re.search(r"\.\d{3}$", t) else t
    try: return round(float(t), 2)
    except Exception: return 0
def page(loc, off):
    var = {"id": CAT, "pageArgs": {"size": 24, "offset": off}, "sortBy": {"name": "productReleaseDate", "isAscending": False}, "filterBy": [], "facetOptions": []}
    u = "https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s" % (urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    for k in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"x-psn-store-locale-override": loc})), timeout=30).read())["data"]["categoryGridRetrieve"]
        except Exception: time.sleep(2)
    return None
def cover(p):
    for m in p.get("media") or []:
        if m.get("role") == "MASTER" and m.get("url"): return m["url"]
    for m in p.get("media") or []:
        if m.get("type") == "IMAGE" and m.get("url"): return m["url"]
    return ""
def clean(n): return re.sub(r"\s+", " ", re.sub(r"[™®©]", "", str(n or "").replace("\xa0", " "))).strip()
def read(loc, pages=8):
    out = []
    for i in range(pages):
        g = page(loc, i * 24)
        if not g: break
        for p in g.get("products") or []:
            if p.get("storeDisplayClassification") not in KEEP or re.search(r"(?i)\bupgrade\b", p.get("name") or ""): continue
            pr = p.get("price") or {}
            out.append({"id": p.get("id"), "n": clean(p.get("name")), "img": cover(p), "pf": [x for x in (p.get("platforms") or []) if x in ("PS4", "PS5")], "c": p.get("storeDisplayClassification"), "p": num(pr.get("discountedPrice") or pr.get("basePrice"))})
        time.sleep(0.2)
    return out
tr, ua = read("en-TR"), read("uk-UA")
U = {x["id"]: x for x in ua}
today = (datetime.datetime.utcnow() + datetime.timedelta(hours=4)).strftime("%d.%m.%Y")
old = {}; first_run = True
try:
    o = json.load(open("pub/newgames.json")); first_run = False
    old = {x["id"]: x for x in o.get("items", [])}; known = set(o.get("known", []))
except Exception: known = set()
items = []
for x in tr:
    u = U.get(x["id"]) or {}
    seen = old.get(x["id"], {}).get("first") if x["id"] in old else ("" if (first_run or x["id"] in known) else today)
    items.append({"id": x["id"], "n": x["n"], "img": x["img"], "pf": x["pf"], "c": x["c"], "tr": x["p"], "ua": u.get("p", 0), "first": seen})
known |= {x["id"] for x in tr} | {x["id"] for x in ua}
# 11.22 (his wish: pre-orders from the store with name, cover and both prices): each game's release date from its store page
# (kept from the last run when the page is not read), so the app's PS Store "Ön sifarişlər" shows only games not out yet
def rel(pid):
    try:
        h = urllib.request.urlopen(urllib.request.Request("https://store.playstation.com/en-tr/product/" + pid, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"}), timeout=20).read().decode("utf-8", "ignore")
        i = h.find('"id":"' + pid + '"'); seg = h[i:i + 20000] if i >= 0 else h
        m = re.search(r'"releaseDate"\s*:\s*"(\d{4})-(\d{2})-(\d{2})', seg) or re.search(r'"releaseDate"\s*:\s*"(\d{4})-(\d{2})-(\d{2})', h)
        # 11.86.5 (his Lords of the Fallen II Deluxe / Ultimate came with the same name): this product's own edition name too
        e = re.search(r'"Product:' + re.escape(pid) + r'[^"]*":\{[^{}]*?"edition":\{"__typename":"ProductEdition","name":"((?:[^"\\]|\\.)*)"', h)
        if not e: e = re.search(r'"edition":\{"__typename":"ProductEdition","name":"((?:[^"\\]|\\.)*)"\}', h)   # the product's own edition (no features list)
        if not e: e = re.search(r'"edition":\{"__typename":"ProductEdition","name":"((?:[^"\\]|\\.)*)"', seg)
        ED[pid] = json.loads('"' + e.group(1) + '"') if e else ""
        return "%s.%s.%s" % (m.group(3), m.group(2), m.group(1)) if m else ""
    except Exception: return ""
ED = {}
with concurrent.futures.ThreadPoolExecutor(6) as ex: RELS = dict(zip([x["id"] for x in items], ex.map(rel, [x["id"] for x in items])))
now_day = (datetime.datetime.utcnow() + datetime.timedelta(hours=4)).date()
def upcoming(r):
    try: return datetime.datetime.strptime(r, "%d.%m.%Y").date() > now_day
    except Exception: return False
kept = []
for x in items:
    r = RELS.get(x["id"]) or old.get(x["id"], {}).get("rel", "")
    if r: x["rel"] = r
    # 16.12 (his report: «Into the Dead: Our Darkest Days», a 1.299 TL pre-order, was nowhere): the ~1500 TL limit is for games already
    # out; a game not out yet stays at any price from 200 TL (below that: the store's tiny fillers)
    if x["tr"] and x["tr"] < (200 if upcoming(r) else 1500): continue
    kept.append(x)
items = kept
for x in items[:160]:
    ed = ED.get(x["id"]) or old.get(x["id"], {}).get("ed", "")
    if ed and not re.search(r"(?i)^(standard|standart)( edition)?$", ed) and ed.lower() not in x["n"].lower(): x["ed"] = ed
    time.sleep(0.15)
print("editions:", [(x["n"], ED.get(x["id"])) for x in items[:160] if ED.get(x["id"])][:12])
print("release dates:", sum(1 for x in items[:160] if x.get("rel")))
R = {"at": int(time.time() * 1000), "today": today, "items": items[:160], "known": sorted(known)[-4000:]}
print("newgames:", len(items), "new today:", sum(1 for x in items if x["first"] == today), [x["n"] for x in items[:8]])
if items: os.makedirs("pub", exist_ok=True); json.dump(R, open("pub/newgames.json", "w"), ensure_ascii=False, separators=(",", ":"))
