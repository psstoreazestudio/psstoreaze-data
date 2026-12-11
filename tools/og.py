# 10.48 link preview picture (pub/og.jpg, 1200×630) for WhatsApp / Instagram / Telegram: logo, the sale strip (name + last end date)
# and the 4 most popular sale posters. Made by GitHub (og.yml) whenever pub/vitrin.json or pub/site.json changes.
import json, os, re, datetime, hashlib
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(R)
F = lambda s: ImageFont.truetype(os.path.join(R, 'm800.ttf'), s)
v = json.load(open(os.path.join(ROOT, 'pub/vitrin.json'))); s = json.load(open(os.path.join(ROOT, 'pub/site.json')))
def dmy(x):
    m = re.match(r'^(\d{1,2})\.(\d{1,2})\.(\d{4})$', str(x or ''))
    return datetime.date(int(m[3]), int(m[2]), int(m[1])) if m else None
today = datetime.date.today()
games = [g for g in v.get('games', []) if (dmy(g.get('to') or v.get('to')) or today) >= today]
last = max([d for d in (dmy(g.get('to') or v.get('to')) for g in games) if d] or [None]) if games else None
name = (v.get('name') or '').strip()
W, H = 1200, 630
img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
for x in range(W):
    t = x / W; d.line([(x, 0), (x, H)], fill=(int(8 + 10 * t), int(18 + 30 * t), int(48 - 10 * t)))
logo = Image.open(os.path.join(R, 'icon-192.png')).convert('RGBA').resize((92, 92)); img.paste(logo, (48, 40), logo)
d.text((156, 44), 'PsStore', font=F(58), fill=(43, 140, 255)); w = d.textlength('PsStore', font=F(58)); d.text((156 + w, 44), 'Aze', font=F(58), fill=(61, 220, 90))
d.text((158, 108), 'PlayStation dünyasına dair hər şey!', font=F(24), fill=(200, 215, 235))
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
x = 48; ph = H - top - 28
for p in paths:
    im = Image.open(p).convert('RGB'); w = int(im.width * ph / im.height); im = im.resize((w, ph))
    if x + w > W - 40: break
    m = Image.new('L', (w, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w, ph), radius=18, fill=255); img.paste(im, (x, top), m); x += w + 16
out = os.path.join(ROOT, 'pub/og.jpg'); tmp = out + '.new.jpg'
img.save(tmp, quality=86, optimize=True)
old = open(out, 'rb').read() if os.path.exists(out) else b''
new = open(tmp, 'rb').read()
if hashlib.md5(old).digest() == hashlib.md5(new).digest(): os.remove(tmp); print('og: same')
else: os.replace(tmp, out); print('og: updated', name, last, len(paths))

