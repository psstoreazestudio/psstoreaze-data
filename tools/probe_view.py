import json, sys, re, urllib.request
sys.path.insert(0, 'tools')
exec(open('tools/storecamp.py').read().split("LOCS = {")[0])
V = 'df5c14f5-e4cd-11f1-acfb-7aaf57713233'; C = 'd9585cb9-0877-4ff7-a6ee-6b83bc535955'
g = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA["User-Agent"]}), timeout=30).read().decode('utf-8', 'ignore')
h = g('https://store.playstation.com/tr-tr/view/%s' % V)
srcs = list(dict.fromkeys(re.findall(r'src="([^"]+\.js)"', h)))
print('scripts', len(srcs))
for s in srcs:
    u = s if s.startswith('http') else 'https://store.playstation.com' + s
    try: js = g(u)
    except Exception as e: print('fail', u, e); continue
    for m in re.finditer(r'.{0,120}(?:[Vv]iew[A-Za-z]*Retrieve|ViewRetrieve|getView|emsView)[^;]{0,300}', js):
        print('HIT', u.split('/')[-1], m.group(0)[:420])
    for m in re.finditer(r'operationName:"([A-Za-z]+)"', js): pass
    names = set(re.findall(r'"([a-zA-Z]+(?:Retrieve|View|Experience)[a-zA-Z]*)"', js))
    if names: print('NAMES', u.split('/')[-1], sorted(names)[:40])
    for m in re.finditer(r'([a-zA-Z]{6,40})[^a-zA-Z]{1,40}([0-9a-f]{64})', js): print('HASH', m.group(1), m.group(2))
