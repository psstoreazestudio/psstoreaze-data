import urllib.request, re, json
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36","Accept-Language":"en"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf8','ignore')
    except Exception as e: return "ERR "+str(e)
h=get("https://store.playstation.com/en-tr/search/valorant")
srcs=set(re.findall(r'src="([^"]+\.js)"',h)); print(len(srcs))
seen={}
for s in srcs:
    u=s if s.startswith('http') else 'https://store.playstation.com'+s
    j=get(u)
    for m in re.finditer(r'([a-zA-Z]{6,60})["\']?\s*[,:]\s*[^"\']{0,80}?["\']([0-9a-f]{64})["\']',j):
        seen.setdefault(m.group(1),set()).add(m.group(2))
    for m in re.finditer(r'"?(getSearchResults|metGetAddOns[A-Za-z]*|[a-zA-Z]*AddOn[a-zA-Z]*|[a-zA-Z]*Search[a-zA-Z]*)"?',j):
        pass
    for m in re.finditer(r'.{0,120}(AddOn|addOn|SearchResult).{0,160}',j):
        t=m.group(0)
        if re.search(r'[0-9a-f]{64}',t): print("CTX",t[:300])
for k,v in seen.items():
    if re.search('search|add|concept|product',k,re.I): print(k,v)
print(sorted(seen.keys())[:80])
