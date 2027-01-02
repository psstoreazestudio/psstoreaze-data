# 10.48 link preview picture (pub/og.jpg, 1200×630) for WhatsApp / Instagram / Telegram: logo, the sale strip (name + last end date)
# and the 4 most popular sale posters. Made by GitHub (og.yml) whenever pub/vitrin.json or pub/site.json changes.
import json, os, re, datetime, hashlib, collections, io, shutil, urllib.request
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(R)
F = lambda s, t='': ImageFont.truetype(os.path.join(R, 'm800c.ttf' if re.search('[\u0400-\u04ff]', t) else 'm800.ttf'), s)  # m800 has no Russian letters, m800c has
v = json.load(open(os.path.join(ROOT, 'pub/vitrin.json'))); s = json.load(open(os.path.join(ROOT, 'pub/site.json')))
def dmy(x):
    m = re.match(r'^(\d{1,2})\.(\d{1,2})\.(\d{4})$', str(x or ''))
    return datetime.date(int(m[3]), int(m[2]), int(m[1])) if m else None
today = datetime.date.today()
import sys; sys.path.insert(0, R); import hol; HK = hol.key(s)  # 23.12: the holiday the site wears now ('' = none)
games = [g for g in v.get('games', []) if (dmy(g.get('to') or v.get('to')) or today) >= today]
# his 16:44 (21.12): the preview said «21.01.2027-dək» because ONE game (FFXIV) ends then — the date most of the sale ends wins
_ds = [d for d in (dmy(g.get('to') or v.get('to')) for g in games) if d]
last = (sorted(collections.Counter(_ds).items(), key=lambda kv: (-kv[1], -kv[0].toordinal()))[0][0] if _ds else None) if games else None
name = (v.get('name') or '').strip()
W, H = 1200, 630
def ground(w=W, h=H, land=150, big=False):
    if HK: return hol.bg(w, h, HK, land, big)
    g0 = Image.new('RGB', (w, h)); d0 = ImageDraw.Draw(g0)
    for x in range(w):
        t = x / w; d0.line([(x, 0), (x, h)], fill=(int(8 + 10 * t), int(18 + 30 * t), int(48 - 10 * t)))
    return g0
def brand(im, dd):
    if HK in ('ny',): sa = hol.art('santa', 104); im.paste(sa, (W - sa.width - 40, 26), sa)
    im.paste(logo, (48, 40), logo); hol.name(im, 154, 38, 60); dd.text((158, 110), 'PlayStation dünyasına dair hər şey!', font=F(24), fill=(214, 228, 250))
img = ground(big=True); d = ImageDraw.Draw(img)
logo = Image.open(os.path.join(R, 'icon-192.png')).convert('RGBA').resize((92, 92)); brand(img, d)
top = 168
if name and games:
    up = name.replace('i', 'İ').upper()
    d.rounded_rectangle((48, top, 1152, top + 84), radius=20, fill=(251, 191, 36))
    fs = 40
    while fs > 24 and d.textlength(up, font=F(fs)) > (700 if last else 1040): fs -= 2
    d.text((76, top + 42 - fs * 0.62), up, font=F(fs), fill=(17, 17, 17))
    if last:
        lt = last.strftime('%d.%m.%Y') + '-dək'; lw = d.textlength(lt, font=F(32))
        d.rounded_rectangle((1128 - lw - 44, top + 16, 1128, top + 68), radius=12, fill=(17, 17, 17)); d.text((1128 - lw - 22, top + 22), lt, font=F(32), fill=(251, 191, 36))
    if HK in ('ny', 'nyp'): hol.snow(img, 48, 1152, top)
    top += 104
else:
    top += 10
pool = sorted(games, key=lambda g: -(g.get('pop') or 0))
paths = []
for g in pool:
    p = os.path.join(ROOT, str(g.get('i') or '').split('?')[0].lstrip('/'))
    if os.path.isfile(p): paths.append(p)
    if len(paths) == 4: break
if len(paths) < 4:
    for sec in s.get('secs', []):
        if sec.get('k') == 'rev': continue
        for it in sec.get('items', []):
            p = os.path.join(ROOT, str(it.get('i') or '').split('?')[0].lstrip('/'))
            if os.path.isfile(p) and p not in paths: paths.append(p)
            if len(paths) == 4: break
        if len(paths) == 4: break
x = 48; ph = H - top - (52 if HK else 28)
for p in paths:
    im = Image.open(p).convert('RGB'); w = int(im.width * ph / im.height); im = im.resize((w, ph))
    if x + w > W - 40: break
    m = Image.new('L', (w, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w, ph), radius=18, fill=255); img.paste(im, (x, top), m); x += w + 16
def tree(im, x):  # the empty place on the right gets the lit tree
    if HK in ('ny', 'nyp') and x < W - 170: t = hol.art('tree', 300); im.paste(t, (max(x, W - t.width - 6), H - 330), t)
tree(img, x)
if not games:   # with a sale the home picture is the «endirim» card below
    out = os.path.join(ROOT, 'pub/og.jpg'); tmp = out + '.new.jpg'
    img.save(tmp, quality=86, optimize=True)
    old = open(out, 'rb').read() if os.path.exists(out) else b''
    new = open(tmp, 'rb').read()
    if hashlib.md5(old).digest() == hashlib.md5(new).digest(): os.remove(tmp); print('og: same')
    else: os.replace(tmp, out); print('og: updated', name, last, len(paths))

