# temporary: where a public PS Store product page lists what an edition contains — removed after
import urllib.request, re, json
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "tr-TR"}
for pid in ["EP0102-PPSA07412_00-RE4GOLDEDITION00", "EP0006-PPSA34015_00-27ULTIMATEBUNDLE"]:
    try: h = urllib.request.urlopen(urllib.request.Request("https://store.playstation.com/tr-tr/product/" + pid, headers=UA), timeout=30).read().decode("utf-8", "ignore")
    except Exception as e: print(pid, "ERR", e); continue
    print("==", pid, len(h))
    for k in ["edition", "features", "\"includes\"", "contains", "Edition\":", "descriptions", "LONG", "compatibilityNotices", "bundle"]:
        ms = [m.start() for m in re.finditer(re.escape(k), h)][:2]
        for i in ms: print("  [" + k + "]", h[max(0, i - 100): i + 400].replace("\n", " "))
