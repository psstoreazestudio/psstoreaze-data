import json, os
from playwright.sync_api import sync_playwright
out={'reqs':[]}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36")
    def on(r):
        if 'graphql' in r.url: out['reqs'].append([r.url[:3000], r.method, (r.post_data or '')[:2000]])
    pg.on('request', on)
    def onr(r):
        if 'getSearchResults' in r.url or 'getSearchResults' in (r.request.post_data or ''):
            try: out['resp']=r.text()[:20000]
            except Exception as e: out['resp']=str(e)
    pg.on('response', onr)
    pg.goto('https://store.playstation.com/en-tr/search/uncharted', wait_until='domcontentloaded', timeout=60000); pg.wait_for_timeout(15000)
    b.close()
os.makedirs('tmp/srch',exist_ok=True); json.dump(out,open('tmp/srch/probe4.json','w'),indent=1)
