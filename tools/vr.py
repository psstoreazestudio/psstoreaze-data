#!/usr/bin/env python3
# 29.12.2026 (his 12:26 «saytda VR oyunlar bölməsi, tətbiqdə VR oyunları çəkmə; VR 1, VR 2 ayrıca qeyd edilsin»): which products are PS VR / PS VR2 games.
# Only Sony's own words: the notices of the product page (PLAYSTATION_VR_REQUIRED / _ENABLED, CAESAR_HEADSET REQUIRED / OPTIONAL) and Sony's list
# «PlayStation VR2 Games». Nothing is guessed from a name: a name only decides which pages are read first.
# code = v1 + 3 * v2; v1 (PS VR, the PS4 headset) and v2 (PS VR2): 0 no, 1 can be played in it, 2 needed
# → pub/vr.json {at, g: {pid: code}, k: {slug of a site game: code}}; pub/vrs.json {at, k} for the site   → pub/store/vr.json (rows as store.py, 9th field = code)
# bak/vrseen.json: pages read already (short ids), so each run goes on; N pages a run (env VR_N)
import concurrent.futures, json, os, re, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, 'tools')
src = open('tools/online.py', encoding='utf-8').read(); ns = {'__name__': 'x'}; exec(src[:src.rindex('\nmain()')], ns); page, notices, slug, items, PID = (ns[k] for k in ('page', 'notices', 'slug', 'items', 'PID'))
HS = '4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35'; VR2 = '7b0ad209-dadd-4575-9e51-09ccc803deeb'
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "content-type": "application/json"}
def load(p, d):
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return d
def grid(loc, off):
    v = {"id": VR2, "pageArgs": {"size": 100, "offset": off}, "sortBy": {"name": "productReleaseDate", "isAscending": False}, "filterBy": [], "facetOptions": []}
    u = 'https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s' % (urllib.parse.quote(json.dumps(v)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    for k in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(H, **{"x-psn-store-locale-override": loc})), timeout=40).read())['data']['categoryGridRetrieve']
        except Exception as e: err = e; time.sleep(2 + 3 * k)
    print('grid', loc, off, err); return None
def code(N):
    v = {}
    for n in N: v.setdefault(n[0], set()).add(str(n[1]).lower())
    a = 2 if 'true' in v.get('PLAYSTATION_VR_REQUIRED', ()) else 1 if 'true' in v.get('PLAYSTATION_VR_ENABLED', ()) else 0
    c = v.get('CAESAR_HEADSET', ()); b = 2 if 'required' in c else 1 if 'optional' in c else 0
    # both on one page: the notices of several platforms or modes stand together; «can be played without» wins
    if 'required' in c and 'optional' in c: b = 1
    if 'true' in v.get('PLAYSTATION_VR_REQUIRED', ()) and 'false' in v.get('PLAYSTATION_VR_REQUIRED', ()): a = 1
    return a + 3 * b
V = load('pub/vr.json', {}); G = V.get('g') or {}; S = load('bak/vrseen.json', {}); sh = lambda p: re.sub(r'^[A-Z]{2}\d{4}-|_00-', '', p)
cat = {}; con = {}   # this list of Sony holds games («concepts»), each with its own products
for loc in ('en-TR', 'uk-UA'):
    off, tot = 0, None
    while tot is None or off < tot:
        g = grid(loc, off)
        if not g or not (g.get('products') or g.get('concepts')): break
        tot = (g.get('pageInfo') or {}).get('totalCount') or 0; off += 100
        for p in g.get('products') or []: cat[p['id']] = p.get('name')
        for c in g.get('concepts') or []:
            con[str(c.get('id'))] = c.get('name') or ''
            for i in PID.findall(json.dumps(c)): cat.setdefault(i, c.get('name'))
        time.sleep(.3)
print('Sony PS VR2 list:', len(con), 'games', len(cat), 'products')
ST = {k: (load('pub/store/%s.json' % k, {}).get('items') or []) for k in ('game', 'bundle', 'edition')}; rows = [r for k in ST for r in ST[k]]; byid = {r[0]: r for r in rows}
site = {}
for it in items():
    m = PID.search(str(it.get('lgs') or '')) or PID.search(str(it.get('pid') or ''))
    if m: site.setdefault(m.group(0), []).append(it)
