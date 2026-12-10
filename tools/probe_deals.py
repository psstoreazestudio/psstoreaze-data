# temporary: what the PS Store "Fırsatlar" (deals) page holds — removed after
import urllib.request, re, json
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "tr-TR"}
for u in ["https://store.playstation.com/tr-tr/pages/deals", "https://store.playstation.com/tr-tr/pages/latest"]:
    try: h = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf-8", "ignore")
    except Exception as e: print("ERR", u, e); continue
    print("==", u, len(h))
    for m in re.finditer(r'<script id="([^"]+)" type="application/json">(.{0,200})', h): print("script", m.group(1), m.group(2)[:150])
    nd = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', h, re.S)
    if nd:
        J = json.loads(nd.group(1)); s = json.dumps(J)
        print("next len", len(s)); ap = J.get("props", {}).get("apolloState") or {}
        print("apollo keys", len(ap), list(ap)[:40])
        for k, v in list(ap.items())[:400]:
            if isinstance(v, dict) and any(x in k for x in ("Category", "Hero", "Tile", "Banner", "Strand", "Link", "Media", "Page", "View")):
                print("K", k, json.dumps(v)[:600])
    for m in re.finditer(r'category/([0-9a-f-]{36})', h): pass
    print("cats", sorted(set(re.findall(r'category/([0-9a-f-]{36})', h)))[:30])
    print("imgs", sorted(set(re.findall(r'https://image\.api\.playstation\.com/[^"\\? ]+', h)))[:30])
