# 11.47 (his wish 09.12): the app's PS Store section shows EVERYTHING the Turkish (en-TR) and Ukrainian (uk-UA) stores sell, on sale or
# not, by kind: games, bundles, editions (all of them, PS5 + PS4 game lists) and add-ons — DLC, in-game currency, maps, costumes,
# season passes… The PlayStation website lists add-ons only in its "deals" list (it has no list of all add-ons, and add-ons are no
# longer shown on game pages), so add-ons come only while they are on sale.
# Run ONLY by hand (his rule: pulled once, renewed only when he presses "Mağazanı yenilə" in the app) → .github/workflows/store.yml.
# Output: pub/store/<kind>.json, one small file per kind, so the app loads only the kind he opens:
#   {"at": ms, "n": count, "items": [[id, name, pf, img, cls, tr, ua(, uaid)], ...]}  uaid: the Ukrainian store's own number when it differs (11.99.17)
#   pf: 1 = PS4, 2 = PS5, 3 = both; img: cover URL without "https://image.api.playstation.com/"; cls: the store's own type
#   tr / ua: 0 (not in that store) or [base, price, discount%, plus] — price = what the store asks now; plus 1 = the sale is PS Plus-only
import json, os, re, time, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HS = '4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35'
CATS = {'ps5': '4cbf39e2-5749-4970-ba81-93a489e4570c', 'ps4': '44d8bb20-653e-431e-8ad0-c0a365f68d2f', 'deals': '3f772501-f6f8-49b7-abac-874a88ca4897'}
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "content-type": "application/json"}
KIND = {'FULL_GAME': 'game', 'GAME_BUNDLE': 'bundle', 'PREMIUM_EDITION': 'edition', 'VIRTUAL_CURRENCY': 'currency', 'MAP': 'map', 'LEVEL': 'map'}
IMG = 'https://image.api.playstation.com/'
def grid(cid, loc, off, size):
    var = {"id": cid, "pageArgs": {"size": size, "offset": off}, "sortBy": {"name": "productReleaseDate", "isAscending": False}, "filterBy": [], "facetOptions": []}
    u = 'https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s' % (urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    for k in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"x-psn-store-locale-override": loc})), timeout=40).read())['data']['categoryGridRetrieve']
        except Exception: time.sleep(2 + 3 * k)
    return None
def num(t):
    t = re.sub(r'[^\d,.]', '', str(t or ''))
    if not t: return 0
    t = t.replace('.', '').replace(',', '.') if ',' in t else t.replace('.', '') if re.search(r'\.\d{3}$', t) else t
    try: return round(float(t), 2)
    except Exception: return 0
def cover(p):
    M = p.get('media') or []
    for role in ('MASTER', 'GAMEHUB_COVER_ART', 'PORTRAIT_BANNER', 'FOUR_BY_THREE_BANNER', 'SCREENSHOT'):
        for m in M:
            if m.get('role') == role and m.get('type') == 'IMAGE' and m.get('url'): return m['url']
    return ''
def clean(n):
    n = str(n or '').replace('\xa0', ' ').replace('™', '').replace('®', '').replace('©', '')
    return re.sub(r'\s{2,}', ' ', n).strip()
def read(cid, loc):
    out, off, total, size = [], 0, None, 100
    while total is None or off < total:
        g = grid(cid, loc, off, size)
        if g is None and size == 100: size = 24; continue
        if not g: break
        total = (g.get('pageInfo') or {}).get('totalCount') or 0
        ps = g.get('products') or []
        if not ps and size == 100 and off == 0: size = 24; continue
        out.extend(ps); off += size; time.sleep(0.2)
    return out, total
A, log = {}, {}
for loc, rk in (('en-TR', 'tr'), ('uk-UA', 'ua')):
    for name, cid in CATS.items():
        ps, total = read(cid, loc); log[rk + ' ' + name] = '%d / %s' % (len(ps), total)
        for p in ps:
            cls = p.get('storeDisplayClassification') or ''
            pr = p.get('price') or {}
            b, q = num(pr.get('basePrice')), num(pr.get('discountedPrice'))
            free = bool(pr.get('isFree'))
            if not (b > 0 or q > 0 or free): continue
            d = re.sub(r'[^\d]', '', str(pr.get('discountText') or ''))
            a = A.setdefault(p['id'], {'id': p['id'], 'n': '', 'pf': 0, 'img': '', 'c': cls, 'tr': 0, 'ua': 0})
            if rk == 'tr' or not a['n']: a['n'] = clean(p.get('name'))
            for x in p.get('platforms') or []: a['pf'] |= 1 if x == 'PS4' else 2 if x == 'PS5' else 0
            if not a['img']: a['img'] = cover(p)
            a[rk] = [b or q, q if (q > 0 or free) else b, int(d) if d else 0, 1 if pr.get('isTiedToSubscription') else 0]
