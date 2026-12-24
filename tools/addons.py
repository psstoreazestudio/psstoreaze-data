# 12.73 (his 24.12.2026 22:45 «bütün DLC-ləri TR UKR», 22:46 «hamısı olsun, istəyəndə endirimli də seçim»): the store website has no list of
# all add-ons, but it has one for each game (metGetAddOnsByTitleId): every DLC, season pass, costume, map and currency pack, on sale or not.
# Every title number of pub/store/{game,edition,bundle}.json is asked in the Turkish and the Ukrainian store. Full: with store.py (once a week
# and by his button); `quick`: only the titles that had add-ons last time and the newest ones, for the prices on the sale days.
# Output: pub/store/{dlc,currency,map}.json, the same rows as store.py + r[7] the Ukrainian number (or 0) + r[8] = place of the main game's name in "bg";
# pub/store/addt.json: the titles that have add-ons. index.json keeps each kind's own "at" (the app reads only what changed).
import json, os, re, sys, time, threading, urllib.parse, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = os.path.join(ROOT, 'pub/store/')
QUICK = len(sys.argv) > 1 and sys.argv[1] == 'quick'
HS = 'e98d01ff5c1854409a405a5f79b5a9bcd36a5c0679fb33f4e18113c157d4d916'; IMG = 'https://image.api.playstation.com/'
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "content-type": "application/json"}
KIND = {'VIRTUAL_CURRENCY': 'currency', 'MAP': 'map', 'LEVEL': 'map'}
def num(t):
    t = re.sub(r'[^\d,.]', '', str(t or ''))
    if not t: return 0
    t = t.replace('.', '').replace(',', '.') if ',' in t else t.replace('.', '') if re.search(r'\.\d{3}$', t) else t
    try: return round(float(t), 2)
    except Exception: return 0
def clean(n): return re.sub(r'\s{2,}', ' ', re.sub('[™®©]', '', str(n or '').replace('\xa0', ' '))).strip()
def cover(p):
    M = p.get('media') or []
    for role in ('MASTER', 'GAMEHUB_COVER_ART', 'PORTRAIT_BANNER', 'FOUR_BY_THREE_BANNER', 'SCREENSHOT'):
        for m in M:
            if m.get('role') == role and m.get('type') == 'IMAGE' and m.get('url'): return m['url']
    return ''
def base(n):
    n = re.sub(r'\s*[\(\[]?\s*PS4\s*(?:&|and|ve|\+|/|та|и)?\s*(?:PS5)?\s*[\)\]]?|\bPS5\b', ' ', clean(n))
    n = re.sub(r'[-–—:,]?\s*\b(standard|digital|deluxe|ultimate|gold|premium|complete|definitive|launch|cross[- ]gen|game of the year|goty)\b.*$', '', n, flags=re.I)
    n = re.sub(r'\b(edition|bundle)\b.*$', '', n, flags=re.I); return re.sub(r'\s{2,}', ' ', n).strip(' :–—-,') or clean(n)
bad = [0]; lock = threading.Lock()
def ask(t, loc, off=0):
    v = {"npTitleId": t, "pageArgs": {"size": 100, "offset": off}}
    u = 'https://web.np.playstation.com/api/graphql/v1/op?operationName=metGetAddOnsByTitleId&variables=%s&extensions=%s' % (urllib.parse.quote(json.dumps(v)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    for k in range(4):
        try:
            j = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"x-psn-store-locale-override": loc})), timeout=40).read())
            q = (j.get('data') or {}).get('addOnProductsByTitleIdRetrieve')
            if q is None: return ([], 0)
            return (q.get('addOnProducts') or [], (q.get('pageInfo') or {}).get('totalCount') or 0)
        except Exception: time.sleep(1.5 + 4 * k)
    with lock: bad[0] += 1
    return None
def title(a):
    t, loc = a; r = ask(t, loc)
    if r is None: return t, loc, None
    L, n = list(r[0]), r[1]
    while len(L) < n and len(L) < 3000:
        r = ask(t, loc, len(L))
        if not r or not r[0]: break
        L += r[0]
    return t, loc, L
def load(f):
    try: return json.load(open(P + f, encoding='utf8'))
    except Exception: return None
G = {}
for k in ('game', 'edition', 'bundle'):
    for r in (load(k + '.json') or {}).get('items') or []:
        for i in [r[0]] + ([r[7]] if len(r) > 7 and isinstance(r[7], str) else []):
            q = i.split('-')
            if len(q) < 3: continue
            G.setdefault(q[1], (r[1], k))
