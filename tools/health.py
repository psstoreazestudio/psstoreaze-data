# 11.41 (his pick 93): every morning the site is checked like a customer would see it; the result goes to pub/health.json,
# which the Pro app reads (notification + Sayt paneli → Problemlər). Nothing on the site is changed here.
import json, time, random, urllib.request, concurrent.futures as cf
SITE = "https://psstoreaze.com"; RAW = "https://raw.githubusercontent.com/psstoreazestudio/psstoreaze-data/main/"
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36 PsStoreAzeHealth"
def get(u, head=False, ua=UA, timeout=25):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, method="HEAD" if head else "GET", headers={"User-Agent": ua}), timeout=timeout)
        return r.status, (b"" if head else r.read())
    except urllib.error.HTTPError as e: return e.code, b""
    except Exception: return 0, b""
P = []; t0 = time.time()
st, body = get(SITE + "/?t=" + str(int(t0)))
if st != 200 or b"psstoreaze-public" not in body: P.append("Ana səhifə açılmır (" + str(st) + ")")
sec = round(time.time() - t0, 1)
if sec > 6: P.append("Ana səhifə gec açılır: " + str(sec) + " san")
st, vb = get(RAW + "pub/vitrin.json?t=" + str(int(t0)))
try: V = json.loads(vb)
except Exception: V = None; P.append("Endirim siyahısı (vitrin.json) oxunmur")
S = None
try: S = json.loads(get(RAW + "pub/site.json")[1])
except Exception: P.append("Sayt bölmələri (site.json) oxunmur")
imgs = []
if V:
    for g in V.get("games", []):
        if g.get("i", "").startswith("/pub/"): imgs.append((g.get("t", "?"), g["i"].split("?")[0].lstrip("/")))
    if not V.get("games"): P.append("Saytda endirimdə oyun yoxdur")
if S:
    for x in S.get("secs", []):
        for it in x.get("items", []) or []:
            if str(it.get("i", "")).startswith("/pub/"): imgs.append((it.get("t", "?"), it["i"].split("?")[0].lstrip("/")))
def chk(p): return p, get(RAW + p[1], head=True)[0]
with cf.ThreadPoolExecutor(16) as ex: res = list(ex.map(chk, imgs))
bad = [p[0] for p, s in res if s != 200]
if bad: P.append(str(len(bad)) + " posterin şəkli açılmır: " + ", ".join(bad[:5]) + (" …" if len(bad) > 5 else ""))
if imgs:
    t, p = random.choice(imgs); s, _ = get(SITE + "/api/d?p=" + p + "&w=1", head=False)
    if s != 200: P.append("Şəkil ötürücüsü (/api/d) işləmir (" + str(s) + ")")
if V and V.get("games"):
    import re, unicodedata
    def slug(n): n = unicodedata.normalize("NFD", n); n = "".join(c for c in n if unicodedata.category(c) != "Mn").lower(); n = re.sub(r"[™®©]", "", n); return re.sub(r"[^a-z0-9]+", "-", n).strip("-")[:50]
    for g in random.sample(V["games"], min(3, len(V["games"]))):
        s, _ = get(SITE + "/g/" + slug(g["t"]), ua="Googlebot/2.1")
        if s != 200: P.append("Oyun səhifəsi açılmır: " + g["t"] + " (" + str(s) + ")")
for u in ("/sitemap.xml", "/robots.txt"):
    s, _ = get(SITE + u, head=False)
    if s != 200: P.append(u + " açılmır (" + str(s) + ")")
out = {"at": int(time.time() * 1000), "ok": not P, "problems": P, "checked": {"images": len(imgs), "home_sec": sec}}
old = None
try: old = json.load(open("pub/health.json"))
except Exception: pass
json.dump(out, open("pub/health.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
