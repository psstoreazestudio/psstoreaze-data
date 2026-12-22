# 22.12.2026 (his pick 44 «Saytdakı oyunun yeni nəşri»): a Deluxe / Complete / GOTY… edition the store did not have before, of a game that is on
# the site → pub/neweds.json {"at", "items": [{id, n, img, pf, c, tr, ua, of, at}]} and one note; the app makes its card with one tap.
# «New» = the number was in none of our lists until today (pub/store/*, deals, newgames; kept in pub/neweds.json "known" as short hashes).
import json, os, re, sys, time, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alerts, ednums
P = os.path.join(ROOT, 'pub/neweds.json'); load = ednums.load
h = lambda i: '%08x' % zlib.crc32(i.encode())
def base(t):
    t = re.sub(r'\sPS4\s*$', '', str(t or ''), flags=re.I); w = [x for x in ednums.goty(t).split() if x not in ednums.WORDS]
    return ' '.join(re.sub(ednums.FILL, ' ', ' '.join(w)).split())
def main(now=None):
    now = now or int(time.time() * 1000); O = load('pub/neweds.json', {}); known = set(O.get('known') or []); first = not known
    V, S = load('pub/vitrin.json', {}), load('pub/site.json', {}); own, on, tt = {}, set(), set()
    for w, g in ednums.posts(V, S):
        b = base(g['t']); tt |= {ednums.core(g['t']), ednums.core(g.get('n'))}; on.add(ednums.num(g))
        if len(b) >= 3: own.setdefault(b, g.get('n') or g['t'])
    allx = {}
    for x in (load('pub/newgames.json', {}).get('items') or []): allx[x['id']] = {'id': x['id'], 'n': x['n'] if not x.get('ed') else x['n'] + ' ' + x['ed'], 'img': x.get('img') or '', 'pf': x.get('pf') or [], 'c': x.get('c') or '', 'tr': x.get('tr') or 0, 'ua': x.get('ua') or 0}
    for x in (load('pub/deals.json', {}).get('items') or []): allx[x['id']] = {'id': x['id'], 'n': x['n'], 'img': x.get('img') or '', 'pf': x.get('pf') or [], 'c': x.get('c') or '', 'tr': (x.get('tr') or {}).get('p') or 0, 'ua': (x.get('ua') or {}).get('p') or 0}
    st = set()
    for k in ('game', 'edition', 'bundle'):
        for r in load('pub/store/%s.json' % k, {}).get('items') or []:
            st.add(r[0]); p = lambda q: q[1] if q else 0
            allx.setdefault(r[0], {'id': r[0], 'n': r[1], 'img': r[3] if r[3].startswith('http') else 'https://image.api.playstation.com/' + r[3], 'pf': [q for b, q in ((1, 'PS4'), (2, 'PS5')) if r[2] & b], 'c': r[4], 'tr': p(r[5]), 'ua': p(r[6])})
    new = []
    if not first:
        for i, x in allx.items():
            if h(i) in known or i in on or x['c'] not in ('FULL_GAME', 'GAME_BUNDLE', 'PREMIUM_EDITION') or re.search(r'(?i)\b(upgrade|trial|demo|beta)\b', x['n']): continue
            if ednums.core(x['n']) in tt or not ednums.ed(x['n']) or not (x['tr'] or x['ua']): continue
            o = own.get(base(x['n']))
            if o: new.append(dict(x, of=o, at=now))
    keep = [x for x in O.get('items') or [] if now - x['at'] < 30 * 864e5 and x['id'] not in on and x['id'] not in {y['id'] for y in new}]
    out = {'at': now, 'items': (new + keep)[:60], 'known': sorted(known | {h(i) for i in allx})}
    if not first and not new and len(out['known']) == len(known) and len(keep) == len(O.get('items') or []): print('neweds: nothing new'); return []
    json.dump(out, open(P, 'w'), ensure_ascii=False, separators=(',', ':'))
    if new: alerts.put('neweds', 'Saytdakı oyunun yeni nəşri çıxıb' if len(new) == 1 else 'Saytdakı %d oyunun yeni nəşri çıxıb' % len(new), '\n'.join(x['n'] for x in new[:6]), 'neweds', 1)
    print('neweds: known', len(out['known']), 'new', [x['n'] for x in new]); return new
if __name__ == '__main__': main()
