# 11.25 (his pick 39 of the 50 ideas): a new PS Store sale campaign is noticed by itself. The most popular games on sale
# (pub/deals.json, the first 120) are opened in the Turkish store; each sale carries its campaign number (campaignId) and end
# time. Campaigns with their game count, end date and first games → pub/campaign.json; the app shows a new one and offers a slide.
import json, os, re, time, collections, datetime, urllib.request
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "en"}
def get(u):
    for k in range(2):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=12).read().decode('utf-8', 'ignore')
        except Exception: time.sleep(2)
    return ''
# 11.79 (his report: The Game Awards sale was missed): not only the 120 most popular — the 400 most popular AND every game whose
# sale is new (pub/dealseen.json: first seen in the last 4 days), so a smaller new campaign is found too
ALL = [x for x in json.load(open('pub/deals.json'))['items'] if x.get('tr')]
try: SEEN = json.load(open('pub/dealseen.json'))
except Exception: SEEN = {}
NEWC = int(time.time() * 1000) - 4 * 86400 * 1000
D, _ids = [], set()
for x in ALL[:400] + [x for x in ALL if (SEEN.get(x['id']) or 0) > NEWC]:
    if x['id'] not in _ids: _ids.add(x['id']); D.append(x)
print('checking', len(D), 'games')
C = collections.OrderedDict()
# 12.35 (21.12: the store answered very slowly and this ran 1.5 hours, holding up newsale): 12 minutes at most, then what was read
T0 = time.time()
for i, x in enumerate(D):
    if time.time() - T0 > 720: print('time limit, read', i, 'of', len(D)); break
    h = get('https://store.playstation.com/en-tr/product/' + x['id'])
    m = re.search(r'"endTime":"(\d{12,14})"[^{}]*?"applicability":"APPLICABLE","campaignId":"(PROMO-[\w-]+)"', h)
    if not m: continue
    end = datetime.datetime.utcfromtimestamp(int(m.group(1)) / 1000 + 4 * 3600).strftime('%d.%m.%Y')
    c = C.setdefault(m.group(2), {'id': m.group(2), 'n': 0, 'ends': collections.Counter(), 'ts': collections.Counter(), 'games': []})
    c['n'] += 1; c['ends'][end] += 1; c['ts'][int(m.group(1))] += 1
    if len(c['games']) < 6: c['games'].append({'n': x['n'], 'id': x['id']})
    time.sleep(0.1)
L = []
for c in C.values():
    # 11.66 (his pick 78): endAt = the sale's exact end (ms) — Pro reminds 1 hour before it
    L.append({'id': c['id'], 'n': c['n'], 'end': c['ends'].most_common(1)[0][0], 'endAt': c['ts'].most_common(1)[0][0], 'games': c['games']})
L.sort(key=lambda c: -c['n'])
print('campaigns', [(c['id'], c['n'], c['end']) for c in L])
if not L: raise SystemExit('nothing read — keeping the old file')
p = 'pub/campaign.json'; old = json.load(open(p)) if os.path.exists(p) else {}
seen = old.get('first', {})
# 11.79: keep the full game list that newsale.py found for a campaign (the app shows all its games)
OA = {c.get('id'): c.get('all') for c in old.get('list', []) if c.get('all')}
OC = {c.get('id'): (c.get('nt') or c.get('n')) for c in old.get('list', []) if c.get('all')}
for c in L:
    if c['id'] in OA: c['all'] = OA[c['id']]; c['n'] = max(c['n'], len(OA[c['id']]), int(OC.get(c['id']) or 0)) # 11.81.4: newsale's full count (its 'all' keeps 150)
# 11.79.3: newsale.py reads every game, this one only the popular ones: keep newsale's campaigns this sample missed and its "new" marks
NW = {c.get('id'): c for c in old.get('list', []) if c.get('all')}
for c in L:
    if NW.get(c['id'], {}).get('new'): c['new'] = 1
ids = {c['id'] for c in L}; today = int(time.strftime('%Y%m%d'))
def _d(e):
    try: d, m, y = e.split('.'); return int(y + m + d)
    except Exception: return 0
L += [c for i, c in NW.items() if i not in ids and _d(c.get('end', '')) >= today]
for c in L: seen.setdefault(c['id'], time.strftime('%d.%m.%Y'))
body = {'list': L, 'first': seen}
if {k: old.get(k) for k in body} == body: print('same'); raise SystemExit(0)
body['at'] = int(time.time() * 1000); json.dump(body, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print('written')
