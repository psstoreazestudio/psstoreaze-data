import re, json, urllib.request, urllib.parse, hashlib, os
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}
get=lambda u,h=None: urllib.request.urlopen(urllib.request.Request(u,headers=dict(UA,**(h or {}))),timeout=40).read().decode('utf-8','replace')
h=get('https://store.playstation.com/en-tr/search/uncharted')
srcs=sorted(set(re.findall(r'src="([^"]+\.js)"',h)))
out={'srcs':srcs,'hits':[]}
for s in srcs:
    u=s if s.startswith('http') else 'https://store.playstation.com'+s
    try: t=get(u)
    except Exception as e: continue
    for m in re.finditer(r'[Ss]earch',t):
        pass
    for m in re.finditer(r'(query|fragment) \w*[Ss]earch\w*[^`"]{0,4000}',t):
        out['hits'].append([u, m.group(0)[:4000]])
    for m in re.finditer(r'.{200}sha256Hash.{300}',t): out['hits'].append([u,'SHA '+m.group(0)])
    for m in re.finditer(r'.{150}getSearchResults.{300}',t): out['hits'].append([u,'GSR '+m.group(0)])
    for m in re.finditer(r'.{100}universalSearch.{300}',t): out['hits'].append([u,'US '+m.group(0)])
os.makedirs('tmp/srch',exist_ok=True); json.dump(out,open('tmp/srch/probe.json','w'),indent=1)
