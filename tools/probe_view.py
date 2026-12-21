import json, sys, re, urllib.request
sys.path.insert(0, 'tools')
exec(open('tools/storecamp.py').read().split("LOCS = {")[0])
V = 'df5c14f5-e4cd-11f1-acfb-7aaf57713233'; C = 'd9585cb9-0877-4ff7-a6ee-6b83bc535955'
for u in ['https://store.playstation.com/tr-tr/view/%s' % V, 'https://store.playstation.com/en-tr/view/%s' % V]:
    h = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA["User-Agent"]}), timeout=30).read().decode('utf-8', 'ignore')
    ids = re.findall(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', h)
    print(u, len(h), 'uuids', list(dict.fromkeys(ids))[:30])
    for m in re.finditer(r'(operationName|sha256Hash)[^,]{0,200}', h): print('OP', m.group(0)[:220])
    i = h.find('__NEXT_DATA__'); print('NEXT', h[i:i+1500] if i >= 0 else 'none')
