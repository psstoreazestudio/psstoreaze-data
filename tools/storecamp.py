# 11.99.21 (his 12:20–12:22: «PS Store-da 3 aktiv kampaniya var, bizdə 13 görünür, adları da səhv»): the campaigns exactly as the
# PlayStation Store's Deals page shows them (store.playstation.com/<loc>/pages/deals): the page is built from the store's own
# «getExperience» (alias deals); its campaign tiles are the image components that open a category and carry a [CRO] / [PROMO] name
# (the quick links — All PS5 games, Free to play… — do not). Each campaign: its own name and banner in every language, its games
# from the category itself (TR and UKR prices, the Ukrainian store's own numbers paired) and its end date from the games' own pages.
#   → pub/storecamp.json {"at", "list": [{"cat", "act", "ord", "n": {en, tr, uk, ru}, "img": {…}, "cnt": {tr, ua}, "maxd", "end", "endAt",
#                                         "g": [[id, name, img, pf, tr, ua(, uaid)], …]}]}   tr / ua: 0 or [base, price, discount%]
import json, os, re, sys, time, collections, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import psx
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "content-type": "application/json"}
EXP = 'b5078800ed1bdebee9800979f9306abeadc5169030263f7095fe573b12e52270'; GRID = '4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35'
IMG = 'https://image.api.playstation.com/'
# 12.36.2 (his 14:00–14:02: «Ocak endirimi — saytdakı ardıcıllıqla olsun, saytda 3230 oyun var, bizdə 800»): a VIEW tile's own page is read
# with the store's getView (the hash the store's web app uses) — its «see all» category gives the games in the store's own order, all of them
GVIEW = 'beaeeae873a79849b2bf1df0dde1c14cf72d99cd439d9b2c2387f0edc649596c'; EXPID = {}
def op(name, h, var, loc):
    u = 'https://web.np.playstation.com/api/graphql/v1/op?operationName=%s&variables=%s&extensions=%s' % (name, urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": h}})))
    for k in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"x-psn-store-locale-override": loc})), timeout=40).read())
        except Exception: time.sleep((2, 5, 12, 25)[k])
    return None
# 12.24.3 (his 18.12 09:16 «PS Plus-a özəl endirimlər niyə Kampaniya bölməsinə düşməyib»): the store's 4th tile («Ocak İndirimleri» —
# PS Plus early access) carries another kind of name than [CRO] / [PROMO], so it was skipped. Now a campaign tile is also any category
# tile that sits in the same row of tiles as a [CRO] / [PROMO] one (the quick links stay out).
def tiles(loc):
    j = op('getExperience', EXP, {"clientId": "b6de8d4d-bf9b-11ee-ad2a-aea73dc1ea43", "alias": "deals"}, loc); out = []
    try: EXPID[loc] = ((j or {}).get('data') or {}).get('emsExperienceRetrieve', {}).get('id') or ''
    except Exception: pass
    def tile(o):
        if not isinstance(o, dict) or o.get('__typename') != 'EMSImageComponent': return None
        l = o.get('link') or {}; act = (o.get('telemetryData') or {}).get('interactAction') or ''
        # 12.34 (his 21.12 08:56 «yenə səhv göstərirsən»): the January sale tile («Ocak İndirimleri») opens a store VIEW, not a category —
        # it is kept as «view:<id>», its games come from the sale newsale.py found in «All deals» (below)
        if l.get('type') not in ('EMS_CATEGORY', 'EMS_VIEW') or not l.get('target') or 'QUICK_LINK' in act.upper(): return None
        return {'cat': ('view:' if l.get('type') == 'EMS_VIEW' else '') + l.get('target'), 'act': act, 'ord': o.get('ordinal') or 0, 'n': o.get('altText') or '', 'img': o.get('imageUrl') or ''}
    def walk(o):
        if isinstance(o, dict):
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            row = [t for t in (tile(v) for v in o) if t]
            if any(re.match(r'^\[(CRO|PROMO)\]', t['act']) for t in row): out.extend(row)
            for v in o: walk(v)
    if j: walk(j)
    seen = set(); out = [t for t in out if not (t['cat'] in seen or seen.add(t['cat']))]
    return out if j else None
def num(t):
    t = re.sub(r'[^\d,.]', '', str(t or ''))
    if not t: return 0
    t = t.replace('.', '').replace(',', '.') if ',' in t else t.replace('.', '') if re.search(r'\.\d{3}$', t) else t
    try: return round(float(t), 2)
    except Exception: return 0
def cover(p):
    for role in ('MASTER', 'GAMEHUB_COVER_ART', 'PORTRAIT_BANNER', 'FOUR_BY_THREE_BANNER'):
        for m in p.get('media') or []:
            if m.get('role') == role and m.get('type') == 'IMAGE' and m.get('url'): return m['url'][len(IMG):] if m['url'].startswith(IMG) else m['url']
    return ''