print(log)
if len(A) < 2000: raise SystemExit('too few (%d), keeping the old lists' % len(A))
# 11.99.17 (his pick 2): (1) the Ukrainian store sells some games under its own number (TR CUSA08630 ↔ UA CUSA08653, the same
# «CODWWIIGOLDED001» after it) — that TR-only row and that UA-only row are one product (the UA number is kept as the 8th field);
# (2) a game on the site (sale list, Oyunlar, Ön sifariş…) that the store's lists do not show (CoD MW Remastered) is read from its own pages
def pkey(a): q = a['id'].split('-'); return (q[0], q[2] if len(q) == 3 else '', a['c'], a['pf'])
T, U = {}, {}
for a in A.values():
    if '_00-' not in a['id']: continue
    if a['tr'] and not a['ua']: k = pkey(a); T[k] = None if k in T else a
    elif a['ua'] and not a['tr']: k = pkey(a); U[k] = None if k in U else a
paired = 0
for k, a in T.items():
    u = U.get(k)
    if not a or not u: continue
    a['ua'] = u['ua']; a['uaid'] = u['id']; del A[u['id']]; paired += 1
print('paired TR + UA numbers:', paired)
try:
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import psx
    R = re.compile(r'(?:EP|UP|HP|JP|EB|UB|HB|JB)\d{4}-[A-Z]{4}\d{5}_00-[A-Z0-9]{16}'); have = set(A) | {a.get('uaid') for a in A.values() if a.get('uaid')}; want = {}
    V = json.load(open(os.path.join(ROOT, 'pub/vitrin.json'))); S = json.load(open(os.path.join(ROOT, 'pub/site.json')))
    for g in (V.get('games') or []) + [i for x in (S.get('secs') or []) for i in (x.get('items') or [])]:
        m = R.search(str(g.get('pid') or g.get('lgs') or ''))
        if m and m.group(0) not in have: want[m.group(0)] = g
    added = 0
    for pid, g in want.items():
        o = psx.lookup(pid); time.sleep(0.3)
        if not (o['tr'] or o['ua']): continue
        row = lambda x: [x['b'], x['p'], x.get('d') or 0, 0] if x else 0
        A[pid] = {'id': pid, 'n': o['name'] or clean(g.get('n') or g.get('t')), 'pf': o['pf'] or (1 if 'PS4' in str(g.get('pf')) else 0) | (2 if 'PS5' in str(g.get('pf')) else 0), 'img': o['img'], 'c': o['cls'] or 'FULL_GAME', 'tr': row(o['tr']), 'ua': row(o['ua'])}
        if o['ua'] and o['ua']['id'] != pid: A[pid]['uaid'] = o['ua']['id']
        added += 1
    print('site games added from their own pages:', added, '/', len(want))
except Exception as e: print('site games: skipped', e)
G = {}
for a in A.values():
    k = KIND.get(a['c'], 'dlc'); img = a['img'][len(IMG):] if a['img'].startswith(IMG) else a['img']
    G.setdefault(k, []).append([a['id'], a['n'], a['pf'], img, a['c'], a['tr'], a['ua']] + ([a['uaid']] if a.get('uaid') else []))
os.makedirs(os.path.join(ROOT, 'pub/store'), exist_ok=True)
at = int(time.time() * 1000); idx = {'at': at, 'kinds': {}}
try: idx['kinds']['vr'] = json.load(open(os.path.join(ROOT, 'pub/store/index.json')))['kinds']['vr']   # tools/vr.py makes this one
except Exception: pass
for k, L in G.items():
    L.sort(key=lambda r: r[1].lower())
    json.dump({'at': at, 'n': len(L), 'items': L}, open(os.path.join(ROOT, 'pub/store/%s.json' % k), 'w'), ensure_ascii=False, separators=(',', ':'))
    idx['kinds'][k] = {'n': len(L), 'sale': sum(1 for r in L if (r[5] and r[5][2]) or (r[6] and r[6][2]))}
json.dump(idx, open(os.path.join(ROOT, 'pub/store/index.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('store:', {k: v['n'] for k, v in idx['kinds'].items()})
