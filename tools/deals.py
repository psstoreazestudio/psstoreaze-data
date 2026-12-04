# 10.49 PS Store sale list for the app's "📥 PS Store" section: every game on sale in the Turkish (tr-TR) and Ukrainian (uk-UA)
# store (name, PS4 / PS5, discount, official cover), joined into one list → pub/deals.json. Store PRICES are not kept on purpose
# (he writes his own prices). Run by .github/workflows/deals.yml.
import json, os, time, urllib.request, urllib.parse, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HS = '4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35'; CAT = '803cee19-e5a1-4d59-a463-0b6b2701bf7c'
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "content-type": "application/json"}
def page(loc, off):
    var = {"id": CAT, "pageArgs": {"size": 24, "offset": off}, "sortBy": {"name": "sales30", "isAscending": False}, "filterBy": [], "facetOptions": []}
    u = 'https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s' % (urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    for k in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"x-psn-store-locale-override": loc})), timeout=30).read())['data']['categoryGridRetrieve']
        except Exception as e: time.sleep(2 + 3 * k)
    return None
def cover(p):
    M = p.get('media') or []
    for role in ('MASTER', 'GAMEHUB_COVER_ART', 'PORTRAIT_BANNER', 'FOUR_BY_THREE_BANNER'):
        for m in M:
            if m.get('role') == role and m.get('type') == 'IMAGE' and m.get('url'): return m['url']
    return ''
def store(loc):
    out, off, total = [], 0, None
    while total is None or off < total:
        g = page(loc, off)
        if not g: break
        total = (g.get('pageInfo') or {}).get('totalCount') or 0
        for p in g.get('products') or []:
            pr = p.get('price') or {}
            if not pr.get('discountText') or pr.get('isFree'): continue
            out.append({'id': p.get('id'), 'n': p.get('name') or '', 'pf': [x for x in (p.get('platforms') or []) if x in ('PS4', 'PS5')], 'd': pr['discountText'].replace('%', '').replace('-', '−') + '%', 'img': cover(p), 'c': p.get('storeDisplayClassification') or '', 'ps': bool(pr.get('isTiedToSubscription'))})
        off += 24; time.sleep(0.25)
    return out, total
import re
CYR = re.compile('[\u0400-\u04FF]')
def clean(n):
    n = str(n or '').replace('\xa0', ' ').replace('™', '').replace('®', '').replace('©', '')
    n = re.sub(r'\s*[\(\[]\s*(PS4|PS5|PlayStation\s*[45]?)[^\)\]]*[\)\]]\s*$', '', n, flags=re.I)
    n = re.sub(r'\s*[-–—:]?\s*(PS4\s*(&|ve|та|and|и|/|\+)\s*PS5|PS5\s*(&|ve|та|and|и|/|\+)\s*PS4|PS4|PS5)\s*$', '', n, flags=re.I)
    return re.sub(r'\s{2,}', ' ', n).strip(' -–—:')
tr, ttr = store('tr-TR'); ua, tua = store('uk-UA')
print('tr', len(tr), 'of', ttr, '| ua', len(ua), 'of', tua)
if len(tr) + len(ua) < 20: raise SystemExit('too few, keeping the old list')
A = {}
for k, src in (('tr', tr), ('ua', ua)):
    for x in src:
        a = A.setdefault(x['id'], {'id': x['id'], 'n': x['n'], 'pf': x['pf'], 'img': x['img'], 'c': x['c'], 'tr': '', 'ua': '', 'o': len(A)})
        a[k] = ('PS+ ' if x['ps'] else '') + x['d']
        if k == 'ua': a['nua'] = x['n']
        if k == 'tr': a['ntr'] = x['n']
        if not a['img']: a['img'] = x['img']
        a['pf'] = sorted(set(a['pf']) | set(x['pf']))
items = sorted(A.values(), key=lambda a: a['o'])
for a in items:
    a.pop('o', None); nua, ntr = a.pop('nua', ''), a.pop('ntr', '')
    # the Ukrainian store mostly uses the English name; when it is in Cyrillic the Turkish one is taken; platform words and ™ are cut
    a['n'] = clean(nua if nua and not CYR.search(nua) else (ntr or nua))
body = {'items': items}
p = os.path.join(ROOT, 'pub/deals.json')
old = json.load(open(p)) if os.path.exists(p) else {}
if old.get('items') == items: print('deals: same'); raise SystemExit(0)
body['at'] = int(time.time() * 1000); body['n'] = len(items); body['tr'] = len(tr); body['ua'] = len(ua)
json.dump(body, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print('deals: written', len(items))
