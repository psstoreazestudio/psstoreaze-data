import asyncio, base64, os, json
from playwright.async_api import async_playwright
os.makedirs('tmp/srch', exist_ok=True)
async def m():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 412, 'height': 915}, device_scale_factor=1, user_agent='Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36 PsStoreAzePro')
        log = []; pg.on('console', lambda x: log.append(x.text[:200])); pg.on('pageerror', lambda e: log.append('ERR ' + str(e)[:200]))
        await pg.goto('https://psstoreazestudio.vercel.app/', wait_until='domcontentloaded', timeout=90000); 
        await pg.wait_for_timeout(1)
        for k in range(40):
            if await pg.evaluate("typeof window.psPpgBlog==='function'"): break
            await pg.wait_for_timeout(2000)
        log.append('title '+await pg.title()+' fn '+str(await pg.evaluate("typeof window.psPpgBlog"))+' ver '+str(await pg.evaluate("(document.body.innerText.match(/versiya [0-9.]+/)||[''])[0]")))
        await pg.evaluate("window.psPpgBlog('cat')"); await pg.wait_for_timeout(40000)
        info = await pg.evaluate("""(async()=>{const P=ppgState(); tsave();
          const out={n:PPG.games.length, imgs:PPG.games.filter(g=>g.img).length, names:PPG.games.map(g=>g.name+'|'+g.tier), P:{m:P.month,t:P.tiers,s:P.start}};
          for (const [k,tall] of [['sq',false],['st',true]]) { const c=document.createElement('canvas'); await drawPPG(c,P,PPG.games,tall); out[k]=c.toDataURL('image/jpeg',0.93); }
          return out;})()""")
        for k in ('sq', 'st'): open('tmp/srch/ppg_%s.jpg' % k, 'wb').write(base64.b64decode(info.pop(k).split(',')[1]))
        info['log'] = log[-15:]; json.dump(info, open('tmp/srch/ppg.json', 'w'), ensure_ascii=False, indent=1)
try: asyncio.run(m())
except Exception as e: json.dump({'err': str(e)[:500]}, open('tmp/srch/ppg.json', 'w'))
