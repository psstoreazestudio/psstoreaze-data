import json, os
from playwright.sync_api import sync_playwright
out={'links':[], 'reqs':[]}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36")
    pg.on('request', lambda r: out['reqs'].append(r.url[:1500]) if 'graphql' in r.url else None)
    for u in ['https://store.playstation.com/en-tr/pages/latest','https://store.playstation.com/en-tr/pages/browse','https://store.playstation.com/en-tr/pages/collections']:
        try:
            pg.goto(u, wait_until='domcontentloaded', timeout=60000); pg.wait_for_timeout(8000)
            for _ in range(6): pg.mouse.wheel(0,3000); pg.wait_for_timeout(800)
            out['links']+= pg.evaluate("[...document.querySelectorAll('a[href*=\"/category/\"]')].map(a=>[a.href, (a.innerText||a.getAttribute('aria-label')||'').trim().slice(0,60)])")
        except Exception as e: out['links'].append([u,'ERR '+str(e)[:100]])
    b.close()
os.makedirs('tmp/srch',exist_ok=True); json.dump(out,open('tmp/srch/probe5.json','w'),indent=1)
