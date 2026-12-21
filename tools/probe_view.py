import json, sys, os, re
sys.path.insert(0, 'tools')
src = open('tools/storecamp.py').read().split("LOCS = {")[0]
exec(src)
V = 'df5c14f5-e4cd-11f1-acfb-7aaf57713233'; C = 'd9585cb9-0877-4ff7-a6ee-6b83bc535955'
j = op('getExperience', EXP, {"clientId": "b6de8d4d-bf9b-11ee-ad2a-aea73dc1ea43", "alias": "deals"}, 'tr-tr')
s = json.dumps(j)
print('deals has cat id', C in s, 'view id', V in s)
for m in re.finditer(C, s): print('ctx', s[max(0, m.start()-400):m.start()+100])
for alias in (V,):
    for var in ({"clientId": "b6de8d4d-bf9b-11ee-ad2a-aea73dc1ea43", "viewId": V}, {"clientId": "b6de8d4d-bf9b-11ee-ad2a-aea73dc1ea43", "alias": V}, {"viewId": V}):
        r = op('getExperience', EXP, var, 'tr-tr'); t = json.dumps(r)[:600]; print('var', var, '->', t, C in json.dumps(r))
g = op('categoryGridRetrieve', GRID, {"id": V, "pageArgs": {"size": 5, "offset": 0}, "sortBy": None, "filterBy": [], "facetOptions": []}, 'tr-tr'); print('grid view', json.dumps(g)[:400])
g = op('categoryGridRetrieve', GRID, {"id": C, "pageArgs": {"size": 5, "offset": 0}, "sortBy": None, "filterBy": [], "facetOptions": []}, 'tr-tr'); print('grid cat', [p.get('name') for p in ((g or {}).get('data') or {}).get('categoryGridRetrieve', {}).get('products') or []], ((g or {}).get('data') or {}).get('categoryGridRetrieve', {}).get('pageInfo'))
import urllib.request
for u in ['https://store.playstation.com/tr-tr/view/%s/%s' % (V, C), 'https://store.playstation.com/tr-tr/view/%s' % V]:
    try:
        h = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA["User-Agent"]}), timeout=30).read().decode('utf-8', 'ignore'); print(u, len(h), C in h, re.findall(r'category/([0-9a-f-]{36})', h)[:10])
    except Exception as e: print(u, e)
