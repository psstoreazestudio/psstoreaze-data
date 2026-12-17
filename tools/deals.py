# 10.49.1 PS Store sale list for the app's "📥 PS Store" section: the stores' own "all deals" category (~4700 items) in the Turkish
# store read in ENGLISH (en-TR, his wish) and the Ukrainian store (uk-UA); only games, game bundles and game editions
# (FULL_GAME / GAME_BUNDLE / PREMIUM_EDITION — no DLC, maps, add-ons, currency); name, PS4 / PS5, cover, discount, the store's old
# and sale price (he asked to see them at the real rate) → pub/deals.json. Run by .github/workflows/deals.yml.
import json, os, re, time, urllib.request, urllib.parse, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HS = '4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35'; CAT = '3f772501-f6f8-49b7-abac-874a88ca4897'
KEEP = ('FULL_GAME', 'GAME_BUNDLE', 'PREMIUM_EDITION')
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "content-type": "application/json"}
def page(loc, off):
    var = {"id": CAT, "pageArgs": {"size": 24, "offset": off}, "sortBy": {"name": "sales30", "isAscending": False}, "filterBy": [], "facetOptions": []}
    u = 'https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s' % (urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    for k in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"x-psn-store-locale-override": loc})), timeout=30).read())['data']['categoryGridRetrieve']
        except Exception as e: time.sleep(2 + 3 * k)
    return None
def num(t):
    # '5.499,00 TL' / 'UAH 3 999,00' → 5499.0 / 3999.0
    t = re.sub(r'[^\d,.]', '', str(t or ''))
    if not t: return 0
    t = t.replace('.', '').replace(',', '.') if ',' in t else t.replace('.', '') if re.search(r'\.\d{3}$', t) else t
    try: return round(float(t), 2)
    except Exception: return 0
def cover(p):
    M = p.get('media') or []
    for role in ('MASTER', 'GAMEHUB_COVER_ART', 'PORTRAIT_BANNER', 'FOUR_BY_THREE_BANNER'):
        for m in M:
            if m.get('role') == role and m.get('type') == 'IMAGE' and m.get('url'): return m['url']
    return ''
# 12.21.1 (his 17.12 23:46): a sale for everyone AND a bigger PS Plus price on top — the grid says it as upsellServiceBranding PS_PLUS +
# "Save N%". N bigger than the sale's own % = the PS Plus price is N% off the full price; otherwise N% more off the sale price.
def plus_extra(pr):
    try:
        if pr.get('isTiedToSubscription') or 'PS_PLUS' not in (pr.get('upsellServiceBranding') or []): return None
        m = re.search(r'(\d{1,2})\s*%', str(pr.get('upsellText') or '')); b, p = num(pr.get('basePrice')), num(pr.get('discountedPrice'))
        if not m or not b or not p: return None
        n = int(m.group(1)); d = int(re.sub(r'\D', '', str(pr.get('discountText') or '')) or 0)
        pp = round(b * (100 - n) / 100, 2) if n > d else round(p * (100 - n) / 100, 2)
        return pp if 0 < pp < p else None
    except Exception: return None
def store(loc):
    out, off, total = [], 0, None
    while total is None or off < total:
        g = page(loc, off)
        if not g: break
        total = (g.get('pageInfo') or {}).get('totalCount') or 0
        for p in g.get('products') or []:
            pr = p.get('price') or {}
            if not pr.get('discountText') or pr.get('isFree') or p.get('storeDisplayClassification') not in KEEP: continue
            out.append({'id': p.get('id'), 'n': p.get('name') or '', 'pf': [x for x in (p.get('platforms') or []) if x in ('PS4', 'PS5')], 'd': pr['discountText'].replace('%', '').replace('-', '−') + '%', 'img': cover(p), 'c': p.get('storeDisplayClassification') or '', 'ps': bool(pr.get('isTiedToSubscription')), 'b': num(pr.get('basePrice')), 'p': num(pr.get('discountedPrice')), 'pp': plus_extra(pr)})
        off += 24; time.sleep(0.25)
    return out, total
import re
CYR = re.compile('[\u0400-\u04FF]')
def clean(n):
    n = str(n or '').replace('\xa0', ' ').replace('™', '').replace('®', '').replace('©', '')
    n = re.sub(r'\s*[\(\[]\s*(PS4|PS5|PlayStation\s*[45]?)[^\)\]]*[\)\]]\s*$', '', n, flags=re.I)
    n = re.sub(r'\s*[-–—:]?\s*(PS4\s*(&|ve|та|and|и|/|\+)\s*PS5|PS5\s*(&|ve|та|and|и|/|\+)\s*PS4|PS4|PS5)\s*$', '', n, flags=re.I)
    return re.sub(r'\s{2,}', ' ', n).strip(' -–—:')
tr, ttr = store('en-TR'); ua, tua = store('uk-UA')
print('tr', len(tr), 'of', ttr, '| ua', len(ua), 'of', tua)
if len(tr) + len(ua) < 20: raise SystemExit('too few, keeping the old list')
A = {}
for k, src in (('tr', tr), ('ua', ua)):
    for x in src:
        a = A.setdefault(x['id'], {'id': x['id'], 'n': x['n'], 'pf': x['pf'], 'img': x['img'], 'c': x['c'], 'tr': '', 'ua': '', 'o': len(A)})
        a[k] = {'d': x['d'], 'b': x['b'], 'p': x['p']}
        if x['ps']: a[k]['ps'] = 1
        if x.get('pp'): a[k]['pp'] = x['pp']
        if k == 'ua': a['nua'] = x['n']
        if k == 'tr': a['ntr'] = x['n']
        if not a['img']: a['img'] = x['img']
        a['pf'] = sorted(set(a['pf']) | set(x['pf']))
items = sorted(A.values(), key=lambda a: a['o'])
for a in items:
    a.pop('o', None); nua, ntr = a.pop('nua', ''), a.pop('ntr', '')
    # the English name from the Turkish store (en-TR); a Ukraine-only game keeps its Ukrainian-store name; platform words and ™ are cut
    a['n'] = clean(ntr or nua)
# 11.48 (his wish): when each sale first came to the list ("f", ms), so the app can show the new ones first and mark them for 3 days.
# pub/dealseen.json keeps {id: first seen}; the first run takes every sale already there as old (0), so only later ones are "new".
# A sale that ended and comes back later counts as new again.
sp = os.path.join(ROOT, 'pub/dealseen.json'); now_ms = int(time.time() * 1000)
try: seen = json.load(open(sp))
except Exception: seen = None
if seen is None: seen = {a['id']: 0 for a in items}
seen = {a['id']: seen.get(a['id'], now_ms) for a in items}
for a in items:
    if seen[a['id']]: a['f'] = seen[a['id']]
json.dump(seen, open(sp, 'w'), separators=(',', ':'))
body = {'items': items}
p = os.path.join(ROOT, 'pub/deals.json')
old = json.load(open(p)) if os.path.exists(p) else {}
if old.get('items') == items: print('deals: same'); raise SystemExit(0)
body['at'] = int(time.time() * 1000); body['n'] = len(items); body['tr'] = len(tr); body['ua'] = len(ua)
json.dump(body, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print('deals: written', len(items))
