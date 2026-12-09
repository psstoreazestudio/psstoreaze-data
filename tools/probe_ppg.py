import asyncio, base64, os, json
from playwright.async_api import async_playwright
os.makedirs('tmp/srch', exist_ok=True)
async def m():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 412, 'height': 915}, device_scale_factor=1)
        log = []; pg.on('console', lambda x: log.append(x.text[:200])); pg.on('pageerror', lambda e: log.append('ERR ' + str(e)[:200]))
        await pg.goto('https://psstoreazestudio.vercel.app/', wait_until='domcontentloaded', timeout=90000); await pg.wait_for_timeout(15000)
        await pg.evaluate("window.psPpgBlog('cat')"); await pg.wait_for_timeout(40000)
        info = await pg.evaluate("""(async()=>{const P=ppgState(); P.tr='29'; P.ua='19'; P.note='Deluxe oyunları üçün: TR 34 AZN · UKR 22 AZN'; tsave();
          const out={n:PPG.games.length, imgs:PPG.games.filter(g=>g.img).length, names:PPG.games.map(g=>g.name+'|'+g.tier), P:{m:P.month,t:P.tiers,s:P.start}};
          for (const [k,tall] of [['sq',false],['st',true]]) { const c=document.createElement('canvas'); await drawPPG(c,P,PPG.games,tall); out[k]=c.toDataURL('image/jpeg',0.93); }
          return out;})()""")
        for k in ('sq', 'st'): open('tmp/srch/ppg_%s.jpg' % k, 'wb').write(base64.b64decode(info.pop(k).split(',')[1]))
        info['log'] = log[-15:]; json.dump(info, open('tmp/srch/ppg.json', 'w'), ensure_ascii=False, indent=1)
asyncio.run(m())
