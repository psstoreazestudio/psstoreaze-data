# 23.12.2026 (his 14:18: «linkin şəkli saytın bayram əhval-ruhiyyəsinə uyğun olsun»): the link pictures wear the same holiday as the site.
# The days are the site's own (pub/v.js: HFIX, HREL, HUZN, site.json opt.hol); pictures in tools/hol are the site's winter / Novruz scenes.
import os, random, datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hol')
FIX = [('12-15', '12-31', 'ny'), ('01-01', '01-07', 'ny'), ('02-11', '02-14', 'val'), ('03-05', '03-08', 'w8'), ('03-13', '03-25', 'nov'), ('05-27', '05-28', 'flag'), ('06-14', '06-15', 'flag'), ('06-25', '06-26', 'flag'), ('10-17', '10-18', 'flag'), ('11-07', '11-09', 'flag'), ('10-29', '10-31', 'hal'), ('12-01', '12-03', 'psd')]
REL = {2027: [('03-07', '03-11'), ('05-14', '05-18')], 2028: [('02-24', '02-28'), ('05-02', '05-06')], 2029: [('02-12', '02-16'), ('04-22', '04-26')], 2030: [('02-02', '02-06'), ('04-11', '04-15')]}
MOURN = ('01-20', '02-26', '09-27')
def key(site, now=None):
    """'' or ny / nyp (1–5 January, the gold year) / nov / eid / flag / val (14 February) / w8 (8 March)"""
    d = now or (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=4)); md = d.strftime('%m-%d'); opt = (site.get('opt') or {}); p = opt.get('hol') or 'auto'
    iso = d.strftime('%Y-%m-%d'); sale = 'sale' if str(opt.get('sale') or '') >= iso else ''  # 12.66: a big sale he turned on until that day
    if md in MOURN: return ''
    if p == 'off': return sale
    if p == 'auto' and opt.get('bday') == md: return 'bday'  # 12.66: the shop's birthday
    k = p if p in ('ny', 'nov', 'eid', 'flag', 'val', 'w8', 'hal', 'psd') else ''
    if p == 'auto':
        for a, b, x in FIX:
            if a <= md <= b and (not k or x == 'nov'): k = x
        if k != 'nov':
            for a, b in REL.get(d.year, []):
                if a <= md <= b: k = 'eid'
        k = {'02-14': 'val', '03-08': 'w8'}.get(md, k)  # the day itself wins over Ramazan bayramı, as on the site
    if k == 'eid' and REL.get(d.year) and REL[d.year][0][1] < md <= REL[d.year][1][1]: k = 'qur'  # 12.65: Qurban has its own scene
    return 'nyp' if k == 'ny' and '01-01' <= md <= '01-05' else k or (sale if p == 'auto' else '')
_c = {}
def art(n, h=None):
    if (n, h) not in _c:
        im = Image.open(os.path.join(R, n + '.webp')).convert('RGBA'); _c[(n, h)] = im.resize((round(im.width * h / im.height), h), Image.LANCZOS) if h else im
    return _c[(n, h)]
COL = {'ny': ((10, 59, 208), (6, 26, 110), (3, 12, 58)), 'nov': ((20, 92, 176), (14, 74, 92), (6, 40, 34)), 'eid': ((8, 92, 98), (6, 52, 74), (4, 22, 48)), 'qur': ((91, 42, 99), (58, 35, 80), (18, 48, 47)), 'flag': ((10, 59, 208), (6, 26, 110), (3, 12, 58)), 'val': ((86, 30, 120), (56, 18, 92), (26, 8, 48)), 'w8': ((44, 44, 128), (34, 56, 104), (16, 60, 50)), 'hal': ((58, 20, 88), (38, 12, 62), (18, 6, 31)), 'psd': ((10, 59, 208), (6, 32, 127), (3, 12, 58)), 'bday': ((40, 64, 210), (58, 31, 156), (31, 15, 92)), 'sale': ((74, 24, 176), (52, 18, 140), (22, 15, 86))}
def bg(W, H, k, land=150, big=False):
    """the ground of a card: colour, sky and the scene at the bottom"""
    a, b, c = COL['ny' if k == 'nyp' else k]; im = Image.new('RGB', (1, H))
    for y in range(H):
        t = y / H; p, q, u = (a, b, t / .6) if t < .6 else (b, c, (t - .6) / .4); im.putpixel((0, y), tuple(int(p[i] + (q[i] - p[i]) * u) for i in range(3)))
    im = im.resize((W, H)).convert('RGBA'); d = ImageDraw.Draw(im, 'RGBA'); rn = random.Random(7)
    if k in ('ny', 'nyp'):
        au = art('aur').resize((W, int(H * .42))); im.alpha_composite(au, (0, 0))
        if k == 'nyp' and big:
            for x, y, z in ((W - 250, -40, 230), (W - 470, 10, 150)): f = art('fw').resize((z, z)); im.alpha_composite(f, (x, max(0, y)))
        for _ in range(int(W * H / 6500)): x, y, r = rn.random() * W, rn.random() * H, rn.choice((1, 1.5, 2, 3)); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rn.randint(110, 230)))
    if k in ('eid', 'qur'):
        for _ in range(60): x, y = rn.random() * W, rn.random() * H * .8; r = rn.choice((1, 2, 2.5)); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 224, 130, rn.randint(90, 200)))
        if big and k == 'eid':
            S = min(140, H // 4); m = Image.new('L', (S * 4, S * 4), 0); md = ImageDraw.Draw(m); md.ellipse((0, 0, S * 4 - 1, S * 4 - 1), fill=255); md.ellipse((S * 1.25, -S * .35, S * 4.7, S * 3.1), fill=0); m = m.resize((S, S), Image.LANCZOS); im.paste((255, 213, 79), (W - S - 46, 10), m)
    if k in ('ny', 'nyp', 'nov', 'val', 'w8', 'eid', 'qur', 'flag', 'hal', 'psd', 'bday', 'sale'):
        l = art(k, land); x = (W - l.width) // 2
        while x > 0: x -= l.width
        while x < W: im.alpha_composite(l.crop((max(0, -x), 0, min(l.width, W - x), land)), (max(0, x), H - land)); x += l.width
    return im.convert('RGB')
def snow(im, x0, x1, y):
    """a cap of snow on the upper edge of a box"""
    rn = random.Random(int(x0 + y)); w = int(x1 - x0) + 16; m = Image.new('L', (w * 2, 60), 0); d = ImageDraw.Draw(m); d.rounded_rectangle((4, 14, w * 2 - 4, 38), radius=14, fill=255); x = 14
    while x < w * 2 - 30: r = rn.randint(12, 22); d.ellipse((x - r, 18 - r * .5, x + r, 18 + r), fill=255); x += r + rn.randint(4, 14)
    m = m.resize((w, 30), Image.LANCZOS); sh = Image.new('RGB', (w, 30), (150, 180, 232)); im.paste(sh, (int(x0) - 8, int(y) - 12), m); im.paste((247, 251, 255), (int(x0) - 8, int(y) - 15), m)
def name(im, x, y, size):
    """«PsStoreAze» in the PlayStation style, always"""
    f = ImageFont.truetype(os.path.join(R, 'name.ttf'), size); d = ImageDraw.Draw(im); d.text((x, y), 'PsStore', font=f, fill=(167, 203, 255)); w = d.textlength('PsStore', font=f); d.text((x + w, y), 'Aze', font=f, fill=(79, 226, 118)); return w + d.textlength('Aze', font=f)