pop = {x.get('id'): i for i, x in enumerate(load('pub/deals.json', {}).get('items') or [])}
VN = re.compile(r'\bVR ?2?\b|PSVR|PlayStation.?VR|PS ?VR', re.I); day = int(time.time() // 86400)
nk = lambda n: re.sub(r'[^a-z0-9а-яіїєґ]+', ' ', re.sub(r'[™®©]|\bps ?[45]\b( ?(&|and) ?ps ?5)?', ' ', str(n or '').lower())).strip()
CN = {nk(n) for n in con.values() if nk(n)}; two = {n for n in CN if ' ' in n or len(n) > 6}
# every edition and bundle whose name begins with the name of a game of that list is read first: its own page says what it is
named = [r[0] for r in rows if nk(r[1]) in CN or any(nk(r[1]).startswith(n + ' ') for n in two)]; print('by their names:', len(named))
todo = []; seen = set(todo); N = int(os.environ.get('VR_N', '3500'))
for p in list(site) + list(cat) + named + [r[0] for r in rows if VN.search(r[1])] + sorted([r[0] for r in rows if r[2] & 1], key=lambda i: pop.get(i, 9e9)):
    if len(todo) >= N: break
    if p in seen or sh(p) in S and (day - S[sh(p)] < 45 or not (p in cat or p in site)): continue
    seen.add(p); todo.append(p)
def one(p):
    h = page(p); time.sleep(.25); return p, None if h is None else code(notices(h, p)) if h else 0
t0 = time.time(); n = 0; bad = 0
with concurrent.futures.ThreadPoolExecutor(5) as ex:
    for p, c in ex.map(one, todo):
        if c is None: bad += 1; continue
        n += 1; S[sh(p)] = day
        if c: G[p] = c
        else: G.pop(p, None)
for p in cat:
    if not G.get(p, 0) // 3: G[p] = G.get(p, 0) + 3     # Sony lists it, its page says nothing: «can be played»
left = sum(1 for r in rows if r[2] & 1 and sh(r[0]) not in S)
K = {}
for p, L in site.items():
    c = G.get(p)
    if c:
        for it in L: K[slug(it.get('n') or it.get('t'))] = c; K[slug(it.get('t'))] = c
at = int(time.time() * 1000)
json.dump({'at': at, 'g': G, 'k': K}, open('pub/vr.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump({'at': at, 'k': K}, open('pub/vrs.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))   # the small one, for the site
json.dump(S, open('bak/vrseen.json', 'w'), separators=(',', ':'))
out = []; ua = {r[7]: r for r in rows if len(r) > 7 and isinstance(r[7], str)}; done = set()
for p, c in G.items():
    r = byid.get(p) or ua.get(p)
    if r and r[0] not in done: done.add(r[0]); out.append(r[:7] + [r[7] if len(r) > 7 else 0, c])
# add-ons of the games that need a headset
D = load('pub/store/dlc.json', {}); bg = D.get('bg') or []; tid = {re.search(r'-([A-Z]{4}\d{5})', p).group(1): c for p, c in G.items() if c % 3 == 2 or c // 3 == 2}
dl = [r[:7] + [r[7] if len(r) > 7 else 0, tid[m.group(1)], bg[r[8]] if len(r) > 8 and isinstance(r[8], int) and r[8] < len(bg) else ''] for r in D.get('items') or [] for m in [re.search(r'-([A-Z]{4}\d{5})', r[0])] if m and m.group(1) in tid]
RT = load('pub/ratings.json', {}); rn = lambda r: max([(RT.get(p) or [0, 0])[1] for p in (r[0], r[7]) if isinstance(p, str)] or [0])
out.sort(key=lambda r: (-rn(r), r[1].lower())); dl.sort(key=lambda r: r[1].lower())   # 13.2.2: the best known first (the site's search shows them in this order)
json.dump({'at': at, 'n': len(out) + len(dl), 'items': out + dl}, open('pub/store/vr.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
I = load('pub/store/index.json', {'kinds': {}}); I['kinds']['vr'] = {'n': len(out) + len(dl), 'sale': sum(1 for r in out + dl if (r[5] and r[5][2]) or (r[6] and r[6][2])), 'at': at, 'all': 1}; json.dump(I, open('pub/store/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('pages', n, 'failed', bad, 'in', round(time.time() - t0), 's; PS4 pages left', left, '| VR:', len(G), 'PS VR', sum(1 for c in G.values() if c % 3), 'PS VR2', sum(1 for c in G.values() if c // 3), '| list', len(out), '+', len(dl), 'add-ons | site', len(K), K)
