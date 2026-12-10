# 11.79 (his ask 10.12 21:18: "manual yoxlama verim, yoxlayıb çıxartsın, slaydı, posteri hazırlasın, oradakı oyunları göstərsin"):
# a quick look for a NEW PS Store sale, started by his button in the app (newsale.yml, a few minutes, not on a timer).
# The Turkish store's "all deals" list (games only) is read; every game whose sale is not in pub/dealseen.json yet is opened and its
# campaign number + end time is read; the new campaigns go to the top of pub/campaign.json with ALL their games (name, cover,
# discount, platforms), so the app can show them and make the slide / poster / channel text. The full deals list (deals.yml) is
# started afterwards by the workflow, as before.
import json, os, re, time, datetime, collections, urllib.request, urllib.parse
HS = "4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35"; CAT = "3f772501-f6f8-49b7-abac-874a88ca4897"   # same as deals.py
KEEP = ("FULL_GAME", "GAME_BUNDLE", "PREMIUM_EDITION")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "content-type": "application/json", "Accept-Language": "en"}
def page(loc, off):
    var = {"id": CAT, "pageArgs": {"size": 24, "offset": off}, "sortBy": {"name": "sales30", "isAscending": False}, "filterBy": [], "facetOptions": []}
    u = "https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s" % (urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    for k in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"x-psn-store-locale-override": loc})), timeout=30).read())["data"]["categoryGridRetrieve"]
        except Exception: time.sleep(2 + 3 * k)
    return None
def get(u):
    for k in range(2):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25).read().decode("utf-8", "ignore")
        except Exception: time.sleep(2)
    return ""
def cover(p):
    for role in ("MASTER", "GAMEHUB_COVER_ART", "PORTRAIT_BANNER"):
        for m in p.get("media") or []:
            if m.get("role") == role and m.get("type") == "IMAGE" and m.get("url"): return m["url"]
    return ""
L, off, total = [], 0, None
while total is None or off < total:
    g = page("en-tr", off)
    if not g: break
    total = (g.get("pageInfo") or {}).get("totalCount") or 0
    for p in g.get("products") or []:
        pr = p.get("price") or {}
        if pr.get("discountText") and p.get("storeDisplayClassification") in KEEP:
            L.append({"id": p.get("id"), "n": p.get("name") or "", "img": cover(p), "d": pr["discountText"].replace("-", "−"), "pf": [x for x in (p.get("platforms") or []) if x in ("PS4", "PS5")]})
    off += 24; time.sleep(0.2)
print("tr deals", len(L), "of", total)
if len(L) < 50: raise SystemExit("store did not answer")
try: SEEN = json.load(open("pub/dealseen.json"))
except Exception: SEEN = {}
NEW = [x for x in L if x["id"] not in SEEN][:400]
print("new sales", len(NEW))
C = collections.OrderedDict()
for x in NEW:
    h = get("https://store.playstation.com/en-tr/product/" + x["id"])
    m = re.search(r'"endTime":"(\d{12,14})"[^{}]*?"applicability":"APPLICABLE","campaignId":"(PROMO-[\w-]+)"', h)
    if not m: continue
    ts = int(m.group(1)); c = C.setdefault(m.group(2), {"id": m.group(2), "ts": collections.Counter(), "games": []})
    c["ts"][ts] += 1; c["games"].append(x); time.sleep(0.1)
p = "pub/campaign.json"; old = json.load(open(p)) if os.path.exists(p) else {"list": [], "first": {}}
first = old.get("first", {}); lst = [c for c in old.get("list", []) if c.get("id") not in C]
today = time.strftime("%d.%m.%Y"); add = []
for c in C.values():
    ts = c["ts"].most_common(1)[0][0]; end = datetime.datetime.utcfromtimestamp(ts / 1000 + 4 * 3600).strftime("%d.%m.%Y")
    first.setdefault(c["id"], today)
    add.append({"id": c["id"], "n": len(c["games"]), "end": end, "endAt": ts, "games": [{"n": g["n"], "id": g["id"]} for g in c["games"][:6]], "all": c["games"][:120], "new": 1})
add.sort(key=lambda c: -c["n"])
print("campaigns", [(c["id"], c["n"], c["end"]) for c in add])
if not add: print("no new campaign"); raise SystemExit(0)
json.dump({"list": add + lst, "first": first, "at": int(time.time() * 1000), "checked": int(time.time() * 1000)}, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
print("written")