# 11.23 (his wish 07.12 19:12): every section's link (psstoreaze.com/b/<name>) has its own preview picture: pub/og/<name>.jpg —
# logo, a yellow strip with the section's name (and the sale's last day for Endirim) and that section's first 4 posters
def card(label, end, files, out):
    im = Image.new('RGB', (W, H)); dd = ImageDraw.Draw(im)
    for x in range(W):
        t = x / W; dd.line([(x, 0), (x, H)], fill=(int(8 + 10 * t), int(18 + 30 * t), int(48 - 10 * t)))
    im.paste(logo, (48, 40), logo)
    dd.text((156, 44), 'PsStore', font=F(58), fill=(43, 140, 255)); ww = dd.textlength('PsStore', font=F(58)); dd.text((156 + ww, 44), 'Aze', font=F(58), fill=(61, 220, 90))
    dd.text((158, 108), 'PlayStation dünyasına dair hər şey!', font=F(24), fill=(200, 215, 235))
    tp = 168; up = label.replace('i', 'İ').upper()
    dd.rounded_rectangle((48, tp, 1152, tp + 84), radius=20, fill=(251, 191, 36)); fs = 40
    while fs > 24 and dd.textlength(up, font=F(fs)) > (700 if end else 1040): fs -= 2
    dd.text((76, tp + 42 - fs * 0.62), up, font=F(fs), fill=(17, 17, 17))
    if end:
        lt = end + '-dək'; lw = dd.textlength(lt, font=F(32))
        dd.rounded_rectangle((1128 - lw - 44, tp + 16, 1128, tp + 68), radius=12, fill=(17, 17, 17)); dd.text((1128 - lw - 22, tp + 22), lt, font=F(32), fill=(251, 191, 36))
    tp += 104; x = 48; ph = H - tp - 28
    for f in files:
        try: pim = Image.open(f).convert('RGB')
        except Exception: continue
        w = int(pim.width * ph / pim.height); pim = pim.resize((w, ph))
        if x + w > W - 40: break
        m = Image.new('L', (w, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w, ph), radius=18, fill=255); im.paste(pim, (x, tp), m); x += w + 16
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
for g, end, rel in allg:
    t = g.get('t'); ps = g.get('ps') or ''
    if not t or g.get('i') or not re.match(r'^https://image\.api\.playstation\.com/', ps): continue
    sl = slugN(t); sig = hashlib.md5(json.dumps([t, g.get('tr'), g.get('ua'), end, rel, ps]).encode()).hexdigest()[:12]; keep[sl] = sig
    out = os.path.join(ROOT, 'pub/og/g', sl + '.jpg')
    if GH.get(sl) == sig and os.path.exists(out): continue
    try: cv = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(ps + '?w=720', headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read())).convert('RGB')
    except Exception as e: print('og g skip', sl, e); continue
    im = Image.new('RGB', (W, H)); dd = ImageDraw.Draw(im)
    for x in range(W):
        q = x / W; dd.line([(x, 0), (x, H)], fill=(int(8 + 10 * q), int(18 + 30 * q), int(48 - 10 * q)))
    ch = H - 60; cw = int(cv.width * ch / cv.height)
    if cw > 560: cw = 560; ch = int(cv.height * cw / cv.width)
    cv = cv.resize((cw, ch)); m = Image.new('L', (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw, ch), radius=22, fill=255); im.paste(cv, (30, (H - ch) // 2), m)
    x0 = 30 + cw + 40; mw = W - x0 - 40
    im.paste(logo.resize((64, 64)), (x0, 36), logo.resize((64, 64))); dd.text((x0 + 76, 44), 'PsStore', font=F(40), fill=(43, 140, 255)); ww = dd.textlength('PsStore', font=F(40)); dd.text((x0 + 76 + ww, 44), 'Aze', font=F(40), fill=(61, 220, 90))
    fs = 52; up = t.replace('i', 'İ').upper()
    while fs > 28 and len(wrap(dd, up, F(fs), mw)) > 3: fs -= 2
    y = 130
    for ln in wrap(dd, up, F(fs), mw)[:3]: dd.text((x0, y), ln, font=F(fs), fill=(255, 255, 255)); y += int(fs * 1.15)
    y += 18
    for lab, val, col in (('TR', g.get('tr'), (225, 29, 72)), ('UKR', g.get('ua'), (250, 204, 21))):
        if not val: continue
        tx = lab + ' hesab: ' + str(val) + ' AZN'; dd.rounded_rectangle((x0, y, x0 + 14, y + 52), radius=6, fill=col); dd.text((x0 + 28, y + 4), tx, font=F(40), fill=(255, 255, 255)); y += 66
    note = ('Endirim ' + end + '-dək') if end else ('Çıxış: ' + rel) if rel else ''
    if note: y += 6; lw = dd.textlength(note, font=F(30)); dd.rounded_rectangle((x0, y, x0 + lw + 36, y + 50), radius=12, fill=(251, 191, 36)); dd.text((x0 + 18, y + 8), note, font=F(30), fill=(17, 17, 17))
    os.makedirs(os.path.dirname(out), exist_ok=True); im.save(out, quality=84, optimize=True); GH[sl] = sig; made += 1
for k in list(GH):
    if k not in keep:
        GH.pop(k, None)
        try: os.remove(os.path.join(ROOT, 'pub/og/g', k + '.jpg'))
        except Exception: pass
json.dump(GH, open(GI, 'w'), separators=(',', ':'))
print('og games:', made, 'made,', len(GH), 'in all')
