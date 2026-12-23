# 10.48 link preview picture (pub/og.jpg, 1200×630) for WhatsApp / Instagram / Telegram: logo, the sale strip (name + last end date)
# and the 4 most popular sale posters. Made by GitHub (og.yml) whenever pub/vitrin.json or pub/site.json changes.
import json, os, re, datetime, hashlib, collections
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(R)
F = lambda s: ImageFont.truetype(os.path.join(R, 'm800.ttf'), s)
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
SEC = []
SEC.append(('endirim', name or 'Endirim', last.strftime('%d.%m.%Y') if last else '', files(pool + list(ex.get('games') or []))))
NM = {'pre': 'on-sifaris', 'new': 'yeni-oyunlar', 'ask': 'cox-sorusulan', 'all': 'oyunlar', 'a-cur': 'oyun-valyutasi'}
for sec in s.get('secs', []):
    if sec.get('k') == 'rev' or not sec.get('items'): continue
    slug = NM.get(sec['id']) or re.sub(r'^[ca]-', '', sec['id'])
    SEC.append((slug, sec.get('t') or slug, '', files(sec['items'])))
svc = [x for x in v.get('svc', []) if x]
for k, slug, label in (('plus', 'ps-plus', 'PS Plus'), ('ea', 'ea-play', 'EA Play'), ('bal', 'balans', 'Balans artımı'), ('oth', 'abunelikler', 'Abunəliklər')):
    SEC.append((slug, label, '', files([x for x in svc if x.get('s') == k] + list(ex.get(k) or []))))
sale = [x for x in svc if x.get('s') == 'plus' and x.get('sale')]
if sale and (dmy(sale[0].get('to')) or today) >= today: SEC.append(('ps-plus-endirim', 'PS Plus endirimi', sale[0].get('to') or '', files(sale + list(ex.get('plussale') or []))))
ch = [slug for slug, label, end, fl in SEC if fl and card(label, end, fl, os.path.join(ROOT, 'pub/og', slug + '.jpg'))]
print('og sections:', len(SEC), 'changed:', ch)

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
def sq(cv, tr, ua, end, S=600, trp=None, uap=None):  # 12.36.13 (his 22:49): + the PS Plus price under each store's price  # 11.99.28 (his 19:54 «Et»): WhatsApp shows a small square — the whole card is a square, prices huge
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
            pl='PS Plus varsa: '+str(pv)+' AZN'; ps_=32
            while ps_>20 and dd.textlength(pl,font=F(ps_))>w-24: ps_-=2
            plw=dd.textlength(pl,font=F(ps_)); dd.rounded_rectangle((x0+12,y+bh-56,x0+w-12,y+bh-12),radius=12,fill=(255,214,10)); dd.text((x0+(w-plw)/2,y+bh-54+(40-ps_*1.2)/2),pl,font=F(ps_),fill=(17,17,17))
        else:
            aw=dd.textlength('AZN',font=F(34)); dd.text((x0+(w-aw)/2,y+bh-50),'AZN',font=F(34),fill=(190,205,230))
        y+=bh+14
    if HK in ('ny','nyp'): hol.snow(im, x0, x0+w, 20)
    if end:
        t=end+'-dək'; tw=dd.textlength(t,font=F(32)); dd.rounded_rectangle((x0,y,x0+w,y+56),radius=14,fill=(251,191,36)); dd.text((x0+(w-tw)/2,y+9),t,font=F(32),fill=(17,17,17))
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
    if src and not (GH.get(sl) == hashlib.md5(json.dumps([t, g.get('tr'), g.get('ua'), g.get('trp'), g.get('uap'), end, rel, src, 'v6' + HK]).encode()).hexdigest()[:12] and os.path.exists(os.path.join(ROOT, 'pub/og/g', sl + '.jpg'))): _need.append(g)
with cf.ThreadPoolExecutor(10) as ex_: list(ex_.map(pre, _need))
seen = set()
for g, end, rel in allg:
    t = g.get('t')
    if not t or not (g.get('tr') or g.get('ua')): continue
    if slugN(t) in seen: continue  # the sale list first, a section's copy of the same game does not overwrite it
    seen.add(slugN(t))
    src = (str(g.get('i') or '') if poster_ok(g) else '') or (g.get('ps') or '')
    if not src: continue
    sl = slugN(t); sig = hashlib.md5(json.dumps([t, g.get('tr'), g.get('ua'), g.get('trp'), g.get('uap'), end, rel, src, 'v6' + HK]).encode()).hexdigest()[:12]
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
    GH[sl] = sig; made += 1
for k in list(GH):
    if k not in keep:
        GH.pop(k, None)
        try: os.remove(os.path.join(ROOT, 'pub/og/g', k + '.jpg'))
        except Exception: pass
        try: os.remove(os.path.join(ROOT, 'pub/og/s', k + '.jpg'))
        except Exception: pass
json.dump(GH, open(GI, 'w'), separators=(',', ':'))
print('og games:', made, 'made,', len(GH), 'in all')
