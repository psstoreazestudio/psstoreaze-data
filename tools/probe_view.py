import re, urllib.parse
from playwright.sync_api import sync_playwright
V = 'df5c14f5-e4cd-11f1-acfb-7aaf57713233'
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36")
    def req(r):
        u = r.url
        if 'graphql' in u and 'operationName' in u: print('OP', urllib.parse.unquote(u)[:600])
    pg.on('request', req)
    pg.goto('https://store.playstation.com/tr-tr/pages/deals', wait_until='domcontentloaded', timeout=90000); pg.wait_for_timeout(15000)
    for i in range(8): pg.mouse.wheel(0, 1500); pg.wait_for_timeout(1500)
    a = pg.locator('a[href*="%s"]' % V).first
    print('tile href', a.get_attribute('href') if a.count() else None)
    if a.count(): a.click(); pg.wait_for_timeout(8000); print('URL', pg.url)
    b.close()
