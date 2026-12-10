# 11.77 (his pick 4 "Bənzər oyunlar"): genres of the sale games, read from each product's own store page (en-TR) a few hundred per run,
# most popular first → pub/genres.json {at, g: {id: [genre, …]}, t: {id: tries}}. Run by deals.yml after deals.py; fills up in a few days,
# then only new sale games are read.
import json, os, re, time, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'pub', 'genres.json'); N = int(os.environ.get('GENRES_N', '260'))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "en-US,en;q=0.9"}
try: D = json.load(open(P))
except Exception: D = {'at': 0, 'g': {}, 't': {}}
G, T = D.setdefault('g', {}), D.setdefault('t', {})
deals = json.load(open(os.path.join(ROOT, 'pub', 'deals.json'))).get('items') or []
deals.sort(key=lambda x: x.get('o', 9e9))
todo = [x['id'] for x in deals if x.get('id') and x['id'] not in G and T.get(x['id'], 0) < 3][:N]
def genres(pid):
    h = urllib.request.urlopen(urllib.request.Request('https://store.playstation.com/en-tr/product/' + pid, headers=UA), timeout=25).read().decode('utf-8', 'ignore')
    at = h.find('"id":"' + pid + '"'); seg = h[at:at + 60000] if at >= 0 else h
    m = re.search(r'"localizedGenres":\[([^\]]*)\]', seg) or re.search(r'"localizedGenres":\[([^\]]*)\]', h)
    return list(dict.fromkeys(re.findall(r'"value":"([^"]+)"', m.group(1))))[:4] if m else []
ok = 0
for pid in todo:
    try:
        g = genres(pid)
        if g: G[pid] = g; ok += 1
        else: T[pid] = T.get(pid, 0) + 1
    except Exception: T[pid] = T.get(pid, 0) + 1
    time.sleep(0.3)
live = {x['id'] for x in deals}
for k in [k for k in T if k in G or k not in live]: T.pop(k, None)
D['at'] = int(time.time() * 1000)
json.dump(D, open(P, 'w'), ensure_ascii=False, separators=(',', ':'))
print('genres: read', ok, 'of', len(todo), '| known', len(G))
