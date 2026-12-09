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
# 11.62 (his report 09.12: the Extra / Deluxe catalogue was announced on the PlayStation Blog, the app said nothing): the blog's
# PS Plus feed is read too — the newest "Game Catalog for <month>" and "Monthly Games for <month>" posts, each game with its platforms
# and tier (a "PlayStation Plus Premium" heading = Deluxe in TR / UKR) → body["blog"]; Pro notifies once per new post.
def blogpost(kind):
    f = get('https://blog.playstation.com/category/ps-plus/feed/')
    for t, u in re.findall(r'<item>.*?<title>(.*?)</title>.*?<link>(.*?)</link>', f, re.S):
        t = clean(t); m2 = re.search(r'PlayStation Plus ' + kind + r' for (\w+)', t)
        if not m2 or m2.group(1) not in MONTHS: continue
        p = get(u.strip()); games, tier = [], 'EXTRA' if kind == 'Game Catalog' else 'ESSENTIAL'
        for hh in re.findall(r'<h[23][^>]*>(.*?)</h[23]>', p, re.S):
            x = clean(hh)
            if '|' not in x:
                if re.search(r'PlayStation Plus Premium', x, re.I) and not re.search(r'Extra', x, re.I): tier = 'DELUXE'
                elif re.search(r'Extra', x, re.I): tier = 'EXTRA'
                if re.search(r'Latest News|Trending|Leave a Reply', x, re.I): break
                continue
            n, pf = [y.strip() for y in x.split('|', 1)]
            if re.match(r'PlayStation Plus', n, re.I):
                if re.search(r'Premium', n + pf, re.I) and not re.search(r'Extra', n + pf, re.I): tier = 'DELUXE'
                elif re.search(r'Extra', n + pf, re.I): tier = 'EXTRA'
                continue
            if n and n not in [g[0] for g in games]: games.append([n, [q for q in ('PS5', 'PS4') if q in pf], tier])
        d = re.search(r'/(\d{4})/(\d\d)/(\d\d)/', u); av = re.search(r'(?:available|play)[^.<]{0,40}?(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2})', clean(p))
        return {'month': MONTHS.index(m2.group(1)) + 1, 'title': t, 'url': u.strip(), 'date': '-'.join(d.groups()) if d else '', 'from': (av.group(2) + ' ' + av.group(1)) if av else '', 'games': games[:20]}
    return None
blog = {}
for k, kind in (('cat', 'Game Catalog'), ('mon', 'Monthly Games')):
    try:
        b = blogpost(kind)
        if b and b['games']: blog[k] = b
    except Exception as e: print('blog err', e)
print('blog', {k: (v['title'], len(v['games']), v['from']) for k, v in blog.items()})
p = 'pub/ppgames.json'; old = json.load(open(p)) if os.path.exists(p) else {}
if not mon: mon, cat, mi = old.get('ess') or [], old.get('extra') or [], old.get('month') or mi
if not mon and not blog: raise SystemExit('nothing found — keeping the old file')
body = {'month': mi, 'ess': mon, 'extra': cat, 'blog': blog or old.get('blog') or {}}
if {k: old.get(k) for k in body} == body: print('same'); raise SystemExit(0)
body['at'] = int(time.time() * 1000); json.dump(body, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print('written')
