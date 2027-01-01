# 11.99.17 (his picks 2, 4, 5): one product's TR and UKR price from its own PlayStation Store pages — the same reading as the site's
# /api/cover?psx= (api/_psx.js in the app repo), checked live on 15.12.2026. The Ukrainian store can sell a game under its own number
# (TR EP0002-CUSA05379_00-CODMWRTHEGAME001 ↔ UA EP0002-CUSA05380_00-CODMWRTHEGAME001): it is found on the game's concept page there
# (same publisher, same last part).   lookup(id) → {'id', 'cid', 'name', 'pf', 'cls', 'img', 'tr': {...} | None, 'ua': {...} | None}
import re, time, urllib.request
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36", "Accept-Language": "en-US,en;q=0.8"}
LOC = {'tr': 'en-tr', 'ua': 'uk-ua'}
IDRE = re.compile(r'(?:EP|UP|HP|JP|EB|UB|HB|JB)\d{4}-[A-Z]{4}\d{5}_00-[A-Z0-9]{16}')
def get(url, tries=4):
    # the store slows a quick reader down (429 / 403 / timeouts on the first full night run, 15.12): wait longer each time
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25) as r: return r.read().decode('utf-8', 'ignore')
        except urllib.error.HTTPError as e:
            if e.code in (404, 410): return ''
        except Exception: pass
        time.sleep((3, 8, 20, 40)[k])
    return None   # None = the store did not answer (not the same as «no such page»)
def dmy(ms):
    t = time.gmtime(int(ms) / 1000 + 4 * 3600); return '%02d.%02d.%d' % (t.tm_mday, t.tm_mon, t.tm_year)
def price_of(h, pid):
    nm = pl = None
    for m in re.finditer(r'"price":\{"__typename":"Price",(.*?)"qualifications"', h):
        pre = h[max(0, m.start() - 1200):m.start()]; ids = IDRE.findall(pre)
        if not ids or not ids[-1].startswith(pid): continue
        t = m.group(1)
        def v(k):
            x = re.search('"' + k + r'":(\d+)', t); return int(x.group(1)) / 100 if x else 0
        en = re.search(r'"endTime":"(\d{12,14})"', t); plus = '"serviceBranding":["PS_PLUS"]' in t or '"isTiedToSubscription":true' in t
        o = {'id': pid, 'b': v('basePriceValue'), 'p': v('discountedValue'), 'end': dmy(en.group(1)) if en else '', 'endAt': int(en.group(1)) if en else 0}
        if not (o['b'] > 0 or o['p'] > 0): continue
        if not o['b'] > 0: o['b'] = o['p']
        o['d'] = round((1 - o['p'] / o['b']) * 100) if o['b'] > o['p'] else 0
        if plus:
            if not pl or o['p'] < pl['p']: pl = o
        elif not nm or (o['endAt'] and not nm['endAt']): nm = o
    if not nm:
        ld = re.search('"sku":"' + re.escape(pid) + r'"[\s\S]{0,1500}?"offers":\{"@type":"Offer","price":([\d.]+)', h)
        if ld: nm = {'id': pid, 'b': float(ld.group(1)), 'p': float(ld.group(1)), 'd': 0, 'end': '', 'endAt': 0}
    if nm and pl and pl['p'] < nm['p']: nm['plus'] = {'p': pl['p'], 'end': pl['end']}
    return nm
def concept_of(h, pid):
    a = re.search(r'conceptId&quot;:&quot;(\d+)&quot;,&quot;productId&quot;:&quot;' + re.escape(pid), h)
    if a: return a.group(1)
    b = re.search(r'"concept":\{"__ref":"Concept:(\d+)"\}', h); return b.group(1) if b else ''
def meta(h, pid):
    i = h.find('"sku":"' + pid + '"'); seg = h[max(0, i - 3000):i + 3000] if i >= 0 else ''
    name = (re.search(r'"@type":"Product","name":"([^"]+)"', h) or re.search(r'"name":"([^"]+)","npTitleId"', h) or [None, ''])[1]
    pf = 0
    for x in re.findall(r'"platforms":\[([^\]]*)\]', h)[:3]:
        pf |= (1 if 'PS4' in x else 0) | (2 if 'PS5' in x else 0)
    cls = (re.search(r'"storeDisplayClassification":"([A-Z_]+)"', h) or [None, ''])[1]
    img = (re.search(r'"image":"(https://image\.api\.playstation\.com/[^"]+)"', seg or h) or [None, ''])[1]
    return name.replace('\\u0026', '&'), pf, cls, img
def lookup(pid, home='tr'):
    other = 'ua' if home == 'tr' else 'tr'; out = {'id': pid, 'cid': '', 'name': '', 'pf': 0, 'cls': '', 'img': '', 'tr': None, 'ua': None, 'answered': True}
    h0 = get('https://store.playstation.com/%s/product/%s' % (LOC[home], pid)); h1 = get('https://store.playstation.com/%s/product/%s' % (LOC[other], pid))
    if h0 is None and h1 is None: out['answered'] = False; return out
    if h0: out[home] = price_of(h0, pid); out['name'], out['pf'], out['cls'], out['img'] = meta(h0, pid)
    if h1: out[other] = price_of(h1, pid)
    out['cid'] = (h0 and concept_of(h0, pid)) or (h1 and concept_of(h1, pid)) or ''
    if not out[other] and out['cid']:
        hc = get('https://store.playstation.com/%s/concept/%s' % (LOC[other], out['cid'])) or ''; q = pid.split('-')
        ids = [x for x in dict.fromkeys(IDRE.findall(hc)) if x.split('-')[0] == q[0] and x.split('-')[2] == q[2]]
        # 29.12 (his «hardan eynidi ps4 və ps5»): the concept page tells the PS4 and the PS4/PS5 product, both with the same last part → the same kind of number (CUSA / PPSA) first
        ids.sort(key=lambda x: x.split('-')[1][:4] != q[1][:4])
        if ids:
            oid = ids[0]; o = price_of(hc, oid)
            if not o:
                hp = get('https://store.playstation.com/%s/product/%s' % (LOC[other], oid)); o = price_of(hp, oid) if hp else None
            if o: o['id'] = oid; out[other] = o
    return out
