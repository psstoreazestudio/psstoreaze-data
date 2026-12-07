import json, re, urllib.request, urllib.parse, time
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "en"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode("utf-8", "ignore")
    except Exception as e: return "ERR %s" % e
for u in ["https://store.playstation.com/en-tr/product/EP1464-PPSA01923_00-FORTNITETESTING2/add-ons", "https://store.playstation.com/en-tr/concept/228748/add-ons", "https://www.playstation.com/en-tr/games/fortnite/", "https://www.fortnite.com/fortnite-crew-subscription?lang=en-US", "https://www.fortnite.com/fortnite-crew-subscription?lang=tr"]:
    h = get(u); print("==", u, len(h))
    print(" ids:", sorted(set(i for i in re.findall(r'([A-Z]{2}\d{4}-[A-Z0-9]{9}_00-[A-Z0-9]{16})', h))))
    for m in list(re.finditer(r'(?i)crew[^"<]{0,40}', h))[:5]: print("  c:", re.sub(r"\s+"," ",h[max(0,m.start()-150):m.end()+200])[:350])
    for m in list(re.finditer(r'(?i)(TL|₺|TRY|UAH|грн)', h))[:4]: print("  $:", re.sub(r"\s+"," ",h[max(0,m.start()-150):m.end()+60])[:220])