def grid(cat, loc):
    out, off, total = [], 0, None
    while total is None or off < total:
        j = op('categoryGridRetrieve', GRID, {"id": cat, "pageArgs": {"size": 100, "offset": off}, "sortBy": None, "filterBy": [], "facetOptions": []}, loc)
        g = j and (j.get('data') or {}).get('categoryGridRetrieve')
        if not g: break
        total = min((g.get('pageInfo') or {}).get('totalCount') or 0, 9000); ps = g.get('products') or []
        if not ps: break
        out.extend(ps); off += 100; time.sleep(0.25)
    # 22.12.2026 (his pick 94 «Kampaniya tamdır?»): Sony says how many games there are — pages that did not come are asked again
    ids = set(p.get('id') for p in out)
    if total and len(ids) < total * 0.985:
        print('incomplete', cat, loc, len(ids), '/', total); time.sleep(8)
        for off in range(0, total, 100):
            if len(ids) >= total * 0.985: break
            j = op('categoryGridRetrieve', GRID, {"id": cat, "pageArgs": {"size": 100, "offset": off}, "sortBy": None, "filterBy": [], "facetOptions": []}, loc)
            for p in (((j or {}).get('data') or {}).get('categoryGridRetrieve') or {}).get('products') or []:
                if p.get('id') and p['id'] not in ids: ids.add(p['id']); out.append(p)
            time.sleep(0.4)
        print('after asking again', len(ids), '/', total)
    GOT[(cat, loc)] = (len(ids), total or 0)
    return out, total or 0
GOT = {}
LOCS = {'en': 'en-tr', 'tr': 'tr-tr', 'uk': 'uk-ua', 'ru': 'ru-ua'}
T = {k: tiles(v) for k, v in LOCS.items()}
print({k: [t['n'] for t in (v or [])] for k, v in T.items()})
if not T['en'] and not T['uk']: raise SystemExit('the store did not answer — keeping the old file')
C = collections.OrderedDict()
for k in ('en', 'tr', 'uk', 'ru'):
    for t in T[k] or []:
        c = C.setdefault(t['cat'], {'cat': t['cat'], 'act': t['act'], 'ord': t['ord'], 'n': {}, 'img': {}, 'in': []})
        c['n'][k] = t['n']; c['img'][k] = t['img']
        st = 'tr' if k in ('en', 'tr') else 'ua'
        if st not in c['in']: c['in'].append(st)
# 12.24.3: a PS Plus-only price (the grid shows the full price + «Save 75%» with the PS_PLUS mark) → [base, PS Plus price, %, 1]
def row(p):
    pr = p.get('price') or {}; b, q = num(pr.get('basePrice')), num(pr.get('discountedPrice')); d = re.sub(r'[^\d]', '', str(pr.get('discountText') or ''))
    if not (b > 0 or q > 0): return 0
    if not d and not pr.get('isTiedToSubscription') and 'PS_PLUS' in (pr.get('upsellServiceBranding') or []):
        m = re.search(r'(\d{1,2})\s*%|%\s*(\d{1,2})', str(pr.get('upsellText') or '')); base = b or q
        if m and base: n = int(m.group(1) or m.group(2)); pp = round(base * (100 - n) / 100, 2); return [base, pp, n, 1] if 0 < pp < base else [base, base, 0]
    return [b or q, q or b, int(d) if d else 0]
def view_cat(vid):
    for loc in ('en-tr', 'tr-tr', 'uk-ua'):
        x = EXPID.get(loc) or EXPID.get('en-tr') or ''
        if not x: continue
        r = op('getView', GVIEW, {"experienceId": x, "viewId": vid}, loc); found = []
        def walk(o):
            if isinstance(o, dict):
                l = o.get('link') if isinstance(o.get('link'), dict) else None
                for d in ([o] + ([l] if l else [])):
                    if d.get('type') == 'EMS_CATEGORY' and d.get('target'): found.append(d['target'])
                if 'Category' in str(o.get('__typename') or '') and o.get('id'): found.append(o['id'])
                for k in ('categoryId', 'catId'):
                    if isinstance(o.get(k), str) and len(o[k]) == 36: found.append(o[k])
                for v in o.values(): walk(v)
            elif isinstance(o, list):
                for v in o: walk(v)
        walk(r); found = list(dict.fromkeys(found)); print('view', vid, loc, 'categories', found[:6])
        best, bt = '', 0
        for cid in found[:6]:
            g = op('categoryGridRetrieve', GRID, {"id": cid, "pageArgs": {"size": 1, "offset": 0}, "sortBy": None, "filterBy": [], "facetOptions": []}, loc)
            t = (((g or {}).get('data') or {}).get('categoryGridRetrieve') or {}).get('pageInfo', {}).get('totalCount') or 0
            if t > 0: best, bt = cid, t; break  # the view's own first «see all» category (its order is the store's)
        if best: print('view', vid, '→ category', best, bt); return best
    return ''
