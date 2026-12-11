# 11.86.8 (his 22:09: sort every list by rating too): the PlayStation Store's own player rating (★ average and how many rated) for each
# product — read from its TR store page. Metacritic is not in any data we have; the store's ★ rating is what PS Store shows.
# → pub/ratings.json {id: [avg, count, readAtDay]}. Order: today's sales, best sellers, wishlist, new games, the site's posts, then the
# rest of the catalog; a product is read again after 14 days; at most LIMIT pages a run, 16 at a time.
import json, re, time, os, urllib.request, concurrent.futures as CF
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36", "Accept-Language": "en"}
LIMIT = int(os.environ.get("RT_LIMIT", "3000"))
def load(p, d):
    try: return json.load(open(p))
    except Exception: return d
OUT = load("pub/ratings.json", {}); day = int(time.time() // 86400)
ids = []
add = lambda i: i and re.match(r"^[A-Z]{2}\d{4}-[A-Z]{4}\d{5}_\d\d-[A-Z0-9]{16}$", i) and ids.append(i)
for x in load("pub/deals.json", {}).get("items", []): add(x.get("id"))
T = load("pub/topsell.json", {})
for k in ("tr", "ua"):
    for x in T.get(k, []): add(x.get("id"))
for x in load("pub/newgames.json", {}).get("items", []): add(x.get("id"))
for x in load("pub/wishlist.json", {}).get("pre", []):
    if isinstance(x, dict): add(x.get("id"))
s = load("pub/site.json", {})
for sec in s.get("secs", []):
    for it in sec.get("items", []): add(it.get("pid"))
for it in load("pub/catalog.json", {}).get("items", []):
    if isinstance(it, list) and len(it) > 3: add(it[3])
seen, todo = set(), []
for i in ids:
    if i in seen: continue
    seen.add(i); o = OUT.get(i)
    if not o or day - (o[2] if len(o) > 2 else 0) >= 14: todo.append(i)
todo = todo[:LIMIT]
SR = re.compile(r'"starRating":\{(.{0,400}?)\}')
def read(pid):
    for k in range(3):
        try:
            h = urllib.request.urlopen(urllib.request.Request("https://store.playstation.com/en-tr/product/" + pid, headers=UA), timeout=25).read().decode("utf-8", "ignore")
            i = h.find('"Product:' + pid); seg = h[i:i + 30000] if i >= 0 else h
            m = SR.search(seg) or SR.search(h)
            if not m: return pid, None
            a = re.search(r'"averageRating":([\d.]+)', m.group(1)); c = re.search(r'"totalRatingsCount":(\d+)', m.group(1))
            return pid, [round(float(a.group(1)), 2) if a else 0, int(c.group(1)) if c else 0]
        except Exception:
            time.sleep(3 * (k + 1))
    return pid, None
got = 0
with CF.ThreadPoolExecutor(16) as ex:
    for pid, r in ex.map(read, todo):
        if r is None: OUT.setdefault(pid, [0, 0, day])[2:] = [day]; continue
        OUT[pid] = r + [day]; got += 1
print("ratings: read", len(todo), "with a rating", got, "· total", len(OUT), [(k, v) for k, v in list(OUT.items())[:5]])
json.dump(OUT, open("pub/ratings.json", "w"), separators=(",", ":"))
