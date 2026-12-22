# 22.12.2026 (his pick 23 «Çıxış saatı Bakı vaxtı ilə»): the store page of a game not out yet carries the exact moment it opens, for each store
# (Until Dawn 2: 21:00 UTC in Türkiye, 22:00 UTC in Ukraine) → pub/reltime.json {"at", "g": {pid: [trMs, uaMs]}}. The store does not say when
# the pre-download starts, so nothing is written about it.
import calendar, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import psx
def ms(h):
    m = re.search(r'"releaseDate"\s*:\s*"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d)', h or ''); return calendar.timegm(tuple(map(int, m.groups())) + (0,)) * 1000 if m else 0
def main():
    S = json.load(open('pub/site.json')); ids = [g.get('pid') for x in S['secs'] if x.get('k') == 'pre' for g in x.get('items') or []]
    for g in S.get('secs', []):
        if g.get('k') == 'custom': ids += [i.get('pid') for i in g.get('items') or [] if i.get('d') or i.get('rel')]
    try: ids += [x['id'] for x in json.load(open('pub/newgames.json'))['items'] if re.match(r'\d\d\.\d\d\.\d{4}', x.get('rel') or '') and calendar.timegm((int(x['rel'][6:]), int(x['rel'][3:5]), int(x['rel'][:2]), 23, 0, 0)) > time.time()][:70]
    except Exception: pass
    ids = [i for i in dict.fromkeys(ids) if i and '_00-' in i]
    try: old = json.load(open('pub/reltime.json'))['g']
    except Exception: old = {}
    G = {}; T0 = time.time(); ids = ids[:80]
    for i in ids:
        if time.time() - T0 > 480: # a slow store: what is already known stays
            if i in old and max(old[i]) > time.time() * 1000 - 3 * 864e5: G[i] = old[i]
            continue
        a = [ms(psx.get('https://store.playstation.com/%s/product/%s' % (l, i), tries=2)) for l in ('en-tr', 'uk-ua')]; o = old.get(i) or [0, 0]
        r = [a[0] or o[0], a[1] or o[1]]
        if max(r) > time.time() * 1000 - 3 * 864e5: G[i] = r
        time.sleep(0.3)
    print('release times', len(G), '/', len(ids))
    if G: json.dump({'at': int(time.time() * 1000), 'g': G}, open('pub/reltime.json', 'w'), separators=(',', ':'))
if __name__ == '__main__': main()