old = load('addt.json') or {}; T = sorted(G)
if QUICK: h = set(old.get('t') or []); seen = set(old.get('all') or []); T = [t for t in T if t in h or t not in seen]
t0 = time.time(); A, has, fail = {}, set(), 0
with ThreadPoolExecutor(20) as ex:
    for t, loc, L in ex.map(title, [(t, l) for t in T for l in ('en-TR', 'uk-UA')]):
        if L is None: fail += 1; continue
        rk = 'tr' if loc == 'en-TR' else 'ua'
        for p in L:
            if not p or not p.get('id'): continue
            c = p.get('storeDisplayClassification') or 'OTHER'
            if c in ('FULL_GAME', 'GAME_BUNDLE', 'PREMIUM_EDITION', 'DEMO'): continue
            has.add(t); pr = p.get('price') or {}; b, q, free = num(pr.get('basePrice')), num(pr.get('discountedPrice')), bool(pr.get('isFree'))
            if not (b > 0 or q > 0): continue   # a free extra and «Unavailable» are not something he sells
            d = re.sub(r'[^\d]', '', str(pr.get('discountText') or ''))
            a = A.setdefault(p['id'], {'id': p['id'], 'n': '', 'l': '', 'pf': 0, 'img': '', 'c': c, 'tr': 0, 'ua': 0, 'bg': base(G[t][0])})
            if not a['n'] or (rk == 'tr' and a['l'] != 'tr'): a['n'] = clean(p.get('name')); a['l'] = rk
            for x in p.get('platforms') or []: a['pf'] |= 1 if x == 'PS4' else 2 if x == 'PS5' else 0
            if not a['pf']: a['pf'] = 2 if t.startswith('PPSA') else 1
            if not a['img']: a['img'] = cover(p)
            a[rk] = [b or q, q if (q > 0 or free) else b, int(d) if d else 0, 1 if pr.get('isTiedToSubscription') else 0]
print('titles', len(T), 'with add-ons', len(has), 'products', len(A), 'not read', fail, '%.0f s' % (time.time() - t0))
if fail > len(T) * 0.1 or len(A) < 1500: raise SystemExit('too many not read, the old lists stay')
def pkey(a): q = a['id'].split('-'); return (q[0], q[2] if len(q) == 3 else '', a['c'], a['pf'])
TR, UK = {}, {}
for a in A.values():
    if a['tr'] and not a['ua']: k = pkey(a); TR[k] = None if k in TR else a
    elif a['ua'] and not a['tr']: k = pkey(a); UK[k] = None if k in UK else a
n2 = 0
for k, a in TR.items():
    u = UK.get(k)
    if a and u and re.sub(r'\d', '', k[1]) not in ('', 'X'): a['ua'] = u['ua']; a['uaid'] = u['id']; A.pop(u['id'], None); n2 += 1
S = {}
for a in A.values(): S.setdefault(KIND.get(a['c'], 'dlc'), []).append(a)
at = int(time.time() * 1000); idx = load('index.json') or {'at': at, 'kinds': {}}
for k in ('dlc', 'currency', 'map'):
    L = sorted(S.get(k) or [], key=lambda a: (a['bg'].lower(), a['n'].lower())); bg = sorted({a['bg'] for a in L}); ix = {n: i for i, n in enumerate(bg)}
    rows = [[a['id'], a['n'], a['pf'], a['img'][len(IMG):] if a['img'].startswith(IMG) else a['img'], a['c'], a['tr'], a['ua'], a.get('uaid') or 0, ix[a['bg']]] for a in L]
    json.dump({'at': at, 'n': len(rows), 'bg': bg, 'items': rows}, open(P + k + '.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    idx['kinds'][k] = {'n': len(rows), 'sale': sum(1 for r in rows if (r[5] and r[5][2]) or (r[6] and r[6][2])), 'at': at, 'all': 1}
json.dump(idx, open(P + 'index.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
json.dump({'t': sorted(has if not QUICK else has | (set(old.get('t') or []) - set(T))), 'all': sorted(set(G) | set(old.get('all') or []))}, open(P + 'addt.json', 'w'), separators=(',', ':'))
print('paired', n2, {k: idx['kinds'][k] for k in ('dlc', 'currency', 'map')}, {k: os.path.getsize(P + k + '.json') for k in ('dlc', 'currency', 'map')})
try:
    import dln; print('dln', dln.make())   # 25.12: the small list for the order card
except BaseException as e: print('dln', e)
