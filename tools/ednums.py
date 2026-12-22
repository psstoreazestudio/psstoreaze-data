# 22.12.2026 (his pick 42 «Hər nəşrə öz nömrəsi yazılsın»): several posts of one game carried the same PS Store number (Standard's number on
# the Deluxe post), so the Deluxe post was compared with the Standard price. For every number used by more than one post the store is asked for
# all the game's products (sale list, store lists, the game's own concept page) and each post gets the number of ITS edition in «pid».
# Only «pid» is written; the price, the name, the picture, the old «lgs» stay as they are. Not sure = nothing is written, only listed.
#   python3 tools/ednums.py          → pub/ednums.json {"at", "ok": [[post, was, now, store name]], "no": [[post, number, why]]}
#   python3 tools/ednums.py --write  → also puts «pid» into pub/vitrin.json and pub/site.json
import json, os, re, sys, time, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import psx
R = psx.IDRE
def load(p, d):
    try: return json.load(open(os.path.join(ROOT, p)))
    except Exception: return d
def nk(t):
    t = unicodedata.normalize('NFD', str(t or '')); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn').lower()
    t = re.sub(r"[™®©]", '', t).replace('’', "'").replace("'", '')
    return re.sub(r'[^a-z0-9]+', ' ', t).strip()
FILL = r'\b(ps4|ps5|playstation|for|and|the|digital|edition|standard|bundle|version|cross|gen)\b'
WORDS = ('deluxe', 'ultimate', 'premium', 'gold', 'complete', 'definitive', 'vault', 'special', 'goty', 'anniversary', 'legendary', 'enhanced', 'collectors')
def goty(t): return re.sub(r'\bgame of the year\b', 'goty', nk(t))
def core(t): return ' '.join(sorted(set(re.sub(FILL, ' ', goty(t)).split())))       # every word that means something, order aside
def ed(t): w = set(goty(t).split()); return frozenset(x for x in WORDS if x in w)
def isp4(t): return bool(re.search(r'\sPS4\s*$', str(t or ''), re.I))
def names(h):
    """every product of the concept page: {id: (name, edition, class, platforms)}"""
    out = {}
    for m in re.finditer(r'"Product:(' + R.pattern + r')[^"]*":\{', h):
        i, d, k = m.end() - 1, 0, m.end() - 1
        while k < len(h) and k < i + 60000:
            c = h[k]
            if c == '"':
                k += 1
                while k < len(h) and h[k] != '"': k += 2 if h[k] == '\\' else 1
            elif c == '{': d += 1
            elif c == '}':
                d -= 1
                if not d: break
            k += 1
        try: o = json.loads(h[i:k + 1])
        except Exception: continue
        if not o.get('name'): continue
        e = o.get('edition') or {}; q = out.get(m.group(1)) or ('', '', '', [])
        out[m.group(1)] = (o.get('name') or q[0], (e.get('name') if isinstance(e, dict) else '') or q[1], o.get('storeDisplayClassification') or q[2], o.get('platforms') or q[3])
    return out
def posts(V, S):
    L = [('vitrin', g) for g in V.get('games') or []]
    for x in S.get('secs') or []:
        if x.get('k') != 'rev': L += [(x.get('id'), g) for g in x.get('items') or [] if isinstance(g, dict)]
    for k, a in (S.get('extra') or {}).items():
        if isinstance(a, list): L += [('x:' + k, g) for g in a if isinstance(g, dict)]
    return [(w, g) for w, g in L if g.get('t') and not str(g.get('k') or '').startswith(('cur:', 'svc'))]
def num(g):
    m = R.search(str(g.get('pid') or g.get('lgs') or '')); return m.group(0) if m else ''
def choose(title, pool, cur=''):
    """pool {id: (name, edition, class, platforms)} → (id, why)"""
    p4 = isp4(title); t = re.sub(r'\sPS4\s*$', '', title, flags=re.I); want, wed = core(t), ed(t); hit = []
    for i, (n, e, c, pf) in pool.items():
        if c and c not in ('FULL_GAME', 'GAME_BUNDLE', 'PREMIUM_EDITION'): continue
        if re.search(r'(?i)\b(upgrade|trial|demo|beta)\b', n): continue
        full = n if not e or nk(e) in nk(n) else n + ' ' + e
        a = [core(n), core(full)] if not ed(e) or ed(e) == ed(n) else [core(full)]
        if want in a and (wed == ed(full) or wed == ed(n) and not ed(e)): hit.append(i)
    if not hit: return '', 'mağazada bu adla nəşr tapılmadı'
    only5 = [i for i in hit if 'PS5' in (pool[i][3] or []) or not pool[i][3] and '-PPSA' in i]; only4 = [i for i in hit if (pool[i][3] or []) == ['PS4'] or not pool[i][3] and '-CUSA' in i]
    if p4: hit = only4
    elif len(hit) > 1: hit = only5 or hit
    # several left: the very same words → the same game code as the number it has now → the number it has now
    for f in (lambda i: nk(pool[i][0]) == nk(t), lambda i: i.split('_')[0] == cur.split('_')[0], lambda i: i == cur):
        if len(hit) > 1: hit = [i for i in hit if f(i)] or hit
    if len(hit) == 1: return hit[0], ''
    return '', ('PS4 nömrəsi tapılmadı' if not hit else '%d uyğun nömrə var' % len(hit))