for c in C.values():
    if c['cat'].startswith('view:'):
        try: c['grid'] = view_cat(c['cat'][5:])
        except Exception as e: print('view read failed', e)
OUT = []
for c in [c for c in C.values() if not c['cat'].startswith('view:') or c.get('grid')]:
    G = collections.OrderedDict(); cnt = {}; got = {}; ET = collections.Counter()
    for st, loc in (('tr', 'en-tr'), ('ua', 'uk-ua')):
        if st not in c['in']: continue
        ps, tot = grid(c.get('grid') or c['cat'], loc); cnt[st] = tot; got[st] = GOT.get((c.get('grid') or c['cat'], loc), (0, 0))[0]; print(c['n'].get('en') or c['n'].get('uk'), st, len(ps), '/', tot)
        for p in ps:
            if not p.get('id'): continue
            g = G.setdefault(p['id'], {'id': p['id'], 'n': '', 'img': '', 'pf': 0, 'tr': 0, 'ua': 0, 'c': ''})
            if not g['c']: g['c'] = p.get('storeDisplayClassification') or ''  # 11.99.23: games/editions/bundles first, DLC only when he asks
            if st == 'tr' or not g['n']: g['n'] = re.sub(r'\s{2,}', ' ', str(p.get('name') or '').replace('\xa0', ' ').replace('™', '').replace('®', '')).strip()
            if not g['img']: g['img'] = cover(p)
            for x in p.get('platforms') or []: g['pf'] |= 1 if x == 'PS4' else 2 if x == 'PS5' else 0
            g[st] = row(p)
            try:  # 12.24.3: the grid's own sale end — used when the games' pages give none (PS Plus-only prices)
                et = int(str((p.get('price') or {}).get('endTime') or 0) or 0)
                if g[st] and g[st][2] and et > time.time() * 1000: ET[et] += 1
            except Exception: pass
    # the Ukrainian store's own numbers (TR CUSA08630 ↔ UA CUSA08653, same last part): one game
    pk = lambda g: (g['id'].split('-')[0], g['id'].split('-')[-1], g['pf'])
    Tn, Un = {}, {}
    for g in G.values():
        if '_00-' not in g['id']: continue
        if g['tr'] and not g['ua']: k = pk(g); Tn[k] = None if k in Tn else g
        elif g['ua'] and not g['tr']: k = pk(g); Un[k] = None if k in Un else g
    for k, g in Tn.items():
        u = Un.get(k)
        if g and u: g['ua'] = u['ua']; g['uaid'] = u['id']; del G[u['id']]
    # the end: the most common sale end among its first discounted games, read from their own pages
    ends = collections.Counter()
    for g in [g for g in G.values() if (g['tr'] and g['tr'][2]) or (g['ua'] and g['ua'][2])][:6]:
        for st, loc in (('tr', 'en-tr'), ('ua', 'uk-ua')):
            if g[st] and g[st][2]:
                h = psx.get('https://store.playstation.com/%s/product/%s' % (loc, g.get('uaid') if st == 'ua' and g.get('uaid') else g['id'])) or ''
                o = psx.price_of(h, g.get('uaid') if st == 'ua' and g.get('uaid') else g['id']) if h else None
                if o and o.get('endAt'): ends[o['endAt']] += 1
                break
    endAt = ends.most_common(1)[0][0] if ends else (ET.most_common(1)[0][0] if ET else 0)
    maxd = max([x[2] for g in G.values() for x in (g['tr'], g['ua']) if x] or [0])
    OUT.append({'cat': c['cat'], 'act': c['act'], 'ord': c['ord'], 'n': c['n'], 'img': c['img'], 'in': c['in'], 'cnt': cnt, 'got': got, 'maxd': maxd, 'endAt': endAt, 'end': psx.dmy(endAt) if endAt else '',
                'g': [[g['id'], g['n'], g['img'], g['pf'], g['tr'], g['ua'], g.get('uaid') or '', g.get('c') or ''] for g in G.values()]})
