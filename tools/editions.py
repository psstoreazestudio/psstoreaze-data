# 11.84 (his ask 11.12: "Standard, Deluxe, Ultimate, Premium versiyalarına nələr daxildir — oyunun səhifəsində aşağıda; TR
# səhifəsindən çəksin, UKR-da da eynidir"): for every game on the site the PS Store TR page is read; it lists each edition of the
# game with what it contains ("edition": {name, features[], type}). → pub/editions.json {slug: {e: this post's edition, f: its
# contents, all: [[name, type, [contents]], …], at}}. The post's edition is found by its product (today's sale list) or by the
# edition's name in the post's title, else the standard one. Read again after 7 days; 8 pages at a time.
import json, re, time, os, urllib.request, concurrent.futures as CF
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36", "Accept-Language": "en"}   # TR store in English (Turkish names and contents are not for his site)
def slugN(n):
    import unicodedata
    n = unicodedata.normalize("NFD", str(n or "")); n = "".join(c for c in n if unicodedata.category(c) != "Mn").lower()
    n = re.sub(r"[™®©]", "", n); return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", n))[:50] or "oyun"
def load(p, d):
    try: return json.load(open(p))
    except Exception: return d
v, s, deals = load("pub/vitrin.json", {}), load("pub/site.json", {}), load("pub/deals.json", {})
OUT = load("pub/editions.json", {}); now = int(time.time() * 1000)
D = {slugN(x.get("n")): x.get("id") for x in deals.get("items", [])}
games = list(v.get("games", []))
for x in s.get("secs", []):
    if x.get("k") not in ("rev",): games += x.get("items", [])
for k, L in (s.get("extra") or {}).items():
    if isinstance(L, list): games += [i for i in L if isinstance(i, dict)]
todo, seen = [], set()
for g in games:
    t = g.get("t"); sl = slugN(t)
    if not t or sl in seen: continue
    seen.add(sl)
    o = OUT.get(sl)
    if o and o.get("v") == 2 and now - o.get("at", 0) < 7 * 864e5: continue
    m = re.search(r"[A-Z]{2}\d{4}-[A-Z]{4}\d{5}_\d\d-[A-Z0-9]{16}", str(g.get("lgs") or ""))
    pid = D.get(sl) or (m.group(0) if m else "")
    if pid: todo.append((sl, t, pid, bool(D.get(sl))))
ED = re.compile(r'"name":"((?:[^"\\]|\\.)*)","edition":\{"__typename":"ProductEdition","name":"((?:[^"\\]|\\.)*)"(?:,"features":\[((?:[^\]\\]|\\.)*)\],"ordering":(?:\d+|null),"type":"([A-Z_]+)")?\}|"edition":\{"__typename":"ProductEdition","name":"((?:[^"\\]|\\.)*)","features":\[((?:[^\]\\]|\\.)*)\],"ordering":(?:\d+|null),"type":"([A-Z_]+)"\}')
def jstr(x):
    try: return json.loads('"' + x + '"')
    except Exception: return x
def read(item):
    sl, title, pid, exact = item
    try: h = urllib.request.urlopen(urllib.request.Request("https://store.playstation.com/en-tr/product/" + pid, headers=UA), timeout=30).read().decode("utf-8", "ignore")
    except Exception as e: return sl, None
    eds, own = {}, ""
    for m in ED.finditer(h):
        if m.group(2) is not None and m.group(3) is None: own = own or jstr(m.group(2)); continue   # this product's own edition (no list)
        nm = jstr(m.group(2) if m.group(2) is not None else m.group(5)); fl = m.group(3) if m.group(2) is not None else m.group(6); ty = m.group(4) or m.group(7)
        f = [jstr(x) for x in re.findall(r'"((?:[^"\\]|\\.)*)"', fl or "")]
        if nm and nm not in eds and not re.search(r"(?i)\b(trial|deneme|demo)\b", nm): eds[nm] = [nm, ty, f]   # a free trial is not an edition
    m0 = re.search(r'"Product:' + re.escape(pid) + r'[^"]*":\{[^{}]*?"edition":\{"__typename":"ProductEdition","name":"((?:[^"\\]|\\.)*)"', h)
    if exact and m0: own = jstr(m0.group(1))
    return sl, (title, own if exact else "", list(eds.values()))
def pick(title, own, all_):
    if own and any(e[0] == own for e in all_): return own
    T = slugN(title).replace("-", " ")
    best, bs = "", 0
    for nm, ty, f in all_:
        w = [x for x in slugN(nm).replace("-", " ").split() if x not in ("edition", "surum", "surumu", "paket", "the")]
        if w and all((" " + x + " ") in (" " + T + " ") for x in w) and len(w) > bs: best, bs = nm, len(w)
    if best: return best
    st = next((e[0] for e in all_ if e[1] == "STANDARD"), "")
    return st
got = 0
with CF.ThreadPoolExecutor(8) as ex:
    for sl, r in ex.map(read, todo[:400]):
        if not r: continue
        title, own, all_ = r
        if not all_: OUT[sl] = {"e": "", "f": [], "all": [], "at": now, "v": 2}; continue
        e = pick(title, own, all_); f = next((x[2] for x in all_ if x[0] == e), [])
        OUT[sl] = {"e": e, "f": f, "all": sorted(all_, key=lambda x: {"STANDARD": 0, "PREMIUM": 2}.get(x[1], 1)), "at": now, "v": 2}; got += 1
json.dump(OUT, open("pub/editions.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("editions:", len(todo), "to read,", got, "with editions;", sum(1 for x in OUT.values() if x.get("all")), "games in the file")
