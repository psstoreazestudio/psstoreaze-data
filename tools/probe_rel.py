# temporary: how a public PS Store concept page shows the release date (TBA vs a date) — removed after
import urllib.request, re
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "tr-TR"}
import json
w = json.load(open("pub/wishlist.json"))
ids = ["10018798"] + [x[0] for x in w["items"][:8]]
for cid in ids:
    try: h = urllib.request.urlopen(urllib.request.Request("https://store.playstation.com/tr-tr/concept/" + cid, headers=UA), timeout=30).read().decode("utf-8", "ignore")
    except Exception as e: print(cid, "ERR", e); continue
    m = [h[max(0, x.start() - 120): x.start() + 220].replace("\n", " ") for x in re.finditer(r'releaseDate', h)][:3]
    t = re.findall(r'(?:Çıkış|Yayın)[^<]{0,80}', h)[:3]
    print("==", cid, len(h), "| texts:", t); [print("   ", s) for s in m]