# 12.34: a VIEW tile (no category of its own): its games = the newest sale in pub/campaign.json (newsale.py, Sony's PROMO numbers from the
# games' pages) whose games are not in the category tiles — all its PROMO parts that end on the same day are ONE sale (January: 6 parts)
VIEWS = [c for c in C.values() if c['cat'].startswith('view:') and not c.get('grid')]
if VIEWS:
    try:
        CJ = json.load(open(os.path.join(ROOT, 'pub/campaign.json'))); DJ = {x['id']: x for x in json.load(open(os.path.join(ROOT, 'pub/deals.json'))).get('items', [])}
    except Exception: CJ, DJ = {'list': []}, {}
    have = set(g[0] for c in OUT for g in c['g']) | set(g[6] for c in OUT for g in c['g'] if len(g) > 6 and g[6])
    today = int(time.strftime('%Y%m%d')); ymd = lambda d: int(d[6:10] + d[3:5] + d[0:2]) if re.match(r'^\d\d\.\d\d\.\d{4}$', d or '') else 0
    free = [x for x in CJ.get('list', []) if ymd(x.get('end')) >= today and (x.get('all') or x.get('games'))]
    free = [x for x in free if sum(1 for g in (x.get('all') or x.get('games')) if g.get('id') in have) < 0.5 * len(x.get('all') or x.get('games'))]
    byEnd = collections.Counter()
    for x in free: byEnd[x.get('end')] += len(x.get('all') or x.get('games'))
    used = set()
    for v in sorted(VIEWS, key=lambda c: c['ord']):
        ends = [e for e, _ in byEnd.most_common() if e not in used]
        if not ends: break
        e = ends[0]; used.add(e); parts = [x for x in free if x.get('end') == e]
        G = collections.OrderedDict()
        def pr(o):
            if not isinstance(o, dict) or not (o.get('b') or o.get('p')): return 0
            d = re.sub(r'[^\d]', '', str(o.get('d') or '')); return [o.get('b') or o.get('p'), o.get('p') or o.get('b'), int(d) if d else 0]
        for x in parts:
            for g in x.get('all') or x.get('games'):
                gid = g.get('id')
                if not gid or gid in G: continue
                D = DJ.get(gid) or {}; img = D.get('img') or g.get('img') or ''
                if img.startswith(IMG): img = img[len(IMG):]
                pf = sum(1 if f == 'PS4' else 2 if f == 'PS5' else 0 for f in (D.get('pf') or g.get('pf') or []))
                G[gid] = [gid, D.get('n') or g.get('n') or '', img, pf, pr(D.get('tr')), pr(D.get('ua')), '', D.get('c') or '']
        endAt = max([int(x.get('endAt') or 0) for x in parts] or [0])
        maxd = max([q[2] for g in G.values() for q in (g[4], g[5]) if q] or [0])
        cnt = {'tr': sum(1 for g in G.values() if g[4]), 'ua': sum(1 for g in G.values() if g[5])}
        print('view', v['n'].get('tr') or v['n'].get('en'), 'parts', len(parts), 'games', len(G), 'end', e)
        OUT.append({'cat': v['cat'], 'act': v['act'], 'ord': v['ord'], 'n': v['n'], 'img': v['img'], 'in': v['in'], 'cnt': cnt, 'got': got, 'maxd': maxd, 'endAt': endAt, 'end': e, 'parts': [x.get('id') for x in parts], 'g': list(G.values())})
OUT.sort(key=lambda c: c['ord'])
# his 16:33 (21.12): «Ocak endirimlərinin içində ayın 22-si bitən endirimlər düşüb» — Sony's January «see all» list also holds games
# whose discount now is a Year-End one (ends 22.12); a game that Sony's own PROMO lists show ending BEFORE this campaign, and in no list
# that ends with it, is left out of the campaign (its own sale is shown where it belongs)
try:
    import datetime as _dt
    _C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pub', 'campaign.json')))
    _pd = lambda t: _dt.date(int(t[6:10]), int(t[3:5]), int(t[0:2]))
    for c in OUT:
        if not c.get('end'): continue
        same, early = set(), set()
        for x in _C.get('list', []):
            ids = set(g.get('id') for g in (x.get('all') or x.get('games') or []))
            if x.get('end') == c['end']: same |= ids
            elif x.get('end') and _pd(x['end']) < _pd(c['end']): early |= ids
        drop = early - same
        if drop:
            n0 = len(c['g']); c['g'] = [g for g in c['g'] if g[0] not in drop and not (len(g) > 6 and g[6] in drop)]
            print('dropped earlier-ending', c['n'].get('tr'), n0 - len(c['g']))
except Exception as e: print('early-drop skipped', e)
print('campaigns', [(c['n'].get('tr') or c['n'].get('en'), c['cnt'], c['maxd'], c['end'], len(c['g'])) for c in OUT])
if not OUT: raise SystemExit('no campaigns read — keeping the old file')
p = os.path.join(ROOT, 'pub/storecamp.json')
json.dump({'at': int(time.time() * 1000), 'list': OUT}, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print('written', os.path.getsize(p), 'bytes')
