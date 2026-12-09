# 11.66 (his pick 98): the PlayStation Blog's newest posts → pub/news.json for the site's "Xəbərlər" page (every 2 hours).
# Title, link, date, picture and a short excerpt in the blog's own words (English); the site links to the full post.
import json, re, time, os, html, urllib.request, email.utils
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36", "Accept-Language": "en"}
def get(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode('utf-8', 'ignore')
        except Exception: time.sleep(3)
    return ''
def txt(x): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<!\[CDATA\[|\]\]>', '', x or '')))).strip()
f = get('https://blog.playstation.com/feed/')
items = []
for it in re.findall(r'<item>(.*?)</item>', f, re.S)[:24]:
    g = lambda tag: (re.search(r'<' + tag + r'[^>]*>(.*?)</' + tag + '>', it, re.S) or [None, ''])[1]
    t, u = txt(g('title')), txt(g('link'))
    if not t or not u.startswith('https://blog.playstation.com/'): continue
    try: ts = int(email.utils.parsedate_to_datetime(txt(g('pubDate'))).timestamp() * 1000)
    except Exception: ts = 0
    im = (re.search(r'<media:content[^>]+url="([^"]+)"', it) or re.search(r'<media:thumbnail[^>]+url="([^"]+)"', it) or re.search(r'<img[^>]+src="([^"]+)"', g('content:encoded') or g('description')) or [None, ''])[1]
    ex = txt(g('description'))[:220]
    cats = [txt(c) for c in re.findall(r'<category>(.*?)</category>', it, re.S)][:4]
    items.append({'t': t, 'u': u, 'at': ts, 'img': html.unescape(im) if im.startswith('http') else '', 'x': ex, 'c': cats})
if len(items) < 3: raise SystemExit('feed not read — keeping the old file')
old = json.load(open('pub/news.json')) if os.path.exists('pub/news.json') else {}
if old.get('items') == items: print('same'); raise SystemExit(0)
json.dump({'at': int(time.time() * 1000), 'items': items}, open('pub/news.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('news', len(items), items[0]['t'])
