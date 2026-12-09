# 11.67 (his ask 10.12): the full EA Play and PS Plus Extra / Deluxe catalogues. Every PS5 and PS4 game of the Turkish store is read
# (categoryGridRetrieve, newest first); a game the store marks as included — upsellServiceBranding EA_ACCESS ("EA Play"), or PS_PLUS
# with "Extra" / "Deluxe" — goes to pub/eaplay.json and pub/pscat.json. The first day a game shows up is kept ("new"), so each
# month's additions appear on top of the site's lists by themselves. A game in several platforms' lists is kept once.
import json, re, time, os, html, urllib.request, urllib.parse
HS = "4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35"
CATS = {"PS5": "4cbf39e2-5749-4970-ba81-93a489e4570c", "PS4": "44d8bb20-653e-431e-8ad0-c0a365f68d2f"}
UA = {"User-Agent": "Mozilla/5.0 Chrome/131", "content-type": "application/json"}
KEEP = ("FULL_GAME", "GAME_BUNDLE", "PREMIUM_EDITION")
IMG = "https://image.api.playstation.com/"
clean = lambda n: re.sub(r"\s+", " ", re.sub(r"[™®©]", "", str(n or "").replace("\xa0", " "))).strip()
key = lambda n: re.sub(r"[^a-z0-9]+", " ", re.sub(r"\b(ps4|ps5|ps4 (?:&|and) ps5|standard edition)\b", "", clean(n).lower())).strip()
def page(cat, off, sort="productReleaseDate"):
    var = {"id": cat, "pageArgs": {"size": 24, "offset": off}, "sortBy": {"name": sort, "isAscending": False}, "filterBy": [], "facetOptions": []}
    u = "https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s" % (urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    for k in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"x-psn-store-locale-override": "en-TR"})), timeout=30).read())["data"]["categoryGridRetrieve"]
        except Exception: time.sleep(2 + k * 2)
    return None
def cover(p):
    for role in ("MASTER", "GAMEHUB_COVER_ART", "PORTRAIT_BANNER"):
        for m in p.get("media") or []:
            if m.get("role") == role and m.get("type") == "IMAGE" and m.get("url"): u = m["url"]; return u[len(IMG):] if u.startswith(IMG) else u
    return ""
# the store marks Deluxe's game trials with the same "Deluxe" word as its classics: playstation.com's PS Plus games page lists the
# trials (its A–Z "PS Plus Games List"), so those are kept apart as "trial"
TRIALS = set()
try:
    t = urllib.request.urlopen(urllib.request.Request("https://www.playstation.com/en-tr/ps-plus/games/", headers={"User-Agent": "Mozilla/5.0 Chrome/131", "Accept-Language": "en"}), timeout=40).read().decode("utf-8", "ignore")
    TRIALS = {key(html.unescape(x)) for x in re.findall(r'module-name="PS Plus Games List" data-dtm-label="([^"]+)"', t)}
except Exception as e: print("trials page", e)
print("trials", len(TRIALS))
EA, PX, PD, PT, ok = {}, {}, {}, {}, 0
REL, seq = {}, 0
for pf, cat in CATS.items():
    off, total = 0, None
    while total is None or off < total:
        g = page(cat, off)
        if not g: break
        total = (g.get("pageInfo") or {}).get("totalCount") or 0
        for p in g.get("products") or []:
            if p.get("storeDisplayClassification") not in KEEP: continue
            pr = p.get("price") or {}; br = pr.get("upsellServiceBranding") or []; t = str(pr.get("upsellText") or "")
            if re.match(r"(?i)save|game trial", t): continue
            seq += 1; REL.setdefault(key(clean(p.get("name"))), seq)
            row = [p.get("id"), clean(p.get("name")), cover(p), [x for x in (p.get("platforms") or []) if x in ("PS4", "PS5")]]
            if "EA_ACCESS" in br: EA.setdefault(key(row[1]), row)
            elif "PS_PLUS" in br and re.search(r"(?i)deluxe|premium", t): (PT if key(row[1]) in TRIALS else PD).setdefault(key(row[1]), row)
            elif "PS_PLUS" in br and re.search(r"(?i)extra", t): PX.setdefault(key(row[1]), row)
        off += 24; ok += 1; time.sleep(0.08)
    print(pf, "total", total, "read", off)
if ok < 50 or len(EA) < 10 or len(PX) < 50: raise SystemExit("too little read — keeping the old files (ea %d, extra %d)" % (len(EA), len(PX)))
# 11.67.2 (his ask: sort by popular / most downloaded / newest, filter two players on one screen): the store's own best-selling
# (sales30) and most-downloaded (downloads30) orders, the first 720 of PS5 and PS4 each → a rank; newest = the release order above;
# couch = Co-Optimus local co-op list (pub/couch.json)
def ranks(sort):
    R, n = {}, 0
    for cat in CATS.values():
        for off in range(0, 720, 24):
            g = page(cat, off, sort)
            if not g: break
            for p in g.get("products") or []:
                n += 1; R.setdefault(key(clean(p.get("name"))), n)
            time.sleep(0.08)
    return R
SL, DL = ranks("sales30"), ranks("downloads30")
try: COUCH = {key(x) for x in json.load(open("pub/couch.json")).get("n", [])}
except Exception: COUCH = set()
print("ranks", len(SL), len(DL), "couch", len(COUCH))
for D in (EA, PX, PD, PT):
    for k, r in D.items(): r.extend([REL.get(k, 99999), SL.get(k, 0), DL.get(k, 0), 1 if k in COUCH else 0])
now = int(time.time() * 1000)
def write(path, groups):
    old = json.load(open(path)) if os.path.exists(path) else {}
    first = old.get("first", {}); boot = not first
    out = {}
    for name, D in groups.items():
        L = []
        for k, r in D.items():
            first.setdefault(r[0], 0 if boot else now); L.append(r[:4] + [first[r[0]]] + r[4:])
        L.sort(key=lambda r: (-r[4], r[1].lower())); out[name] = L
    first = {i: v for i, v in first.items() if any(r[0] == i for L in out.values() for r in L)}
    body = dict(out, first=first)
    if {k: old.get(k) for k in body} == body: print(path, "same"); return
    body["at"] = now; json.dump(body, open(path, "w"), ensure_ascii=False, separators=(",", ":")); print(path, {k: len(v) for k, v in out.items()})
write("pub/eaplay2.json", {"items": EA})
write("pub/pscat.json", {"extra": PX, "deluxe": PD, "trial": PT})
