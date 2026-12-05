# 10.61 official covers (his report: a poster made from a game PAGE screenshot took the browser bar and the wide banner as the
# cover): every PS5 game, edition and bundle of the Turkish store with its official square cover (MASTER) → pub/catalog.json.
# The site's /api/cover finds a game by name there; the app uses that cover instead of cutting one out of the screenshot.
import json, re, time, os, urllib.request, urllib.parse
HS = "4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35"; CAT = "4cbf39e2-5749-4970-ba81-93a489e4570c"
UA = {"User-Agent": "Mozilla/5.0 Chrome/131", "content-type": "application/json"}
KEEP = ("FULL_GAME", "GAME_BUNDLE", "PREMIUM_EDITION")
def page(loc, off):
    var = {"id": CAT, "pageArgs": {"size": 24, "offset": off}, "sortBy": {"name": "productReleaseDate", "isAscending": False}, "filterBy": [], "facetOptions": []}
    u = "https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s" % (urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    for k in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"x-psn-store-locale-override": loc})), timeout=30).read())["data"]["categoryGridRetrieve"]
        except Exception: time.sleep(2)
    return None
def cover(p):
    for role in ("MASTER", "GAMEHUB_COVER_ART"):
        for m in p.get("media") or []:
            if m.get("role") == role and m.get("type") == "IMAGE" and m.get("url"): return m["url"]
    return ""
clean = lambda n: re.sub(r"\s+", " ", re.sub(r"[™®©]", "", str(n or "").replace("\xa0", " "))).strip()
out, seen, off, total = [], set(), 0, None
while total is None or off < min(total, 20000):
    g = page("en-TR", off)
    if not g: break
    total = (g.get("pageInfo") or {}).get("totalCount") or 0
    for p in g.get("products") or []:
        if p.get("storeDisplayClassification") not in KEEP: continue
        n, img = clean(p.get("name")), cover(p)
        if not n or not img or (n.lower(), img) in seen: continue
        seen.add((n.lower(), img)); out.append([n, img, "".join("4" if x == "PS4" else "5" for x in (p.get("platforms") or []) if x in ("PS4", "PS5")), p.get("id") or ""])
    off += 24; time.sleep(0.15)
print("catalog:", len(out), "of", total)
if len(out) > 500: os.makedirs("pub", exist_ok=True); json.dump({"at": int(time.time() * 1000), "items": out}, open("pub/catalog.json", "w"), ensure_ascii=False, separators=(",", ":"))
