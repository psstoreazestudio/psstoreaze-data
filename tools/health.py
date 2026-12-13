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
# 11.86.11 (his pick 233): every picture a customer can see — Endirim, every section, the extra lists, services, Gözlənilənlər —
# the post's own poster (/pub/…) and, when that is missing or broken, the PlayStation Store picture the site falls back to.
# A card is "broken" only when nothing it could show opens. The list (badimg) goes to the app's Sağlamlıq yoxlaması / Problemlər.
PSCDN = "https://image.api.playstation.com/"
def url(u):
    u = str(u or "").split("?")[0]
    if not u: return ""
    if u.startswith("/pub/") or u.startswith("pub/"): return RAW + u.lstrip("/")
    if u.startswith("http"): return u
    if u.startswith("vulcan/") or u.startswith("cdn/"): return PSCDN + u
    return ""
cards = []
def add(it, sec):
    if not isinstance(it, dict): return
    t = it.get("t") or it.get("n") or "?"; own = url(it.get("i") or it.get("u")); ps = url(it.get("ps") or it.get("img"))
    if own or ps: cards.append({"t": t, "sec": sec, "own": own, "ps": ps})
if V:
    for g in V.get("games", []): add(g, "Endirim")
    for g in V.get("svc", []) or []: add(g, "Xidmətlər")
    if not V.get("games"): P.append("Saytda endirimdə oyun yoxdur")
if S:
    for x in S.get("secs", []):
        if x.get("k") == "rev": continue
        for it in x.get("items", []) or []: add(it, x.get("t") or x.get("id") or "?")
    for k, L in (S.get("extra") or {}).items():
        if isinstance(L, list):
            for it in L: add(it, "Endirim" if k == "games" else k)
    for it in S.get("wl", []) or []: add(it, "Gözlənilənlər")
def ok(u):
    if not u: return False
    s = get(u if not u.startswith(PSCDN) else u + "?w=60", head=True)[0]
    if s in (403, 405): s = get(u if not u.startswith(PSCDN) else u + "?w=60")[0]
    return s == 200
def chk(c):
    if ok(c["own"]): return None
    if c["ps"] and ok(c["ps"]): return None
    return c
with cf.ThreadPoolExecutor(16) as ex: res = list(ex.map(chk, cards))
badimg = [{"t": c["t"], "sec": c["sec"], "u": c["own"] or c["ps"]} for c in res if c]
imgs = [(c["t"], c["own"].replace(RAW, "")) for c in cards if c["own"].startswith(RAW)]
bad = [b["t"] for b in badimg]
if bad: P.append(str(len(bad)) + " kartın şəkli açılmır: " + ", ".join(bad[:5]) + (" …" if len(bad) > 5 else ""))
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
out = {"at": int(time.time() * 1000), "ok": not P, "problems": P, "badimg": badimg[:60], "checked": {"images": len(cards), "home_sec": sec}}
old = None
try: old = json.load(open("pub/health.json"))
except Exception: pass
json.dump(out, open("pub/health.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
