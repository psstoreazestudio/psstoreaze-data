# 11.41 (his pick 93): every morning the site is checked like a customer would see it; the result goes to pub/health.json,
# which the Pro app reads (notification + Sayt paneli → Problemlər). Nothing on the site is changed here.
import json, time, random, urllib.request, concurrent.futures as cf
SITE = "https://psstoreaze.com"; RAW = "https://raw.githubusercontent.com/psstoreazestudio/psstoreaze-data/main/"
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36 PsStoreAzeHealth"
# 26.12.2026 (his 10:22: «site.json oxunmur», 3 pictures, all of them fine a minute later): one missed answer of GitHub is no problem of the site.
# No answer, "too many" or a server's own error is asked again, up to four times, with a pause
def get(u, head=False, ua=UA, timeout=25):
    for k in range(4):
        r = get1(u, head, ua, timeout)
        if r[0] not in (0, 408, 429) and r[0] < 500: return r
        if k < 3: time.sleep((2, 6, 15)[k])
    return r
def get1(u, head=False, ua=UA, timeout=25):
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
for _k in range(3):
    try: S = json.loads(get(RAW + "pub/site.json?t=" + str(int(time.time())))[1]); break
    except Exception: time.sleep(8)
if S is None: P.append("Sayt bölmələri (site.json) oxunmur")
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
again = [c for c in res if c]
if again: time.sleep(20); res = [chk(c) for c in again[:80]] + again[80:]   # looked at once more, one by one
badimg = [{"t": c["t"], "sec": c["sec"], "u": c["own"] or c["ps"]} for c in res if c]
imgs = [(c["t"], c["own"].replace(RAW, "")) for c in cards if c["own"].startswith(RAW)]
bad = [b["t"] for b in badimg]
if bad: P.append(str(len(bad)) + " kartın şəkli açılmır: " + ", ".join(bad[:5]) + (" …" if len(bad) > 5 else ""))
# 11.86.11 (his 10:44 screenshot: NHL 27 Deluxe twice in Endirim with 2 different end dates): the same game posted twice in one part of
# the site — Endirim = the store sale list + his own ready posters together, as the site shows them
import unicodedata as _u, re as _re
import os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import rule as _rl
def _nk(t): t = _u.normalize("NFD", str(t or "")); t = "".join(c for c in t if _u.category(c) != "Mn").lower(); t = _re.sub(r"[™®©]", "", t); return _re.sub(r"[^a-z0-9]+", " ", t).strip()
groups = []
if V or S:
    groups.append(("Endirim", list((V or {}).get("games", []) or []) + [x for x in ((S or {}).get("extra") or {}).get("games", []) or [] if isinstance(x, dict)]))
    for x in (S or {}).get("secs", []):
        if x.get("k") != "rev": groups.append((x.get("t") or x.get("id") or "?", [i for i in x.get("items", []) or [] if isinstance(i, dict)]))
_ED = _re.compile(r"\b(standard|deluxe|ultimate|premium|gold|complete|definitive|legendary|digital deluxe|year one|year 1|palace|anniversary|goty|game of the year|director s cut|remake|remastered|collection|trilogy)\b")
def _ed(t): return tuple(sorted(set(_ED.findall(_nk(t)))))
# 17.12.2026 (his screenshot: Minecraft Tokens, CoD Points, PUBG… called "twice on the site" after every update, the app says all is fine):
# as the app's psSameGame — a TR post and a UKR post are never one post (region from r / reg, the key's :tr / :ua, or TR / UKR in the name)
def _rg(x):
    r = str(x.get("r") or x.get("reg") or "").lower()
    if r in ("tr", "ua", "ukr"): return "tr" if r == "tr" else "ua"
    k = _re.search(r":(tr|ua)$", str(x.get("k") or ""), _re.I)
    if k: return k.group(1).lower()
    m = _re.search(r" (tr|ukr|ua|turkiye|ukrayna) ", " " + _re.sub(r"[^a-z0-9]+", " ", str(x.get("t") or "").lower()) + " ")
    return ("tr" if m.group(1) in ("tr", "turkiye") else "ua") if m else ""
# 22.12.2026 (his 11:05: «God of War'ın PS4 versiya ayrı, PS5 versiya ayrı — bildirişdə niyə gəlir?»): the app's 12.36.2 rule was missing here — a post whose
# name ends with PS4 is the PS4-only product, never a double of the plain one; an in-game currency post is never the game itself (12.35.3)
def _p4(x): return bool(_re.search(r"\sPS4\s*$", str(x.get("t") or "").strip(), _re.I))
def _cur(x): return str(x.get("k") or "").startswith("cur:")
def _diffreg(a, b): ra, rb = _rg(a), _rg(b); return bool(ra and rb and ra != rb)
dups = []
for name, L in groups:
    P2 = list(range(len(L)))
    def _f(i):
        while P2[i] != i: P2[i] = P2[P2[i]]; i = P2[i]
        return i
    for i in range(len(L)):
        for j in range(i + 1, len(L)):
            a, b = L[i], L[j]
            if _diffreg(a, b): continue
            if _p4(a) != _p4(b) or _cur(a) != _cur(b) or {_rl.plat(a.get("pf"), a.get("t")), _rl.plat(b.get("pf"), b.get("t"))} == {"4", "5"}: continue
            ta, tb = _nk(a.get("t")), _nk(b.get("t")); na, nb = _nk(a.get("n")), _nk(b.get("n"))
            if (ta and ta == tb) or (_rl.name(a.get("t")) and _rl.name(a.get("t")) == _rl.name(b.get("t")) and not _cur(a)) or (na and na == nb and _ed(a.get("t")) == _ed(b.get("t"))): P2[_f(j)] = _f(i)
    m = {}
    for i, it in enumerate(L): m.setdefault(_f(i), []).append(it)
    for a in m.values():
        if len(a) > 1: dups.append((name, a))
if dups: P.append(str(len(dups)) + " oyun saytda iki dəfə var: " + ", ".join((a[0].get("n") or a[0].get("t") or "?") for _, a in dups[:4]) + (" …" if len(dups) > 4 else "") + " — Sayt → Hər şey qaydasındadır? → Saytda təkrar posterlər")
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
# his pick 70 «Səhvdir» (22.12.2026): a case he called wrong is left out. The doubles line is judged game by game («dup:<name>»)
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import alerts
SK = alerts.skips(); dn = lambda a: "dup:" + _nk(a[0].get("n") or a[0].get("t"))
if dups and any(dn(a) in SK for _, a in dups):
    dups = [x for x in dups if dn(x[1]) not in SK]; i = next((k for k, x in enumerate(P) if "iki dəfə var" in x), None)
    if i is not None:
        if dups: P[i] = str(len(dups)) + " oyun saytda iki dəfə var: " + ", ".join((a[0].get("n") or a[0].get("t") or "?") for _, a in dups[:4]) + (" …" if len(dups) > 4 else "") + " — Sayt → Hər şey qaydasındadır? → Saytda təkrar posterlər"
        else: P.pop(i)
P = [x for x in P if alerts.nkey(x) not in SK]
out = {"at": int(time.time() * 1000), "ok": not P, "problems": P, "badimg": badimg[:60], "dups": [[n, [i.get("t") for i in a], dn(a)] for n, a in dups][:60], "checked": {"images": len(cards), "home_sec": sec}}
old = None
try: old = json.load(open("pub/health.json"))
except Exception: pass
json.dump(out, open("pub/health.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
