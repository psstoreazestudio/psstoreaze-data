# 11.26 (his pick: "5, both TR and UKR"): the best sellers of the Turkish and the Ukrainian PS Store (sorted by the last 30 days'
# sales), the first 120 of each, with both stores' prices → pub/topsell.json. The app's PS Store "Çox satılanlar" shows them and
# marks the ones not on the site yet; one tap makes their cards.
import json, re, time, urllib.request, urllib.parse
HS = "4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35"; CAT = "4cbf39e2-5749-4970-ba81-93a489e4570c"
KEEP = ("FULL_GAME", "GAME_BUNDLE", "PREMIUM_EDITION")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "content-type": "application/json"}
def num(t):
    t = re.sub(r"[^\d,.]", "", str(t or ""))
    if not t: return 0
    t = t.replace(".", "").replace(",", ".") if "," in t else t
    try: return round(float(t), 2)
    except Exception: return 0
def page(loc, off):
    var = {"id": CAT, "pageArgs": {"size": 24, "offset": off}, "sortBy": {"name": "sales30", "isAscending": False}, "filterBy": [], "facetOptions": []}
    u = "https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s" % (urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    for k in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"x-psn-store-locale-override": loc})), timeout=30).read())["data"]["categoryGridRetrieve"]
        except Exception: time.sleep(2 + 3 * k)
    return None
def cover(p):
    for m in p.get("media") or []:
        if m.get("role") == "MASTER" and m.get("url"): return m["url"]
    for m in p.get("media") or []:
        if m.get("type") == "IMAGE" and m.get("url"): return m["url"]
    return ""
clean = lambda n: re.sub(r"\s+", " ", re.sub(r"[™®©]", "", str(n or "").replace("\xa0", " "))).strip()
def read(loc, pages=6):
    out = []
    for i in range(pages):
        g = page(loc, i * 24)
        if not g: break
        for p in g.get("products") or []:
            if p.get("storeDisplayClassification") not in KEEP or re.search(r"(?i)\bupgrade\b", p.get("name") or ""): continue
            pr = p.get("price") or {}; v = num(pr.get("discountedPrice") or pr.get("basePrice"))
            if v <= 0: continue
            out.append({"id": p.get("id"), "n": clean(p.get("name")), "img": cover(p), "pf": [x for x in (p.get("platforms") or []) if x in ("PS4", "PS5")], "c": p.get("storeDisplayClassification"), "p": v, "d": pr.get("discountText") or ""})
        time.sleep(0.2)
    return out[:120]
tr, ua = read("en-TR"), read("uk-UA")
T, U = {x["id"]: x for x in tr}, {x["id"]: x for x in ua}
# the Ukrainian store gives Ukrainian names: the English one from the Turkish list or the catalogue (same product id) when known
EN = {}
try:
    for c in json.load(open("pub/catalog.json")).get("items", []):
        if len(c) > 3 and c[3]: EN[c[3]] = c[0]
except Exception: pass
# 11.26.1 (his rule: "names only from the TR store, in English; UKR only for prices"): a Ukrainian best seller not in the Turkish
# list or the catalogue gets its name from its Turkish (en-tr) store page; only if Turkey does not sell it, from the English (en-gb) one
def page_name(pid, loc):
    try:
        h = urllib.request.urlopen(urllib.request.Request("https://store.playstation.com/%s/product/%s" % (loc, pid), headers={"User-Agent": UA["User-Agent"]}), timeout=20).read().decode("utf-8", "ignore")
        m = re.search(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, re.S)
        if m:
            j = json.loads(m.group(1)); n = j.get("name") if isinstance(j, dict) else None
            if n: return clean(n)
        m = re.search(r"<title>(.*?)</title>", h, re.S)
        return clean(re.sub(r"\s*\|.*$", "", m.group(1))) if m and "PlayStation" not in m.group(1)[:20] else ""
    except Exception: return ""
for x in ua:
    if x["id"] in T or x["id"] in EN: continue
    n = page_name(x["id"], "en-tr") or page_name(x["id"], "en-gb")
    if n: EN[x["id"]] = n
    time.sleep(0.15)
def row(x, k):
    a, b = T.get(x["id"]) or {}, U.get(x["id"]) or {}
    return {"id": x["id"], "n": a.get("n") or EN.get(x["id"]) or x["n"], "img": x["img"], "pf": x["pf"], "c": x["c"], "r": k + 1, "tr": a.get("p", 0), "trd": a.get("d", ""), "ua": b.get("p", 0), "uad": b.get("d", "")}
out = {"tr": [row(x, k) for k, x in enumerate(tr)], "ua": [row(x, k) for k, x in enumerate(ua)]}
print("tr", len(out["tr"]), [x["n"] for x in out["tr"][:8]]); print("ua", len(out["ua"]), [x["n"] for x in out["ua"][:8]])
if len(out["tr"]) < 20 or len(out["ua"]) < 20: raise SystemExit("too few — keeping the old file")
out["at"] = int(time.time() * 1000); json.dump(out, open("pub/topsell.json", "w"), ensure_ascii=False, separators=(",", ":"))
