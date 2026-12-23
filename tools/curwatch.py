# 12.64 (his 23.12 14:17, pick 1 «Valyuta endirimi qaçmasın»): the store search shows only a slice of the currency packs, so a sale can be missed.
# Here every game whose currency he sells (site.json a-cur) is opened itself in the TR and the UKR store and each of its packs is read there;
# a pack whose price is under its base price → its own page gives the end date.   scan(site) → [{t, n, reg, packs: [[pid, name, base, now, end, plus]]}]
import json, re, time
from psx import get, lookup, LOC
KNOWN = {'fortnite': 'fortnite battle royale', 'valorant': 'valorant', 'fc27': 'ea sports fc 27', 'fc 27': 'ea sports fc 27', 'apex': 'apex legends', 'roblox': 'roblox'}
def num(t):
    t = re.sub(r"[^\d,.]", "", str(t or ""))
    if not t: return 0
    t = t.replace(".", "").replace(",", ".") if re.search(r",\d{1,2}$", t) else re.sub(r"[.,](?=\d{3}\b)", "", t).replace(",", ".")
    try: return round(float(t), 2)
    except Exception: return 0
def caches(h):
    O = {}
    for m in re.finditer(r'<script id="env:[^"]*" type="application/json">([\s\S]*?)</script>', h or ''):
        try: O.update((json.loads(m.group(1)) or {}).get('cache') or {})
        except Exception: pass
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>([\s\S]*?)</script>', h or '')
    if m:
        try: O.update((json.loads(m.group(1)).get('props') or {}).get('apolloState') or {})
        except Exception: pass
    return O
def packs(h):
    """the same reading as the app's pscParse: the game's own currency, else its add-on packs named «100 Points»"""
    A, B, seen = [], [], set(); cur = re.compile(r"\b\d[\d.,]*\s*(points?|coins?|credits?|gems?|gold|tokens?|bucks|cash|монет|очк|бал)", re.I)
    for v in caches(h).values():
        if not isinstance(v, dict) or not v.get('id') or not v.get('storeDisplayClassification'): continue
        c = v['storeDisplayClassification']; n = re.sub(r"\s+", " ", re.sub(r"[™®©]", "", v.get('name') or '').replace('\xa0', ' ')).strip(); p = v.get('price') or {}; i = re.sub(r":.*$", "", v['id'])
        if i in seen: continue
        vc = c == 'VIRTUAL_CURRENCY'
        if any(x not in ('NONE', '') for x in (p.get('serviceBranding') or [])): continue   # GTA+ and PS Plus prices are not for every customer
        if not vc and not (c.startswith('ADD_ON') and cur.search(n) and not re.search(r"supporter|bundle|edition|starter|season", n, re.I)): continue
        seen.add(i); b, d = num(p.get('basePrice')), num(p.get('discountedPrice') or p.get('basePrice'))
        if b or d: img = ((v.get('boxArt') or {}).get('url')) or next((x.get('url') for x in v.get('media') or [] if x and x.get('url')), ''); (A if vc else B).append([i, n, b or d, d or b, img])
    return A or B
def games(site, cat):
    G = {}
    for sc in site.get('secs', []):
        if sc.get('id') != 'a-cur': continue
        for it in sc.get('items', []):
            m = re.match(r'cur:([A-Z0-9_-]+):(tr|ua)$', it.get('k') or ''); reg = m.group(2) if m else 'ua' if re.search(r'\bUKR$', it.get('t', ''), re.I) else 'tr'; pid = m.group(1) if m else ''
            if not pid:
                w = next((v for k, v in KNOWN.items() if (it.get('t', '') + ' ' + (it.get('n') or '')).lower().find(k) >= 0), '')
                x = next((x for x in cat if w and re.sub(r'[™®©]', '', x[0]).lower().strip().startswith(w)), None); pid = x[3] if x else ''
            if pid: G.setdefault(pid, []).append((reg, it))
    return G
SHARK = (('tiger', 250000), ('bull', 600000), ('great white', 1500000), ('whale', 4250000), ('megalodon', 10000000), ('red shark', 100000))
def amount(n):
    """how much is in the pack: «EA SPORTS FC 27 - FC Points 5900» → 5900, «Whale Shark» → 4 250 000"""
    t = re.sub(r"[™®©]", "", str(n or '')).lower()
    for k, v in SHARK:
        if k in t: return v
    t = re.sub(r"\bfc\s*2\d\b|\bps ?[45]\b|warfare \d|black ops \d+|path of exile 2", " ", t); m = re.search(r"\d{1,3}(?:[.,\s\u202f]\d{3})+|\d+", t); return int(re.sub(r"\D", "", m.group(0))) if m else 0
def scan(site, cat, say=lambda *a: 0):
    """[{t, n, reg, game, ok, sale: [{a, l, id, b, p, end, endAt, img}], more: [{a, for, p}], st: {amount: price}}] — one row for each of his posts"""
    R = []
    for pid, L in games(site, cat).items():
        for reg in ('tr', 'ua'):
            its = [it for r, it in L if r == reg]
            if not its: continue
            h = get('https://store.playstation.com/%s/product/%s' % (LOC[reg], pid), 2); P = packs(h); time.sleep(0.6); say(pid, reg, len(P))
            S, A = [], {}
            for i, n, b, d, img in P:
                a = amount(n)
                if not a: continue
                if a not in A or d < A[a][0]: A[a] = (d, n)
                if not (b > d + 0.009): continue
                q = lookup(i, reg).get(reg) or {}; time.sleep(0.4)
                if q and q.get('p') and not (q['b'] > q['p'] + 0.009): continue   # only for PS Plus members
                S.append({'a': a, 'id': i, 'nm': n, 'b': b, 'p': d, 'end': q.get('end') or '', 'endAt': q.get('endAt') or 0, 'img': img})
            for it in its:
                own = {amount(p.get('a')): p.get('a') for p in it.get('pk') or [] if amount(p.get('a'))}
                # the same money, more coins: a pack he does not sell gives more for the price of one he does (eFootball 1 500 for 1 000)
                more = [] if S else [{'a': a, 'for': own[x], 'p': A[a][0]} for a in A for x in own if a not in own and x in A and a > x and abs(A[a][0] - A[x][0]) < 0.01]
                R.append({'t': it['t'], 'n': it.get('n') or it['t'], 'reg': reg, 'game': pid, 'ok': 1 if P else 0, 'sale': [dict(x, l=own.get(x['a']) or '') for x in S], 'more': more, 'st': {str(a): v[0] for a, v in A.items()}})
    return R
if __name__ == '__main__':
    J = scan(json.load(open('pub/site.json')), json.load(open('pub/catalog.json'))['items'], print); print(json.dumps([{k: v for k, v in x.items() if k != 'st'} for x in J], ensure_ascii=False))