def run(write, page=None):
    V, S, D, PC = load('pub/vitrin.json', {}), load('pub/site.json', {}), load('pub/deals.json', {}), load('pub/pricecheck.json', {}).get('items') or {}
    P = posts(V, S); by = {}
    for w, g in P:
        n = num(g)
        if n: by.setdefault(n, []).append(g)
    G = {n: L for n, L in by.items() if len(set(nk(g['t']) for g in L)) > 1}; taken = {n for n in by if n not in G}
    pool0 = {}
    for x in D.get('items') or []: pool0[x['id']] = (x.get('n') or '', '', x.get('c') or '', x.get('pf') or [])
    for k in ('game', 'edition', 'bundle'):
        for r in load('pub/store/%s.json' % k, {}).get('items') or []: pool0.setdefault(r[0], (r[1], '', r[4], [p for b, p in ((1, 'PS4'), (2, 'PS5')) if r[2] & b]))
    for x in load('pub/newgames.json', {}).get('items') or []: pool0.setdefault(x['id'], (x.get('n') or '', x.get('ed') or '', x.get('c') or '', x.get('pf') or []))
    bycore = {}
    for i, v in pool0.items(): bycore.setdefault(core(v[0]), []).append(i)
    ok, no = [], []; page = page or psx.get
    for n, L in G.items():
        cid = (PC.get(n) or {}).get('cid') or ''; pool = {i: pool0[i] for g in L for i in bycore.get(core(re.sub(r'\sPS4\s*$', '', g['t'], flags=re.I)), []) if i.split('-')[0][2:] == n.split('-')[0][2:]}
        for u in ([('concept', cid)] if cid else []) + [('product', n)]:
            h = page('https://store.playstation.com/en-tr/%s/%s' % u); time.sleep(0.4 if page is psx.get else 0)
            for i, v in names(h or '').items():
                q = pool.get(i); pool[i] = (v[0] or (q or [''])[0], v[1], v[2] or (q or ['', '', ''])[2], v[3] or (q or ['', '', '', []])[3])
        got = {}
        for g in L:
            i, why = choose(g['t'], pool, n)
            if not i: i, w2 = choose(g['t'], {k: (v[0], '', v[2], v[3]) for k, v in pool.items()}, n)   # an edition label of the page that says something else: the names alone
            got[g['t']] = (i, why, g)
        for t, (i, why, g) in got.items():
            if i and sum(1 for x in got.values() if x[0] == i) > 1 and len(set(nk(x[2]['t']) for x in got.values() if x[0] == i)) > 1: i, why = '', 'iki post eyni nəşrə düşür'
            if i and i != n and i in taken: i, why = '', 'bu nömrə başqa postdadır'
            if not i: no.append([t, n, why, sorted(set((v[0] + (' / ' + v[1] if v[1] else '') + ' ' + k) for k, v in pool.items()))[:14]]); continue
            if i != n: ok.append([t, n, i, pool[i][0] + (' / ' + pool[i][1] if pool[i][1] else '')])
    M = {(t, w): i for t, w, i, _ in ok}; k = 0
    if write:
        for w, g in P:
            i = M.get((g['t'], num(g)))
            if i: g['pid'] = i; k += 1
        if k:
            for p, o in (('pub/vitrin.json', V), ('pub/site.json', S)): json.dump(o, open(os.path.join(ROOT, p), 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump({'at': int(time.time() * 1000), 'groups': len(G), 'written': k, 'ok': ok, 'no': no}, open(os.path.join(ROOT, 'pub/ednums.json'), 'w'), ensure_ascii=False, indent=0)
    print('shared numbers', len(G), '| found', len(ok), '| not sure', len(no), '| written', k)
    for x in ok: print('OK ', x)
    for x in no: print('NO ', x[:3])
    return ok, no
if __name__ == '__main__': run('--write' in sys.argv)
