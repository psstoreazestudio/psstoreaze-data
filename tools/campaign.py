# 11.25 probe: what a sale product page says about its promotion
import json, os, re, sys, time, urllib.request
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "en"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode('utf-8', 'ignore')
    except Exception as e: print('err', e); return ''
D = json.load(open('pub/deals.json'))['items'][:3]
for x in D:
    h = get('https://store.playstation.com/en-tr/product/' + x['id'])
    print('=====', x['n'], len(h))
    for kw in ['promotion', 'Promotion', 'campaign', 'Campaign', 'offer', 'endTime', 'discountText', 'rewardId', 'serviceBranding', 'upsell']:
        for m in list(re.finditer(kw, h))[:2]: print('KW', kw, re.sub(r'\s+', ' ', h[max(0, m.start() - 200): m.start() + 300]))
