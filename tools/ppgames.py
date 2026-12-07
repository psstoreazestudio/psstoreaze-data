# 11.25 (his pick 19 of the 50 ideas): this month's PS Plus games, read every morning from playstation.com (en-tr "What's new on
# PlayStation Plus") → pub/ppgames.json: the month, the monthly (Essential) games and the new Game Catalogue (Extra / Deluxe) games.
# The app's "PS+ oyunları" fills its poster from it by itself (covers from the PS Store); he only checks and writes the prices.
import json, os, re, sys, time, urllib.request, html as H
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "en"}
def get(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode('utf-8', 'ignore')
        except Exception as e: print('err', e); time.sleep(3)
    return ''
h = get('https://www.playstation.com/en-tr/ps-plus/whats-new/')
print('len', len(h))
def part(a, b):
    i = h.find(a); j = h.find(b, i + 1) if i >= 0 else -1
    return h[i:j] if i >= 0 and j > i else ''
clean = lambda t: re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', t))).replace('™', '').replace('®', '').strip()
mon = [clean(t) for t in re.findall(r'<h3[^>]*txt-block-paragraph__title[^>]*>(.*?)</h3>', part('Your latest monthly games', 'New games for you to trial'), re.S)]
cat = [clean(t) for t in re.findall(r'<h5[^>]*txt-block-utility__title[^>]*>(.*?)</h5>', part('Browse more titles added', 'Your latest monthly games'), re.S)]
m = re.search(r"What(?:&#39;|')s new in (\w+) on PlayStation Plus", h)
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
mi = MONTHS.index(m.group(1)) + 1 if m and m.group(1) in MONTHS else 0
mon = [x for x in dict.fromkeys(mon) if x]; cat = [x for x in dict.fromkeys(cat) if x]
print('month', mi, 'monthly', mon, 'catalog', cat)
if not mon: raise SystemExit('no monthly games found — keeping the old file')
p = 'pub/ppgames.json'; old = json.load(open(p)) if os.path.exists(p) else {}
body = {'month': mi, 'ess': mon, 'extra': cat}
if {k: old.get(k) for k in body} == body: print('same'); raise SystemExit(0)
body['at'] = int(time.time() * 1000); json.dump(body, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print('written')
