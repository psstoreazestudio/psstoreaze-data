import json, re, urllib.request, urllib.parse, time
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "en"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode("utf-8", "ignore")
    except Exception as e: return "ERR %s" % e
h = get("https://store.playstation.com/en-tr/concept/10008506")
for m in list(re.finditer(r'(?i)price', h))[:6]: print("P:", h[max(0,m.start()-300):m.end()+300].replace("\n"," ")[:600]); print()
h = get("https://store.playstation.com/en-tr/concept/10007950")
for m in list(re.finditer(r'(?i)basePrice', h))[:3]: print("U:", h[max(0,m.start()-400):m.end()+300].replace("\n"," ")[:700]); print()
for loc in ["en-tr", "uk-ua"]:
    h = get("https://store.playstation.com/%s/concept/228748" % loc)
    for m in list(re.finditer(r'(?i)crew', h))[:8]: print("F", loc, ":", h[max(0,m.start()-250):m.end()+250].replace("\n"," ")[:500]); print()
    print("ids:", sorted(set(re.findall(r'([A-Z]{2}\d{4}-[A-Z0-9]{9}_00-[A-Z0-9]{16})', h)))[:60])
