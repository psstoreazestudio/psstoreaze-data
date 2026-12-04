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