# 11.23 (his wish 07.12 19:12): every section's link (psstoreaze.com/b/<name>) has its own preview picture: pub/og/<name>.jpg —
# logo, a yellow strip with the section's name (and the sale's last day for Endirim) and that section's first 4 posters
def card(label, end, files, out):
    im = ground(big=True); dd = ImageDraw.Draw(im); brand(im, dd)
    tp = 168; up = label.replace('i', 'İ').upper()
    dd.rounded_rectangle((48, tp, 1152, tp + 84), radius=20, fill=(251, 191, 36)); fs = 40
    while fs > 24 and dd.textlength(up, font=F(fs)) > (700 if end else 1040): fs -= 2
    dd.text((76, tp + 42 - fs * 0.62), up, font=F(fs), fill=(17, 17, 17))
    if end:
        lt = end + '-dək'; lw = dd.textlength(lt, font=F(32))
        dd.rounded_rectangle((1128 - lw - 44, tp + 16, 1128, tp + 68), radius=12, fill=(17, 17, 17)); dd.text((1128 - lw - 22, tp + 22), lt, font=F(32), fill=(251, 191, 36))
    if HK in ('ny', 'nyp'): hol.snow(im, 48, 1152, tp)
    tp += 104; x = 48; ph = H - tp - (52 if HK else 28)
    for f in files:
        try: pim = Image.open(f).convert('RGB')
        except Exception: continue
        w = int(pim.width * ph / pim.height); pim = pim.resize((w, ph))
        if x + w > W - 40: break
        m = Image.new('L', (w, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w, ph), radius=18, fill=255); im.paste(pim, (x, tp), m); x += w + 16
    tree(im, x)
    os.makedirs(os.path.dirname(out), exist_ok=True); tmp = out + '.new.jpg'; im.save(tmp, quality=84, optimize=True)
    if os.path.exists(out) and hashlib.md5(open(out, 'rb').read()).digest() == hashlib.md5(open(tmp, 'rb').read()).digest(): os.remove(tmp); return False
    os.replace(tmp, out); return True
fp = lambda i: os.path.join(ROOT, str(i or '').split('?')[0].lstrip('/'))
ex = s.get('extra') or {}
def files(items, n=4):
    o = []
    for it in items:
        if it.get('to') and (dmy(it.get('to')) or today) < today: continue  # an ended sale poster is not shown on the site either
        f = fp(it.get('i') or it.get('u'))
        if os.path.isfile(f) and f not in o: o.append(f)
        if len(o) == n: break
    return o
# 01.01.2027 (his 10:15 «qiyməti görünmür»): a section's link showed a small copy of the posters, the prices could not be read in a chat.
# Now the prices themselves are drawn: services as two big price boards (TR / UKR), game sections as four covers with TR / UKR under each
REG = (('tr', 'TR HESABI ÜÇÜN', 'TR', (225, 29, 72), (255, 255, 255)), ('ua', 'UKR HESABI ÜÇÜN', 'UKR', (250, 204, 21), (17, 17, 17)))
def ctext(dd, x, y, t, f, fill, a='mm'): dd.text((x, y), t, font=f, fill=fill, anchor=a)
def put(im, out):
    os.makedirs(os.path.dirname(out), exist_ok=True); tmp = out + '.new.jpg'; im.save(tmp, quality=86, optimize=True)
    if os.path.exists(out) and hashlib.md5(open(out, 'rb').read()).digest() == hashlib.md5(open(tmp, 'rb').read()).digest(): os.remove(tmp); return False
    os.replace(tmp, out); return True
def top9(label, end='', en=False):
    """logo, the section's name in a yellow strip"""
    im = ground(land=30); dd = ImageDraw.Draw(im); lg = logo.resize((76, 76)); im.paste(lg, (36, 26), lg); hol.name(im, 124, 32, 50)
    up = label.upper() if en else label.replace('i', 'İ').upper(); fs = 50; x0 = 470; x1 = W - 36; lt = end + '-dək' if end else ''; lw = dd.textlength(lt, font=F(30)) + 36 if lt else 0
    while fs > 24 and dd.textlength(up, font=F(fs)) > x1 - x0 - 48 - (lw + 14 if lt else 0): fs -= 2
    dd.rounded_rectangle((x0, 24, x1, 104), radius=20, fill=(251, 191, 36))
    ctext(dd, x0 + 24 if lt else (x0 + x1) / 2, 64, up, F(fs), (17, 17, 17), 'lm' if lt else 'mm')
    if lt: dd.rounded_rectangle((x1 - lw - 12, 38, x1 - 12, 90), radius=12, fill=(17, 17, 17)); ctext(dd, x1 - 12 - lw / 2, 64, lt, F(30), (251, 191, 36))
    return im, dd
