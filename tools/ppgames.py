# 11.25 (his pick 19): this month's PS Plus games read from playstation.com (en-tr "What's new"), every morning → pub/ppgames.json
import json, os, re, sys, time, urllib.request, html as H
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "en"}
def get(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode('utf-8', 'ignore')
        except Exception as e: print('err', e); time.sleep(3)
    return ''
h = get('https://www.playstation.com/en-tr/ps-plus/whats-new/')
print('len', len(h))
if '--probe' in sys.argv:
    for kw in ['Monthly Games', 'Tony Hawk', 'Dragon Ball', 'Amnesia', 'Game Catalogue', 'Helldivers', 'Death Stranding']:
        for m in list(re.finditer(re.escape(kw), h))[:3]:
            print('=====', kw, m.start()); print(h[max(0, m.start() - 700): m.start() + 500].replace('\n', ' '))
    raise SystemExit(0)
