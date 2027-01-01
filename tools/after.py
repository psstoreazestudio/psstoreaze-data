#!/usr/bin/env python3
# 28.12.2026 (his picks «Endirimdən sonrakı qiymət», «Eyni pula daha çoxu», «9 yanvardan sonra sayt boş qalmasın») → pub/after.json
#   g: {slug: [TR, UKR]}   the price after the sale, in AZN: Sony's full price (pub/pricecheck.json) put on HIS OWN price curve, that is on what he
#                          asks today for games of the same store price. 0 = not known (no full price, or the store's sale is not the reason).
#   b: {slug: [slug2, …]}  a bigger edition or a bundle that holds the same game; the site itself compares the prices it shows at that moment
#   keep (pub/keep.json, written ONLY with --keep N): the posts that stay after the sale at the full price; the site shows them only when ok is true
import json, re, sys, time, unicodedata, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
J = lambda f: json.load(open('pub/' + f + '.json', encoding='utf-8'))
def slug(n):
    n = unicodedata.normalize('NFD', str(n or '')); n = ''.join(c for c in n if unicodedata.category(c) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', '-', re.sub(r'[™®©]', '', n)).strip('-')[:50] or 'oyun'
def num(x):
    try: v = float(str(x).replace(',', '.')); return v if v > 0 else 0
    except Exception: return 0
def curve(P):
    """his prices by the store's price: medians of neighbours, never falling → a straight line between them"""
    P = sorted(P); K = []; n = 9
    for i in range(0, len(P), n):
        c = P[i:i + n]
        if len(c) < 3 and K: continue
        K.append([sorted(x for x, _ in c)[len(c) // 2], sorted(y for _, y in c)[len(c) // 2]])
    for i in range(1, len(K)): K[i][1] = max(K[i][1], K[i - 1][1])
    def f(p):
        if len(K) < 6 or p <= 0: return 0
        if p <= K[0][0]: return round(K[0][1])
        for (a, u), (b, w) in zip(K, K[1:]):
            if p <= b: return round(u + (w - u) * (p - a) / (b - a)) if b > a else round(w)
        return round(K[-1][1] * p / K[-1][0]) if p <= K[-1][0] * 2.2 else 0
    return f
ED = r'\b(?:digital|standard|deluxe|ultimate|gold|premium|complete|definitive|legendary|special|launch|vault|game of the year|goty|cross[- ]gen(?:eration)?|double|triple)\b|\b(?:edition|bundle|pack|collection|version|ps4|ps5)\b'
RO = {'ii': '2', 'iii': '3', 'iv': '4', 'vi': '6', 'vii': '7', 'viii': '8'}
def words(t):
    t = unicodedata.normalize('NFD', str(t or '').lower()); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn'); t = re.sub(r"[™®©’']", '', t)
    return [RO.get(w, w) for w in re.sub(r'[^a-z0-9]+', ' ', t).split()]
def base(t): return ' '.join(w for w in re.sub(ED, ' ', ' '.join(words(t))).split() if w not in ('the', 'and'))
BIG = [(r'\bstandard\b', 0), (r'\bdefinitive\b|\bcross[- ]?gen', 0), (r'\bdeluxe\b|\bpremium\b|\bspecial\b|\blaunch\b', 2), (r'\bgold\b|\bcomplete\b|\blegendary\b|\bgoty\b|game of the year|\bultimate\b|\bvault\b', 3)]
def rank(t):
    k = ' '.join(words(t)); r = [v for p, v in BIG if re.search(p, k)]; return max(r) if r else 1 if re.search(r'\bbundle\b|\bpack\b|\bcollection\b| \+ ', ' ' + str(t).lower() + ' ') else 0
def pf(g): return set(str(x).lower() for x in (g.get('pf') or []))
def pairs(G):
    """plain post → posts that hold it and more. Same base name with a higher edition, or a bundle whose name or list of games carries it"""
    B = {}
    for a in G:
        ba, ra = base(a.get('n') or a['t']), rank(a['t'] + ' ' + str(a.get('n') or ''))
        if len(ba) < 4 or ra >= 3: continue
        out = []
        for b in G:
            if b is a or (pf(a) and pf(b) and not pf(a) <= pf(b)): continue
            nb = str(b.get('n') or b['t']); bb, rb = base(nb), rank(b['t'] + ' ' + nb)
            if bb == ba and rb > ra: out.append(slug(b['t'])); continue
            # a bundle: «X + Y», «X 1 & 2», «The … Bundle» with the game in his own description (N oyun = more than one)
            multi = re.search(r'\d+', str(b.get('k') or '')) and int(re.search(r'\d+', str(b.get('k')))[0]) > 1 and not re.search(r'_00-', str(b.get('k')))
            if ra == 0 and bb != ba and (bb.startswith(ba + ' ') and re.search(r'\+|&| and ', nb)): out.append(slug(b['t'])); continue
            if ra == 0 and multi and len(ba.split()) >= 3:
                d = b.get('ds') or {}; txt = ' ' + ' '.join(words((d.get('en') or '') if isinstance(d, dict) else '')) + ' '
                if ' ' + ba + ' ' in txt: out.append(slug(b['t']))
        if out: B[slug(a['t'])] = sorted(set(out))
    return B
def build():
    V = J('vitrin'); G = [g for g in V.get('games', []) if g.get('t')]; PC = J('pricecheck').get('items', {}); T = {}
    for p in PC.values(): T.setdefault(p.get('t'), p)
    # 01.01.2027 (his 10:31 «niyə bilinmir»): 26 posts had no store number, one of a newer kind (EB / UB / HB) or another edition's: the same
    # game stands in the store's own sale list under the very same name, its full price is read there
    nk = lambda t: re.sub(r'[^a-z0-9]+', ' ', re.sub(r'\b(ps4|ps5|for)\b', ' ', re.sub(r"[™®©]", '', str(t or '').lower()).replace('’', "'"))).strip()
    try: BYN = {}; [BYN.setdefault(nk(x.get('n')), []).append(x) for x in J('deals').get('items', [])]
    except Exception: BYN = {}
    onsale = lambda p: bool(p) and any(p.get(r) and p[r][1] > 0 and p[r][0] > p[r][1] * 1.08 for r in ('tr', 'ua'))
    for g in G:
        if onsale(T.get(g['t'])): continue
        H = BYN.get(nk(g.get('n') or g['t'])) or []; H = [x for x in H if pf(x) & pf(g)] or H
        if not H: continue
        x = max(H, key=lambda x: len(pf(x) & pf(g))); q = {r: [num(x[r].get('b')), num(x[r].get('p')), 0, 0] if isinstance(x.get(r), dict) else 0 for r in ('tr', 'ua')}
        if onsale(q): T[g['t']] = q
    C = {}
    for r in ('tr', 'ua'): C[r] = curve([(T[g['t']][r][1], num(g.get(r))) for g in G if g['t'] in T and T[g['t']].get(r) and T[g['t']][r][1] > 0 and num(g.get(r))])
    A = {}
    for g in G:
        p = T.get(g['t']); o = []
        for r in ('tr', 'ua'):
            x = p and p.get(r); now = num(g.get(r)); v = C[r](x[0]) if x and now and x[1] > 0 and x[0] > x[1] * 1.08 else 0; o.append(v if v > now else 0)
        if any(o): A[slug(g['t'])] = o
    return V, G, T, A
def main():
    V, G, T, A = build(); O = {'at': int(time.time() * 1000), 'g': A, 'b': pairs(G)}
    json.dump(O, open('pub/after.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print('after', len(A), 'of', len(G), 'pairs', len(O['b'])); old(V, G, A)
KEEPD = 150   # days a game stays in old.json after it left the sale list
def old(V, G, A):
    """01.01.2027 (his pick 101/3): pub/old.json, the games whose sale ended stay open from a link and the search with the price after the sale.
    A game stays here when its post leaves vitrin.json; the site itself drops the ones it sells in another place at that moment"""
    day = int(time.time() // 86400)
    try: O = {slug(x['t']): x for x in J('old').get('items', [])}
    except Exception: O = {}
    for g in G:
        s = slug(g['t']); a = A.get(s)
        if not a:
            if s in O: O[s]['at'] = day
            continue
        x = {q: v for q, v in g.items() if q not in ('to', 'pe', 'trp', 'uap', 'tr', 'ua', 'u', 'vf', 'pl')}
        if a[0]: x['tr'] = str(a[0])
        if a[1]: x['ua'] = str(a[1])
        x['at'] = day; O[s] = x
    L = [x for x in O.values() if day - int(x.get('at') or 0) <= KEEPD]; L.sort(key=lambda x: (-(x.get('pop') if isinstance(x.get('pop'), (int, float)) else 0), x['t']))
    json.dump({'items': L}, open('pub/old.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print('old', len(L))
def keep(n, ok=False):
    """the n most wanted games for the time after the sale: Sony's best sellers of both stores first, then his own popularity mark. One post of a game (the cheapest standing edition)"""
    V, G, T, A = build(); R = {}
    for r in ('tr', 'ua'):
        for x in J('topsell').get(r, []):
            k = base(x.get('n')); R[k] = min(R.get(k, 999), x.get('r') or 999)
    L = [g for g in G if slug(g['t']) in A]; L.sort(key=lambda g: (R.get(base(g.get('n') or g['t']), 999), -(g.get('pop') if isinstance(g.get('pop'), (int, float)) else 0), rank(g['t'])))
    out, seen = [], set()
    for g in L:
        k = (base(g.get('n') or g['t']), 'ps5' in pf(g))
        if k in seen: continue
        seen.add(k); a = A[slug(g['t'])]; x = {q: v for q, v in g.items() if q not in ('to', 'pe', 'trp', 'uap', 'tr', 'ua')}
        if a[0]: x['tr'] = str(a[0])
        if a[1]: x['ua'] = str(a[1])
        out.append(x)
        if len(out) >= n: break
    return {'ok': ok, 'at': int(time.time() * 1000), 'items': out}
if __name__ == '__main__':
    if '--keep' in sys.argv: json.dump(keep(int(sys.argv[sys.argv.index('--keep') + 1])), open(sys.argv[-1], 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    else: main()
