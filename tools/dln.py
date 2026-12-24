# 25.12 (12.74): the small list of add-on names → main game (pub/store/dln.json), so that a phone just woken up knows at once that a bought product is a DLC
# without reading the whole 3 MB list. Only the big ones; made from dlc.json and map.json by addons.py, or alone: python3 tools/dln.py
import json, os, re
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pub', 'store') + os.sep
BIG = re.compile(r'season pass|expansion|story|episode|chapter|\bpass\b|upgrade|saga|campaign', re.I)
def big(r): return r[4] in ('ADD_ON_PACK', 'SEASON_PASS', 'EPISODE', 'MAP', 'LEVEL') or bool(BIG.search(r[1])) or (r[4] == 'OTHER' and ((r[5] and r[5][0] >= 350) or (r[6] and r[6][0] >= 300)))
def make():
    G, X, at = {}, [], 0
    for k in ('dlc', 'map'):
        try: j = json.load(open(P + k + '.json', encoding='utf8'))
        except Exception: continue
        at = max(at, j.get('at') or 0)
        for r in j['items']:
            if len(r) > 8 and big(r): X.append([r[1], G.setdefault(j['bg'][r[8]], len(G))])
    if len(X) < 500: raise SystemExit('dln: too few, the old one stays')
    json.dump({'at': at, 'bg': list(G), 'x': X}, open(P + 'dln.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    return len(X)
if __name__ == '__main__': print('dln', make())
