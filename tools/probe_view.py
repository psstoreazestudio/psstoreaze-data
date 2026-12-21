import json, sys, re
sys.path.insert(0, 'tools')
exec(open('tools/storecamp.py').read().split("LOCS = {")[0])
V = 'df5c14f5-e4cd-11f1-acfb-7aaf57713233'
j = op('getExperience', EXP, {"clientId": "b6de8d4d-bf9b-11ee-ad2a-aea73dc1ea43", "alias": "deals"}, 'tr-tr')
def walk(o):
    if isinstance(o, dict):
        if (o.get('link') or {}).get('target') == V: print('TILE', json.dumps(o)[:3000])
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(j)
import urllib.request
h = urllib.request.urlopen(urllib.request.Request('https://store.playstation.com/tr-tr/pages/deals', headers={"User-Agent": UA["User-Agent"]}), timeout=30).read().decode('utf-8', 'ignore')
for m in re.finditer(V, h): print('HTML', h[max(0, m.start()-300):m.start()+300].replace('\n', ' '))
