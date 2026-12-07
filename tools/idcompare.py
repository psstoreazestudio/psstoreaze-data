# 11.22 (his question 07.12 18:47: "is Indonesia worth adding?"): a one-off comparison, nothing on the site changes.
# Every game on sale in the Turkish / Ukrainian store (pub/deals.json) is matched with the Indonesian store (id-ID) by its
# application + edition code (EP1004-PPSA01721_00-X ↔ HP1004-PPSA01721_00-X); all prices go to AZN at today's market rate;
# the result (which store is cheapest, by how much, Russian language in the Indonesian version) goes to out/idcompare.json.
import json, os, re, time, urllib.request, urllib.parse
HS = '4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35'
DEALS, ALL = '3f772501-f6f8-49b7-abac-874a88ca4897', '4cbf39e2-5749-4970-ba81-93a489e4570c'
KEEP = ('FULL_GAME', 'GAME_BUNDLE', 'PREMIUM_EDITION')
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "content-type": "application/json"}
def get(u, h=None, t=30):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=h or UA), timeout=t).read()
        except Exception: time.sleep(2 + 3 * k)
    return b''
def page(cat, loc, off, sort):
    var = {"id": cat, "pageArgs": {"size": 24, "offset": off}, "sortBy": {"name": sort, "isAscending": False}, "filterBy": [], "facetOptions": []}
    u = 'https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s' % (urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    try: return json.loads(get(u, dict(UA, **{"x-psn-store-locale-override": loc})))['data']['categoryGridRetrieve']
    except Exception: return None
def num(t):
    t = re.sub(r'[^\d,.]', '', str(t or ''))
    if not t: return 0
    t = t.replace('.', '').replace(',', '.') if ',' in t else t.replace('.', '') if re.search(r'\.\d{3}$', t) else t
    try: return round(float(t), 2)
    except Exception: return 0
def key(pid): return str(pid).split('-', 1)[1] if '-' in str(pid) else str(pid)
ID = {}
def read(cat, sort, maxpages):
    off, total, n = 0, None, 0
    while (total is None or off < total) and n < maxpages:
        g = page(cat, 'id-ID', off, sort)
        if not g: break
        total = (g.get('pageInfo') or {}).get('totalCount') or 0
        for p in g.get('products') or []:
            if p.get('storeDisplayClassification') not in KEEP: continue
            pr = p.get('price') or {}; v = num(pr.get('discountedPrice') or pr.get('basePrice')); b = num(pr.get('basePrice'))
            if v <= 0: continue
            k = key(p.get('id')); o = ID.get(k)
            if not o or v < o['p']: ID[k] = {'id': p.get('id'), 'n': p.get('name'), 'p': v, 'b': b, 'sale': bool(pr.get('discountText'))}
        off += 24; n += 1; time.sleep(0.2)
    return total
td = read(DEALS, 'sales30', 400); ta = read(ALL, 'sales30', 150)
print('indonesia: deals total', td, '| all-games pages read, total', ta, '| products', len(ID))
R = json.loads(get('https://open.er-api.com/v6/latest/AZN') or b'{}').get('rates') or {}
rate = {c: 1 / R[c] for c in ('TRY', 'UAH', 'IDR') if R.get(c)}
print('AZN per 1:', rate)
D = json.load(open('pub/deals.json'))['items']
V = json.load(open('pub/vitrin.json')).get('games', [])
nn = lambda s: re.sub(r'[^a-z0-9]+', '', str(s or '').lower())
site = {nn(g.get('t')) for g in V}
rows = []
for x in D:
    tr = (x.get('tr') or {}).get('p') or 0; ua = (x.get('ua') or {}).get('p') or 0; i = ID.get(key(x['id']))
    if not i: continue
    a = {'tr': tr * rate['TRY'] if tr else None, 'ua': ua * rate['UAH'] if ua else None, 'id': i['p'] * rate['IDR']}
    best = min((v, k) for k, v in a.items() if v)[1]; ours = min(v for k, v in a.items() if k != 'id' and v) if (a['tr'] or a['ua']) else None
    rows.append({'n': x['n'], 'id_pid': i['id'], 'azn': {k: (round(v, 2) if v else None) for k, v in a.items()}, 'best': best, 'save': round(ours - a['id'], 2) if ours and best == 'id' else 0, 'pct': round((ours - a['id']) / ours * 100) if ours and best == 'id' else 0, 'id_sale': i['sale'], 'onsite': nn(x['n']) in site})
# Russian in the Indonesian version (screen / voice languages on its store page) for the games where Indonesia wins
def langs(pid):
    h = get('https://store.playstation.com/en-id/product/' + pid, {"User-Agent": UA["User-Agent"]}, 20).decode('utf-8', 'ignore')
    if not h: return None
    sc = re.findall(r'"screenLanguages(?:ByPlatform)?"\s*:\s*(\{[^{}]*\}|\[[^\]]*\])', h); sp = re.findall(r'"spokenLanguages(?:ByPlatform)?"\s*:\s*(\{[^{}]*\}|\[[^\]]*\])', h)
    if not sc and not sp: return None
    return {'screen_ru': any('"ru"' in s for s in sc), 'voice_ru': any('"ru"' in s for s in sp)}
win = sorted([r for r in rows if r['best'] == 'id'], key=lambda r: -r['save'])
for r in win[:60]: r['lang'] = langs(r['id_pid']); time.sleep(0.3)
n = len(rows); c = {k: sum(1 for r in rows if r['best'] == k) for k in ('tr', 'ua', 'id')}
site_rows = [r for r in rows if r['onsite']]; cs = {k: sum(1 for r in site_rows if r['best'] == k) for k in ('tr', 'ua', 'id')}
S = {'at': time.strftime('%d.%m.%Y %H:%M'), 'rates': rate, 'deals_tr_ua': len(D), 'matched': n, 'cheapest': c, 'site_matched': len(site_rows), 'site_cheapest': cs,
     'id_win_avg_save_azn': round(sum(r['save'] for r in win) / max(1, len(win)), 2), 'id_win_avg_pct': round(sum(r['pct'] for r in win) / max(1, len(win)), 1),
     'id_win_save_over_5azn': sum(1 for r in win if r['save'] >= 5), 'id_win_save_over_10azn': sum(1 for r in win if r['save'] >= 10),
     'lang_checked': sum(1 for r in win[:60] if r.get('lang')), 'lang_ru_screen': sum(1 for r in win[:60] if (r.get('lang') or {}).get('screen_ru')), 'top': win[:40], 'site_rows': site_rows}
os.makedirs('out', exist_ok=True); json.dump(S, open('out/idcompare.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in S.items() if k not in ('top', 'site_rows')}, ensure_ascii=False))
for r in win[:25]: print(r['n'], r['azn'], 'save', r['save'], r.get('lang'))
