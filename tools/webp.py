# 10.58 Daha yüngül şəkillər (his pick 21): a WebP copy of every site picture, about half the size.
# pub/w/<dir>/<stem>-<v>.webp, where v is the same hash the app puts in the picture's ?v= (computed from the jpg/png
# bytes the same way), so the site's /api/d only serves a WebP made from exactly that picture; anything else falls back to
# the original. Copies of pictures that changed or were removed are deleted.
import base64, os, sys, io
from PIL import Image
def hsh(s):
    h = 5381
    for i in range(0, len(s), 7): h = ((h * 33) ^ ord(s[i])) & 0xFFFFFFFF
    return b36(h) + b36(len(s))
def b36(n):
    d = "0123456789abcdefghijklmnopqrstuvwxyz"; o = ""
    while True:
        o = d[n % 36] + o; n //= 36
        if not n: return o
root = sys.argv[1] if len(sys.argv) > 1 else "pub"
want, made, before, after = set(), 0, 0, 0
for d in ("g", "s", "svc", "ban"):
    src = os.path.join(root, d)
    if not os.path.isdir(src): continue
    for f in sorted(os.listdir(src)):
        stem, ext = os.path.splitext(f)
        if ext.lower() not in (".jpg", ".jpeg", ".png"): continue
        b = open(os.path.join(src, f), "rb").read()
        mime = "image/png" if ext.lower() == ".png" else "image/jpeg"
        v = hsh("data:" + mime + ";base64," + base64.b64encode(b).decode())
        out = os.path.join(root, "w", d, stem + "-" + v + ".webp"); want.add(out)
        if os.path.exists(out): continue
        try:
            im = Image.open(io.BytesIO(b)); im.load()
            if im.mode not in ("RGB", "RGBA"): im = im.convert("RGBA" if "A" in im.mode else "RGB")
            buf = io.BytesIO(); im.save(buf, "WEBP", quality=82, method=6); w = buf.getvalue()
        except Exception as e:
            print("skip", f, e); continue
        if len(w) >= len(b) * 0.95: w = None
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if w is None: print("no gain", f); want.discard(out); continue
        open(out, "wb").write(w); made += 1; before += len(b); after += len(w)
gone = 0
wr = os.path.join(root, "w")
if os.path.isdir(wr):
    for d, _, fs in os.walk(wr):
        for f in fs:
            p = os.path.join(d, f)
            if p not in want: os.remove(p); gone += 1
print("webp made", made, "removed", gone, ("%d KB -> %d KB" % (before // 1024, after // 1024)) if made else "")
