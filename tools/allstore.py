# 30.12 (13.8, his 14:11 «Ps storda olan hər şeyi tanımalıdır»): one small list of everything the PS Store sells (games, editions, bundles, DLC, currency, maps) for the app:
# kind \t consoles (1 PS4, 2 PS5, 3 both) \t number \t name \t picture \t main game of an add-on \t TR price now \t UKR price now \t amount of a currency pack
import json, os, re, time
P = 'pub/store/'; out = {}; K = {'game': 'g', 'edition': 'e', 'bundle': 'b', 'dlc': 'd', 'currency': 'c', 'map': 'm'}
def cl(s): return re.sub(r'\s+', ' ', str(s or '').replace('\t', ' ')).strip()
CUR = re.compile(r'(?i)\b(points?|coins?|credits?|gems?|crystals?|diamonds?|tokens?|gold|platinum|cash|v-?bucks|vc|rubies|doubloons|stars?|shards?|robux|minecoins|tickets?|prisms?|apex|crowns?)\b')
def now(p): return '' if not p or not p[1] else ('%g' % p[1])
def amt(n):
    x = re.sub(r'(?i)\([^)]*(?:\+|bonus)[^)]*\)', ' ', n); x = re.sub(r'(?i)\b(fc|fifa|the show|show|nba 2k|wwe 2k|nhl|pga tour 2k|f1|madden nfl|efootball)[ ™®]*\d{2,4}\b', ' ', x); x = re.sub(r'(?i)\b(2k)\d\d\b', ' ', x); x = re.sub(r'(?<=\d)[ .,\u00a0](?=\d{3}(?!\d))', '', x)
    L = [int(v) for v in re.findall(r'(?<![\w.])\d{2,7}(?!\w)', x)]; return max(L) if L else 0
for f, k in K.items():
    try: d = json.load(open(P + f + '.json'))
    except Exception: continue
    bg = d.get('bg') or []
    for x in d.get('items') or []:
        n = cl(x[1])
        if not n or not x[0] or x[0] in out: continue
        g = bg[x[7]] if k in 'dcm' and len(x) > 7 and isinstance(x[7], int) and 0 <= x[7] < len(bg) else ''
        out[x[0]] = [k, x[2], x[0], n, cl(x[3]), cl(g), now(x[5]), now(x[6]), (amt(n) or '') if k == 'c' or k in 'dm' and CUR.search(n) else '']
try:   # the morning list has the newest names (pre-orders) that the store lists do not have yet
    for x in json.load(open('pub/catalog.json'))['items']:
        if len(x) > 3 and x[3] and x[3] not in out: out[x[3]] = ['g', {'4': 1, '5': 2, '45': 3}.get(str(x[2]), 3), x[3], cl(x[0]), cl(x[1]).replace('https://image.api.playstation.com/', ''), '', '', '', '']
except Exception as e: print('catalog', e)
L = list(out.values())
if len(L) > 20000:   # a broken day never replaces a good list
    open(P + 'all.tsv', 'w', encoding='utf-8').write('\n'.join('\t'.join(str(v) for v in r) for r in L)); json.dump({'at': int(time.time() * 1000), 'n': len(L)}, open(P + 'all.json', 'w'))
print('all store', len(L), {k: sum(1 for r in L if r[0] == k) for k in 'gebdcm'})
