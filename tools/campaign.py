# 11.25 probe: PS Store TR deals page — campaigns (name, picture, end date)
import json, os, re, sys, time, urllib.request, html as H
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "en"}
def get(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode('utf-8', 'ignore')
        except Exception as e: print('err', e); time.sleep(3)
    return ''
for u in ['https://store.playstation.com/en-tr/pages/deals', 'https://store.playstation.com/tr-tr/pages/deals', 'https://store.playstation.com/en-tr/pages/latest']:
    h = get(u); print('=====', u, len(h))
    for m in re.finditer(r'"__typename":"(?:Category|Hero|Banner|Promo)[^"]*"', h): pass
    names = re.findall(r'"name":"([^"]{3,80})"', h); print('names', list(dict.fromkeys(names))[:60])
    imgs = re.findall(r'"url":"(https://image\.api\.playstation\.com/[^"]+)"', h); print('imgs', len(imgs), list(dict.fromkeys(imgs))[:12])
    for kw in ['endTime', 'heroBanner', 'Year', 'Yıl', 'Deals', 'İndirim', 'Sale']:
        i = h.find(kw); print('KW', kw, i, re.sub(r'\s+', ' ', h[max(0, i - 300): i + 400]) if i >= 0 else '')
