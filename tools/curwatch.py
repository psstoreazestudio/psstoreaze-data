# 12.64 (his 23.12 14:17, pick 1 «Valyuta endirimi qaçmasın»): the store search shows only a slice of the currency packs, so a sale can be missed.
# Here every game whose currency he sells (site.json a-cur) is opened itself in the TR and the UKR store and each of its packs is read there;
# a pack whose price is under its base price → its own page gives the end date.   scan(site) → [{t, n, reg, packs: [[pid, name, base, now, end, plus]]}]
import json, re, time
from psx import get, lookup, LOC
KNOWN = {'fortnite': 'fortnite', 'valorant': 'valorant', 'fc27': 'ea sports fc 27', 'fc 27': 'ea sports fc 27', 'apex': 'apex legends', 'roblox': 'roblox'}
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
    A, B, seen = [], [], set(); cur = re.compile(r"\b\d[\d.,]*\s*(points?|coins?|credits?|gems?|gold|tokens?|bucks|cash|монет|очк)", re.I)
    for v in caches(h).values():
        if not isinstance(v, dict) or not v.get('id') or not v.get('storeDisplayClassification'): continue
        c = v['storeDisplayClassification']; n = re.sub(r"\s+", " ", re.sub(r"[™®©]", "", v.get('name') or '').replace('\xa0', ' ')).strip(); p = v.get('price') or {}; i = re.sub(r":.*$", "", v['id'])
        if i in seen: continue
        vc = c == 'VIRTUAL_CURRENCY'
        if not vc and not (c.startswith('ADD_ON') and cur.search(n) and not re.search(r"supporter|bundle|edition|starter|season", n, re.I)): continue
        seen.add(i); b, d = num(p.get('basePrice')), num(p.get('discountedPrice') or p.get('basePrice'))
        if b or d: (A if vc else B).append([i, n, b or d, d or b, json.dumps(p.get('serviceBranding') or '')])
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
def scan(site, cat, say=lambda *a: 0):
    R = []
    for pid, L in games(site, cat).items():
        for reg in ('tr', 'ua'):
            its = [it for r, it in L if r == reg]
            if not its: continue
            h = get('https://store.playstation.com/%s/product/%s' % (LOC[reg], pid), 2); P = packs(h); time.sleep(0.6)
            say(pid, reg, None if h is None else len(h), len(P), [(x[1], x[2], x[3], x[4]) for x in P])
            if not P: continue
            S = []
            for i, n, b, d, br in P:
                if not (b > d + 0.009): continue
                q = lookup(i, reg).get(reg) or {}; time.sleep(0.4)
                # a price only for PS Plus members is not a sale for the customer
                if q and q.get('p') and not (q['b'] > q['p'] + 0.009): say('plus only', i, n, b, d, q); continue
                S.append([i, n, b, d, q.get('end') or '', q.get('endAt') or 0])
            for it in its: R.append({'t': it['t'], 'n': it.get('n') or it['t'], 'reg': reg, 'game': pid, 'all': len(P), 'packs': S, 'pr': {x[0]: [x[1], x[2]] for x in P}})
    return R
if __name__ == '__main__':
    J = scan(json.load(open('pub/site.json')), json.load(open('pub/catalog.json'))['items'], print); print(json.dumps([x for x in J if x['packs']], ensure_ascii=False, indent=1))
