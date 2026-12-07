import json, re, urllib.request, urllib.parse, time
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "en"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode("utf-8", "ignore")
    except Exception as e: return "ERR %s" % e
def dump(h, filt=None):
    seen = set()
    for m in re.finditer(r'([A-Z]{2}\d{4}-[A-Z0-9]{9}_00-[A-Z0-9]{16})', h):
        i = m.group(1)
        if i in seen: continue
        seen.add(i); w = h[m.start(): m.start() + 2500]
        n = re.search(r'"name":"([^"]*)"', w); b = re.search(r'"basePrice":"([^"]*)"', w); p = re.search(r'"discountedPrice":"([^"]*)"', w); d = re.search(r'"discountText":"([^"]*)"', w)
        nm = n and n.group(1) or ""
        if filt and not re.search(filt, i + " " + nm, re.I): continue
        print("  ", i, "|", nm, "|", b and b.group(1), "|", p and p.group(1), "|", d and d.group(1))
for loc in ["en-tr", "uk-ua"]:
    for c in ["10008506", "10007950", "228748"]:
        h = get("https://store.playstation.com/%s/concept/%s" % (loc, c)); print("== concept", loc, c, len(h))
        dump(h, None if c != "228748" else "crew|subscr")
    for pid in ["EP1004-PPSA16755_00-GTAPLUS00001T01M", "UP1004-PPSA16755_00-GTAPLUS00001T01M", "EP0001-PPSA15768_00-UBISOFTPLUS1T01M", "UP0001-PPSA15768_00-UBISOFTPLUS1T01M"]:
        h = get("https://store.playstation.com/%s/product/%s" % (loc, pid)); print("== product", loc, pid, len(h)); dump(h)
    h = get("https://www.playstation.com/%s/games/fortnite/" % loc); print("== pscom fortnite", loc, len(h)); dump(h, "crew|subscr")
    for m in re.finditer(r'(?i)fortnite crew', h): print("   ctx:", re.sub(r"\s+", " ", h[max(0,m.start()-200): m.end()+300])[:500]); break
