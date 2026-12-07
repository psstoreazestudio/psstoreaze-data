import json, re, urllib.request, urllib.parse, time
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "en"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode("utf-8", "ignore")
    except Exception as e: return "ERR %s" % e
for loc in ["en-tr", "uk-ua"]:
    for q in ["GTA+", "Fortnite Crew", "Ubisoft+ Classics", "Ubisoft+"]:
        h = get("https://store.playstation.com/%s/search/%s" % (loc, urllib.parse.quote(q)))
        print("==", loc, q, len(h))
        seen = set()
        for m in re.finditer(r'"id":"([A-Z]{2}\d{4}-[A-Z0-9]{9}_00-[A-Z0-9]{16})"', h):
            i = m.group(1)
            if i in seen: continue
            seen.add(i); w = h[m.start(): m.start() + 1500]
            n = re.search(r'"name":"([^"]*)"', w); b = re.search(r'"basePrice":"([^"]*)"', w); p = re.search(r'"discountedPrice":"([^"]*)"', w); c = re.search(r'"localizedStoreDisplayClassification":"([^"]*)"', w)
            print(" ", i, "|", n and n.group(1), "|", b and b.group(1), "|", p and p.group(1), "|", c and c.group(1))
        for m in re.finditer(r'/concept/(\d+)', h): pass
        print("  concepts:", sorted(set(re.findall(r'"id":"(\d{6,8})","__typename":"Concept"', h)))[:15])