def board(label, items, out):
    """items: the posts of one service with their packages: {r, pk: [{a, p, g}]}"""
    B = [(r, [x for it in items if it.get('r') == r[0] for x in it.get('pk') or [] if x.get('p')]) for r in REG]; B = [b for b in B if b[1]]
    if not B: return None
    im, dd = top9(label); gap = 24; bw = (W - 72 - gap * (len(B) - 1)) // len(B); y0, y1 = 128, H - 30
    for i, (r, P) in enumerate(B):
        x0 = 36 + i * (bw + gap); dd.rounded_rectangle((x0, y0, x0 + bw, y1), radius=28, fill=(6, 26, 92), outline=(61, 123, 255), width=3)
        dd.rounded_rectangle((x0 + 20, y0 + 18, x0 + bw - 20, y0 + 74), radius=16, fill=r[3]); ctext(dd, x0 + bw / 2, y0 + 46, r[1] + (', AZN' if len(P) > 4 else ''), F(36), r[4])
        a0, a1 = y0 + 88, y1 - 14; G = []; [G.append(x['g']) for x in P if x.get('g') and x['g'] not in G]; T = lambda a: re.sub(r'(\d+)\s*ayl\S*', r'\1 ay', str(a))
        if G:   # PS Plus: levels down, months across
            M = []; [M.append(T(x['a'])) for x in P if T(x['a']) not in M]; lc = 180; cw = (bw - 34 - lc) / len(M); hh = 46; rh = (a1 - a0 - hh) / len(G)
            for m, t in enumerate(M): ctext(dd, x0 + 20 + lc + cw * (m + .5), a0 + hh / 2, t, F(32), (190, 210, 255))
            for g, n in enumerate(G):
                y = a0 + hh + rh * g; dd.line((x0 + 20, y, x0 + bw - 20, y), fill=(42, 75, 176), width=2); ctext(dd, x0 + 22, y + rh / 2, n, F(33), (255, 214, 10), 'lm')
                for m, t in enumerate(M):
                    q = next((x['p'] for x in P if x.get('g') == n and T(x['a']) == t), '')
                    if q: ctext(dd, x0 + 20 + lc + cw * (m + .5), y + rh / 2, str(q), F(62 if len(str(q)) < 3 else 54), (255, 255, 255))
            continue
        cols = 1 if len(P) <= 4 else 2; rows = -(-len(P) // cols); rh = min(190, (a1 - a0) / rows); cw = (bw - 40) / cols; yy = a0 + (a1 - a0 - rh * rows) / 2
        for n, x in enumerate(P):
            c, w = n // rows, n % rows; xx = x0 + 20 + c * cw; y = yy + w * rh
            if w: dd.line((xx + 6, y, xx + cw - 6, y), fill=(42, 75, 176), width=2)
            if cols == 1:
                f = F(min(110, int(rh * .62))); pt = str(x['p']); az = F(38); aw = dd.textlength('AZN', font=az); ctext(dd, xx + 8, y + rh / 2, T(x['a']), F(min(58, int(rh * .36))), (214, 228, 250), 'lm')
                ctext(dd, xx + cw - 8 - aw - 12, y + rh / 2, pt, f, (255, 255, 255), 'rm'); ctext(dd, xx + cw - 8, y + rh / 2 + 14, 'AZN', az, (190, 210, 255), 'rm')
            else: ctext(dd, xx + 6, y + rh / 2, str(x['a']), F(25), (190, 210, 255), 'lm'); ctext(dd, xx + cw - 10, y + rh / 2, str(x['p']), F(48), (255, 255, 255), 'rm')
    return put(im, out)
def sqc(u, z):
    """a square picture: from the repo or the store"""
    try:
        q = fp(u) if not str(u).startswith('http') else ''; im = Image.open(q).convert('RGB') if q else Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u + '?w=440', headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read())).convert('RGB')
    except Exception as e: print('og tile skip', u, e); return None
    m = min(im.size); return im.crop(((im.width - m) // 2, 0, (im.width - m) // 2 + m, m)).resize((z, z), Image.LANCZOS)
def tiles(label, end, items, out):
    """four games of a section: the cover, its TR and UKR prices"""
    L = []; seen_ = set()
    for it in items:
        if it.get('to') and (dmy(it.get('to')) or today) < today: continue
        n = str(it.get('n') or it.get('t') or ''); pk = it.get('pk') or []
        if pk and not (it.get('tr') or it.get('ua')):   # in-game currency: one tile a game, the cheapest pack of each store
            r = 'ua' if re.search(r'\bUKR?\b', str(it.get('t'))) else 'tr'; q = [x for x in pk if x.get('p')]
            if not q: continue
            lo = min(q, key=lambda x: float(str(x['p']).replace(',', '.'))); n = re.sub(r'\s*\b(TR|UKR?|PS4|PS5)\b', '', str(it.get('t') or '')).strip().lower(); o = next((z for z in L if z['n'] == n), None)
            if o: o[r] = str(lo['p']); continue
            o = {'n': n, 'u': it.get('ps') or next((x.get('im') for x in pk if x.get('im')), '') or it.get('i'), 'lo': 1, r: str(lo['p'])}
        else:
            k = re.sub(r'\s*(PS4|PS5)\s*$', '', n).lower()
            if k in seen_: continue
            seen_.add(k); o = {'n': n, 'u': it.get('ps') or it.get('i'), 'tr': it.get('tr'), 'ua': it.get('ua')}
        if o['u']: L.append(o)
    L = L[:4]
    if not L or not any(o.get('tr') or o.get('ua') for o in L): return None
    im, dd = top9(label, end); n = len(L); g = 18; z = 268; w = min(430, (W - 72 - g * (n - 1)) // n); x = (W - w * n - g * (n - 1)) // 2; drawn = 0
    for o in L:
        c = sqc(o['u'], z if n > 2 else 290)
        dd.rounded_rectangle((x, 126, x + w, H - 26), radius=26, fill=(6, 26, 92), outline=(61, 123, 255), width=3)
        if c is not None: q = c.width; m = Image.new('L', (q, q), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, q, q), radius=20, fill=255); im.paste(c, (int(x + (w - q) / 2), 134), m); drawn += 1
        R9 = [(r, o.get(r[0])) for r in REG if o.get(r[0]) not in (None, '')]; y0 = 134 + (c.width if c is not None else z) + 6; rh = (H - 32 - y0) / max(1, len(R9))
        for i, (r, v_) in enumerate(R9):
            y = y0 + rh * (i + .5); free = str(v_) == '0'
            if free:
                if i == 0: ctext(dd, x + w / 2, (y0 + H - 32) / 2, 'PULSUZ', F(44), (79, 226, 118))
                continue
            lw = dd.textlength(r[2], font=F(29)) + 22; dd.rounded_rectangle((x + 14, y - 24, x + 14 + lw, y + 24), radius=12, fill=r[3]); ctext(dd, x + 14 + lw / 2, y, r[2], F(29), r[4])
            t = str(v_); suf = 'AZN' if not o.get('lo') and (w > 340 or max(len(str(q[1])) for q in R9) < 3) else '-dən' if o.get('lo') else ''
            sw = dd.textlength(suf, font=F(26)) + 8 if suf else 0; f = 72
            while f > 40 and any(dd.textlength(str(q[1]), font=F(f)) > w - (dd.textlength(q[0][2], font=F(29)) + 22) - 44 - sw for q in R9): f -= 2
            ctext(dd, x + w - 16 - sw, y, t, F(f), (255, 255, 255), 'rm')
            if suf: ctext(dd, x + w - 16, y + 12, suf, F(26), (190, 210, 255), 'rm')
        x += w + g
    if not drawn: return None
    return put(im, out)
SEC = []
SEC.append(('endirim', name or 'Endirim', last.strftime('%d.%m.%Y') if last else '', files(pool + list(ex.get('games') or [])), ('g', pool + list(ex.get('games') or []))))
NM = {'pre': 'on-sifaris', 'new': 'yeni-oyunlar', 'ask': 'cox-sorusulan', 'all': 'oyunlar', 'a-cur': 'oyun-valyutasi'}
for sec in s.get('secs', []):
    if sec.get('k') == 'rev' or not sec.get('items'): continue
    slug = NM.get(sec['id']) or re.sub(r'^[ca]-', '', sec['id'])
    SEC.append((slug, sec.get('t') or slug, '', files(sec['items']), ('g', sec['items'])))
svc = [x for x in v.get('svc', []) if x]
for k, slug, label in (('plus', 'ps-plus', 'PS Plus'), ('ea', 'ea-play', 'EA Play'), ('bal', 'balans', 'Balans artımı'), ('oth', 'abunelikler', 'Abunəliklər')):
    SEC.append((slug, label, '', files([x for x in svc if x.get('s') == k] + list(ex.get(k) or [])), ('s', [x for x in svc if x.get('s') == k and not x.get('sale')])))
sale = [x for x in svc if x.get('s') == 'plus' and x.get('sale')]
if sale and (dmy(sale[0].get('to')) or today) >= today: SEC.append(('ps-plus-endirim', 'PS Plus endirimi', sale[0].get('to') or '', files(sale + list(ex.get('plussale') or [])), ('s', sale)))
ch = []
for slug, label, end, fl, (kind, its) in SEC:
    o = os.path.join(ROOT, 'pub/og', slug + '.jpg'); r = None
    try: r = board(label, its, o) if kind == 's' else tiles(label, end, its, o)
    except Exception as e: print('og prices', slug, e)
    if r is None and fl: r = card(label, end, fl, o)   # no prices to draw: the posters, as before
    if r: ch.append(slug)
    if slug == 'endirim' and kind == 'g' and r is not None and os.path.isfile(o): shutil.copyfile(o, os.path.join(ROOT, 'pub/og.jpg'))   # psstoreaze.com itself shows the same readable prices
print('og sections:', len(SEC), 'changed:', ch)

# 01.01.2027: the link of a game's currency (/g/apex-legends-tr) had neither a picture nor a price → pub/og/c/<slug>.jpg: every pack with its price
def slug9(n):
    import unicodedata
    n = unicodedata.normalize("NFD", str(n or "")); n = "".join(c for c in n if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", re.sub(r"[™®©]", "", n)))[:50] or "oyun"
def curcard(it, out):
    P = [x for x in it.get('pk') or [] if x.get('p')][:12]; r = REG[1] if re.search(r'\bukr?\b', str(it.get('t')), re.I) else REG[0]
    if not P: return None
    nm = re.sub(r'\s*\b(TR|UKR?)\b\s*$', '', str(it.get('n') or it.get('t')), flags=re.I); im, dd = top9(nm, en=True); y0, y1 = 128, H - 30
    dd.rounded_rectangle((36, y0, W - 36, y1), radius=28, fill=(6, 26, 92), outline=(61, 123, 255), width=3); dd.rounded_rectangle((56, y0 + 16, W - 56, y0 + 72), radius=16, fill=r[3]); ctext(dd, W / 2, y0 + 44, r[1] + ', AZN', F(38), r[4])
    cols = 1 if len(P) <= 4 else 2; rows = -(-len(P) // cols); a0, a1 = y0 + 82, y1 - 12; rh = (a1 - a0) / rows; cw = (W - 112) / cols
    lab = lambda x: re.sub(r'\s*\((\+[^)]*?)\s*bonus\)', r' \1', str(x['a'])); pf = F(min(70, int(rh * .72))); fs = min(40, int(rh * .5))
    while fs > 20 and any(dd.textlength(lab(x), font=F(fs)) > cw - dd.textlength(str(x['p']), font=pf) - 46 for x in P): fs -= 1
    for n, x in enumerate(P):
        c, w = n // rows, n % rows; xx = 56 + c * cw; y = a0 + w * rh
        if w: dd.line((xx + 8, y, xx + cw - 8, y), fill=(42, 75, 176), width=2)
        ctext(dd, xx + cw - 14, y + rh / 2, str(x['p']), pf, (255, 255, 255), 'rm'); ctext(dd, xx + 10, y + rh / 2, lab(x), F(fs), (214, 228, 250), 'lm')
    return put(im, out)
# 14.6.0 (his 01.01 13:09 «valyutaların öz səhifəsi yoxdur»): a currency is one page now, /valyuta/<name>: both accounts in one picture → pub/og/c/<name>.jpg. lk9 = the same words as api/_lk.js
def lk9(n):
    import unicodedata
    n = re.sub('[ıi\u0307]', 'i', str(n or '').lower().replace('ə', 'e')); n = ''.join(c for c in unicodedata.normalize('NFD', n) if not '\u0300' <= c <= '\u036f'); return re.sub(r'-+$', '', re.sub(r'^-+|-+$', '', re.sub(r'[^a-z0-9]+', '-', re.sub('[™®©]', '', n)))[:60]) or 'x'
def curboth(nm, D, out):
    A = [r for r in REG if D.get(r[0])]; key = lambda x: re.sub(r'\s+', ' ', str(x['a'])).strip().lower(); K = []; [K.append(key(x)) for r in A for x in D[r[0]] if key(x) not in K]; K = K[:9]
    im, dd = top9(nm, en=True); y0, y1 = 128, H - 30; dd.rounded_rectangle((36, y0, W - 36, y1), radius=28, fill=(6, 26, 92), outline=(61, 123, 255), width=3); cw = 250; X = [W - 56 - cw * (len(A) - i) + cw / 2 for i in range(len(A))]
    for r, x in zip(A, X): dd.rounded_rectangle((x - cw / 2 + 6, y0 + 14, x + cw / 2 - 6, y0 + 66), radius=15, fill=r[3]); ctext(dd, x, y0 + 40, r[1].split(' ')[0] + ', AZN', F(32), r[4])
    a0, a1 = y0 + 74, y1 - 10; rh = min(96, (a1 - a0) / len(K)); a0 += (a1 - a0 - rh * len(K)) / 2; L = {key(x): re.sub(r'\s*\((\+[^)]*?)\s*bonus\)', r' \1', str(x['a'])) for r in A for x in D[r[0]]}; fs = min(40, int(rh * .56)); mw = X[0] - cw / 2 - 76
    while fs > 20 and any(dd.textlength(L[k], font=F(fs)) > mw for k in K): fs -= 1
    for n, k in enumerate(K):
        y = a0 + n * rh
        if n: dd.line((56, y, W - 56, y), fill=(42, 75, 176), width=2)
        ctext(dd, 62, y + rh / 2, L[k], F(fs), (214, 228, 250), 'lm')
        for r, x in zip(A, X): q = next((z['p'] for z in D[r[0]] if key(z) == k), ''); ctext(dd, x, y + rh / 2, str(q or '–'), F(min(66, int(rh * .86))), (255, 255, 255))
    return put(im, out)
CC9 = []; CB9 = {}
for sec in s.get('secs', []):
    for it in sec.get('items', []):
        if it.get('pk') and not (it.get('tr') or it.get('ua')):
            try: curcard(it, os.path.join(ROOT, 'pub/og/c', slug9(it['t']) + '.jpg')); CC9.append(slug9(it['t']) + '.jpg')
            except Exception as e: print('og cur', it.get('t'), e)
            if 'cur' in str(sec.get('id')) + str(sec.get('auto') or ''): nm9 = re.sub(r'\s+(TR|UKR)$', '', str(it.get('n') or it.get('t')), flags=re.I); CB9.setdefault(lk9(nm9), [nm9, {}])[1]['ua' if re.search(r':ua$|\bUKR$', str(it.get('k') or '') + ' ' + str(it.get('t') or '').strip(), re.I) else 'tr'] = [x for x in it['pk'] if x.get('p')]
for k9, (nm9, D9) in CB9.items():
    try: curboth(nm9, D9, os.path.join(ROOT, 'pub/og/c', k9 + '.jpg')); CC9.append(k9 + '.jpg')
    except Exception as e: print('og curboth', k9, e)
if os.path.isdir(os.path.join(ROOT, 'pub/og/c')):
    for f9 in os.listdir(os.path.join(ROOT, 'pub/og/c')):
        if f9 not in CC9: os.remove(os.path.join(ROOT, 'pub/og/c', f9))
print('og currency:', len(CC9))

# 11.85 (his pick 45): a shared game link (psstoreaze.com/g/<game>) shows his own card, not the bare PS Store picture: the game's
# cover on the left, its name, his TR / UKR prices and the sale end (or release day) on the right → pub/og/g/<slug>.jpg.
# Only for posts without his own poster picture (those already show his poster); redrawn only when its text or cover changes.
import urllib.request, io, unicodedata
def slugN(n):
    n = unicodedata.normalize("NFD", str(n or "")); n = "".join(c for c in n if unicodedata.category(c) != "Mn").lower()
    n = re.sub(r"[™®©]", "", n); return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", n))[:50] or "oyun"
GI = os.path.join(ROOT, 'pub/og/g.json')
try: GH = json.load(open(GI))
except Exception: GH = {}
allg = [(g, g.get('to') or v.get('to') or '', '') for g in games] + [(it, '', it.get('d') or '') for sec in s.get('secs', []) if sec.get('k') not in ('rev',) for it in sec.get('items', [])]
def wrap(dd, t, f, mw):
    out, cur = [], ''
    for w in t.split():
        if dd.textlength((cur + ' ' + w).strip(), font=f) <= mw: cur = (cur + ' ' + w).strip()
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out
made = 0; keep = {}
# 11.99.27 (his 19:40 "solda oyunun öz posteri, sağda qiymət, endirim varsa bitmə tarixi, amma kart çox böyük olmasın"): every game gets
# a card — his own poster on the left (the store cover when there is no poster), TR / UKR prices large on the right, the end date
def pnum(x):
    try: return float(str(x or '0').replace(',', '.'))
    except Exception: return -1
def poster_ok(g):  # his poster carries its prices in the file name (…-<tr>-<ua>.jpg): an old sale poster under a full price is not used
    i = str(g.get('i') or '').split('?')[0]; m = re.search(r'-(\d+(?:[.,]\d+)?)-(\d+(?:[.,]\d+)?)\.(?:jpe?g|png|webp)$', i)
    return bool(m) and pnum(m[1]) == pnum(g.get('tr')) and pnum(m[2]) == pnum(g.get('ua'))
def cover(g):
    i = str(g.get('i') or '').split('?')[0].lstrip('/') if poster_ok(g) else ''; ps = g.get('ps') or ''
    if i and os.path.exists(os.path.join(ROOT, i)):
        try: return Image.open(os.path.join(ROOT, i)).convert('RGB'), i
        except Exception: pass
    if re.match(r'^https://image\.api\.playstation\.com/', ps):
        try: return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(ps + '?w=720', headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read())).convert('RGB'), ps
        except Exception as e: print('og g skip', g.get('t'), e)
    return None, ''
LDT = {'az': lambda e: e + '-dək', 'ru': lambda e: 'до ' + e, 'en': lambda e: 'until ' + e}; LPP = {'az': 'PS Plus varsa: ', 'ru': 'С PS Plus: ', 'en': 'With PS Plus: '}
def dbar(im, t, x0, w, y):  # the yellow line with the last day; a longer word is made to fit
    dd = ImageDraw.Draw(im); f = 32
    while f > 22 and dd.textlength(t, font=F(f, t)) > w - 20: f -= 1
    tw = dd.textlength(t, font=F(f, t)); dd.rounded_rectangle((x0, y, x0 + w, y + 56), radius=14, fill=(251, 191, 36)); dd.text((x0 + (w - tw) / 2, y + 9 + (32 - f) * .6), t, font=F(f, t), fill=(17, 17, 17))
def sq(cv, tr, ua, end, S=600, trp=None, uap=None, lg='az'):  # 12.36.13 (his 22:49): + the PS Plus price under each store's price  # 11.99.28 (his 19:54 «Et»): WhatsApp shows a small square — the whole card is a square, prices huge
    im=ground(S,S,120) if HK else Image.new('RGB',(S,S)); dd=ImageDraw.Draw(im)
    for y in range(0 if HK else S):
        q=y/S; dd.line([(0,y),(S,y)], fill=(int(8+10*q),int(18+30*q),int(48-10*q)))
    # the cover on the left half, full height
    cw=270; ch=S-40; r=cv.width/cv.height
    if r> cw/ch: nh=ch; nw=int(r*nh); c=cv.resize((nw,nh)).crop(((nw-cw)//2,0,(nw-cw)//2+cw,ch))
    else: nw=cw; nh=int(nw/r); c=cv.resize((nw,nh)).crop((0,0,cw,ch))
    m=Image.new('L',(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw,ch),radius=24,fill=255); im.paste(c,(20,20),m)
    x0=20+cw+18; w=S-x0-18
    rows=[(l,v,c1,tc,pv) for l,v,c1,tc,pv in (('TR',tr,(225,29,72),(255,255,255),trp),('UKR',ua,(250,204,21),(17,17,17),uap)) if v]
    bh=(S-40-(70 if end else 0)-14*(len(rows)-1))//max(1,len(rows)); y=20
    for lab,val,col,tc,pv in rows:
        dd.rounded_rectangle((x0,y,x0+w,y+bh),radius=24,fill=(20,36,72))
        lw=dd.textlength(lab,font=F(40)); dd.rounded_rectangle((x0+(w-lw-36)//2,y+18,x0+(w+lw+36)//2,y+72),radius=14,fill=col); dd.text((x0+(w-lw)//2,y+20),lab,font=F(40),fill=tc)
        pt=str(val)
        if pv:  # the price with a small AZN beside it, the PS Plus price in a yellow pill under it
            pf=min(110,int((bh-72-62-8)/1.05))
            while pf>44 and dd.textlength(pt,font=F(pf))+dd.textlength('AZN',font=F(28))+10>w-20: pf-=4
            pw=dd.textlength(pt,font=F(pf)); aw=dd.textlength('AZN',font=F(28)); px_=x0+(w-pw-aw-10)/2; py_=y+72+((bh-72-62)-pf*1.2)/2
            dd.text((px_,py_),pt,font=F(pf),fill=(255,255,255)); dd.text((px_+pw+10,py_+pf*1.2-40),'AZN',font=F(28),fill=(190,205,230))
        else:
            pf=min(130,int((bh-72-46-14)/1.05))
            while pf>50 and dd.textlength(pt,font=F(pf))>w-20: pf-=6
            pw=dd.textlength(pt,font=F(pf)); dd.text((x0+(w-pw)/2,y+74),pt,font=F(pf),fill=(255,255,255))
        if pv:
            pl=LPP[lg]+str(pv)+' AZN'; ps_=32
            while ps_>20 and dd.textlength(pl,font=F(ps_, pl))>w-40: ps_-=2
            plw=dd.textlength(pl,font=F(ps_, pl)); dd.rounded_rectangle((x0+12,y+bh-56,x0+w-12,y+bh-12),radius=12,fill=(255,214,10)); dd.text((x0+(w-plw)/2,y+bh-54+(40-ps_*1.2)/2),pl,font=F(ps_, pl),fill=(17,17,17))
        else:
            aw=dd.textlength('AZN',font=F(34)); dd.text((x0+(w-aw)/2,y+bh-50),'AZN',font=F(34),fill=(190,205,230))
        y+=bh+14
    if HK in ('ny','nyp'): hol.snow(im, x0, x0+w, 20)
    if end:
        dbar(im, LDT[lg](end), x0, w, y)
    return im

# a new holiday redraws every card: the store covers are read side by side, not one after another
import concurrent.futures as cf
CV = {}
def pre(g):
    try: CV[id(g)] = cover(g)
    except Exception: pass
_sn, _need = set(), []
for g, end, rel in allg:
    t = g.get('t')
    if not t or not (g.get('tr') or g.get('ua')) or slugN(t) in _sn: continue
    _sn.add(slugN(t)); src = (str(g.get('i') or '') if poster_ok(g) else '') or (g.get('ps') or ''); sl = slugN(t)
    if src and not (GH.get(sl) == hashlib.md5(json.dumps([t, g.get('tr'), g.get('ua'), g.get('trp'), g.get('uap'), end, rel, src, 'v6' + HK + ('L3' if g.get('trp') or g.get('uap') else '')]).encode()).hexdigest()[:12] and os.path.exists(os.path.join(ROOT, 'pub/og/g', sl + '.jpg'))): _need.append(g)
with cf.ThreadPoolExecutor(10) as ex_: list(ex_.map(pre, _need))
seen = set()
for g, end, rel in allg:
    t = g.get('t')
    if not t or not (g.get('tr') or g.get('ua')): continue
    if slugN(t) in seen: continue  # the sale list first, a section's copy of the same game does not overwrite it
    seen.add(slugN(t))
    src = (str(g.get('i') or '') if poster_ok(g) else '') or (g.get('ps') or '')
    if not src: continue
    sl = slugN(t); sig = hashlib.md5(json.dumps([t, g.get('tr'), g.get('ua'), g.get('trp'), g.get('uap'), end, rel, src, 'v6' + HK + ('L3' if g.get('trp') or g.get('uap') else '')]).encode()).hexdigest()[:12]
    out = os.path.join(ROOT, 'pub/og/g', sl + '.jpg')
    if GH.get(sl) == sig and os.path.exists(out) and os.path.exists(os.path.join(ROOT, 'pub/og/s', sl + '.jpg')): keep[sl] = sig; continue
    cv, _ = CV.pop(id(g), None) or cover(g)
    if cv is None:
        if sl in GH and os.path.exists(out): keep[sl] = GH[sl]  # the store did not answer: the old card stays until next time
        continue
    keep[sl] = sig
    im = ground(); dd = ImageDraw.Draw(im)
    ch = H - 60; cw = int(cv.width * ch / cv.height)
    if cw > 520: cw = 520; ch = int(cv.height * cw / cv.width)
    cv = cv.resize((cw, ch)); m = Image.new('L', (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw, ch), radius=22, fill=255); im.paste(cv, (30, (H - ch) // 2), m)
    x0 = 30 + cw + 44; mw = W - x0 - 40
    lg = logo.resize((52, 52)); im.paste(lg, (x0, 40), lg); hol.name(im, x0 + 62, 43, 36)
    fs = 42; up = t.replace('i', 'İ').upper()
    while fs > 26 and len(wrap(dd, up, F(fs), mw)) > 2: fs -= 2
    y = 118
    for ln in wrap(dd, up, F(fs), mw)[:2]: dd.text((x0, y), ln, font=F(fs), fill=(255, 255, 255)); y += int(fs * 1.18)
    y += 20
    for lab, val, col, tc, pv in (('TR', g.get('tr'), (225, 29, 72), (255, 255, 255), g.get('trp')), ('UKR', g.get('ua'), (250, 204, 21), (17, 17, 17), g.get('uap'))):
        if not val: continue
        bh = 92; dd.rounded_rectangle((x0, y, x0 + mw, y + bh), radius=22, fill=(20, 36, 72))
        lw = dd.textlength(lab, font=F(32)); dd.rounded_rectangle((x0 + 18, y + 23, x0 + 18 + lw + 28, y + 69), radius=13, fill=col); dd.text((x0 + 32, y + 26), lab, font=F(32), fill=tc)
        px = x0 + 18 + lw + 28 + 24; pt = str(val); pf = 64
        pl = ('PS Plus varsa ' + str(pv)) if pv else ''; plw = (dd.textlength(pl, font=F(28)) + 28) if pl else 0
        while pf > 40 and px + dd.textlength(pt, font=F(pf)) + 90 + plw > x0 + mw: pf -= 4
        dd.text((px, y + (bh - pf * 1.2) / 2), pt, font=F(pf), fill=(255, 255, 255)); pw = dd.textlength(pt, font=F(pf)); dd.text((px + pw + 10, y + bh / 2 - 6), 'AZN', font=F(30), fill=(190, 205, 230))
        if pl: bx1 = x0 + mw - 16; dd.rounded_rectangle((bx1 - plw, y + 24, bx1, y + 68), radius=12, fill=(255, 214, 10)); dd.text((bx1 - plw + 14, y + 29), pl, font=F(28), fill=(17, 17, 17))
        if HK in ('ny', 'nyp') and lab == 'TR': hol.snow(im, x0, x0 + mw, y)
        y += bh + 14
    note = ('Endirim ' + end + '-dək') if end else ('Çıxış: ' + rel) if rel else ''
    if note: y += 4; lw = dd.textlength(note, font=F(30)); dd.rounded_rectangle((x0, y, x0 + lw + 36, y + 50), radius=12, fill=(251, 191, 36)); dd.text((x0 + 18, y + 8), note, font=F(30), fill=(17, 17, 17))
    os.makedirs(os.path.dirname(out), exist_ok=True); im.save(out, quality=82, optimize=True)
    so = os.path.join(ROOT, 'pub/og/s', sl + '.jpg'); os.makedirs(os.path.dirname(so), exist_ok=True); sq(cv, g.get('tr'), g.get('ua'), end, trp=g.get('trp'), uap=g.get('uap')).save(so, quality=84, optimize=True)
    if g.get('trp') or g.get('uap'):  # 02.01.2027: words stand between its prices too, so it is drawn whole in Russian and English
        for lg in ('ru', 'en'): lo = os.path.join(ROOT, 'pub/og/l', lg + '-g-' + sl + '.jpg'); os.makedirs(os.path.dirname(lo), exist_ok=True); sq(cv, g.get('tr'), g.get('ua'), end, trp=g.get('trp'), uap=g.get('uap'), lg=lg).save(lo, quality=84, optimize=True)
    GH[sl] = sig; made += 1
for k in list(GH):
    if k not in keep:
        GH.pop(k, None)
        try: os.remove(os.path.join(ROOT, 'pub/og/g', k + '.jpg'))
        except Exception: pass
        try: os.remove(os.path.join(ROOT, 'pub/og/s', k + '.jpg'))
        except Exception: pass
# 02.01.2027 (his pick 107/6): the last day in Russian and English: only the place of the date (304..592 × 512..592), the site puts it on the square card (api/_jpx.js); the same ground and the same quality, so the blocks fit
LD = os.path.join(ROOT, 'pub/og/l'); os.makedirs(LD, exist_ok=True); _ends = sorted({e for g, e, r_ in allg if e and slugN(g.get('t')) in GH}); _want = set()
_gr = ground(600, 600, 120) if HK else Image.new('RGB', (600, 600))
if not HK:
    for y_ in range(600): q_ = y_ / 600; ImageDraw.Draw(_gr).line([(0, y_), (600, y_)], fill=(int(8 + 10 * q_), int(18 + 30 * q_), int(48 - 10 * q_)))
for e_ in _ends:
    for lg in ('ru', 'en'):
        t_ = _gr.copy(); dbar(t_, LDT[lg](e_), 308, 274, 524); fn = lg + '-' + e_ + '.jpg'; _want.add(fn); b_ = io.BytesIO(); t_.crop((304, 512, 592, 592)).save(b_, 'JPEG', quality=84); fp_ = os.path.join(LD, fn)
        if not os.path.exists(fp_) or open(fp_, 'rb').read() != b_.getvalue(): open(fp_, 'wb').write(b_.getvalue())
for fn in os.listdir(LD):
    if fn not in _want and not (re.match(r'(ru|en)-g-(.+)\.jpg$', fn) and fn[5:-4] in GH and any(slugN(g.get('t')) == fn[5:-4] and (g.get('trp') or g.get('uap')) for g, _, _ in allg)): os.remove(os.path.join(LD, fn))
json.dump(GH, open(GI, 'w'), separators=(',', ':'))
print('og games:', made, 'made,', len(GH), 'in all')
