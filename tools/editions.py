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
# 11.84.1 (his 11:51: "bütün oyunlara — endirimdə, endirimsiz, ön sifariş, GTA"): every game the site can open. The product id comes from
# the item itself (lgs / id), today's sale list, the pre-order list, the full PS Store catalog by name, or the wishlist (concept page)
C = {}
for it in load("pub/catalog.json", {}).get("items", []):
    if isinstance(it, list) and len(it) > 3 and it[0] and it[3]: C.setdefault(slugN(it[0]), it[3])
W = load("pub/wishlist.json", {})
CON = {}
for it in W.get("items", []):
    if isinstance(it, list) and len(it) > 1: CON.setdefault(slugN(it[1]), it[0])
for x in W.get("pre", []) or []:
    for e in x.get("ed") or []:
        if isinstance(e, list) and len(e) > 1: D.setdefault(slugN(e[1]), e[0])
    if x.get("pid"): D.setdefault(slugN(x.get("pn") or x.get("n")), x["pid"])
EW = r"(standard|deluxe|ultimate|premium|gold|complete|definitive|digital|cross gen|cross-gen|edition|bundle|plus|collector'?s?|launch|vault|ps4|ps5|ps4 & ps5|ps4 and ps5|version)"
def base(sl): return re.sub(r"(-(" + EW.strip("()").replace(" ", "-").replace("'?s?", "s?").replace("&", "") + "))+$", "", sl) or sl
for g in load("pub/newgames.json", {}).get("items", []): games.append({"t": g.get("n"), "lgs": g.get("id")})
for x in W.get("pre", []) or []: games.append({"t": x.get("n"), "lgs": x.get("pid") or ""})
for x in deals.get("items", []): games.append({"t": x.get("n"), "lgs": x.get("id")})
for x in W.get("items", []): 
    if isinstance(x, list) and len(x) > 1: games.append({"t": x[1], "con": x[0]})
for it in load("pub/catalog.json", {}).get("items", []):   # the rest of the PS Store catalog last (the site's search opens them too)
    if isinstance(it, list) and len(it) > 3: games.append({"t": it[0], "lgs": it[3]})
LIMIT = int(os.environ.get("ED_LIMIT", "4000"))
todo, seen = [], set()
for g in games:
    t = g.get("t"); sl = slugN(t)
    if not t or sl in seen: continue
    seen.add(sl)
    o = OUT.get(sl)
    if o and o.get("v") == 2 and now - o.get("at", 0) < (14 if o.get("all") else 5) * 864e5: continue
    m = re.search(r"[A-Z]{2}\d{4}-[A-Z]{4}\d{5}_\d\d-[A-Z0-9]{16}", str(g.get("lgs") or ""))
    pid = (m.group(0) if m else "") or D.get(sl) or C.get(sl) or D.get(base(sl)) or C.get(base(sl))
    if pid: todo.append((sl, t, pid, bool(D.get(sl)) or bool(m), "product"))
    elif g.get("con") or CON.get(sl) or CON.get(base(sl)): todo.append((sl, t, g.get("con") or CON.get(sl) or CON.get(base(sl)), False, "concept"))
print("to read:", len(todo), "| catalog names", len(C))
ED = re.compile(r'"name":"((?:[^"\\]|\\.)*)","edition":\{"__typename":"ProductEdition","name":"((?:[^"\\]|\\.)*)"(?:,"features":\[((?:[^\]\\]|\\.)*)\],"ordering":(?:\d+|null),"type":"([A-Z_]+)")?\}|"edition":\{"__typename":"ProductEdition","name":"((?:[^"\\]|\\.)*)","features":\[((?:[^\]\\]|\\.)*)\],"ordering":(?:\d+|null),"type":"([A-Z_]+)"\}')
def jstr(x):
    try: return json.loads('"' + x + '"')
    except Exception: return x
def read(item):
    sl, title, pid, exact, kind = item
    h = None
    for k in range(3):   # the store slows a fast reader down: wait and try again
        try: h = urllib.request.urlopen(urllib.request.Request("https://store.playstation.com/en-tr/" + kind + "/" + pid, headers=UA), timeout=30).read().decode("utf-8", "ignore"); break
        except Exception as e:
            if k == 2: print("skip", kind, pid, str(e)[:60]); return sl, None
            time.sleep(4 * (k + 1))
    eds, own = {}, ""
    for m in ED.finditer(h):
        if m.group(2) is not None and m.group(3) is None: own = own or jstr(m.group(2)); continue   # this product's own edition (no list)
        nm = jstr(m.group(2) if m.group(2) is not None else m.group(5)); fl = m.group(3) if m.group(2) is not None else m.group(6); ty = m.group(4) or m.group(7)
        f = [jstr(x) for x in re.findall(r'"((?:[^"\\]|\\.)*)"', fl or "")]
        if not nm and len(f) > 1 and "" not in eds: eds[""] = f; continue   # 14.4: a product with contents and no edition name: its own list
        if nm and nm not in eds and not re.search(r"(?i)\b(trial|deneme|demo|beta|playtest)\b", nm): eds[nm] = [nm, ty, f]   # a free trial is not an edition
    m0 = re.search(r'"Product:' + re.escape(pid) + r'[^"]*":\{[^{}]*?"edition":\{"__typename":"ProductEdition","name":"((?:[^"\\]|\\.)*)"', h)
    if exact and m0: own = jstr(m0.group(1))
    o = eds.pop("", None)
    return sl, (title, own if exact else "", list(eds.values()), o if exact else None)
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
with CF.ThreadPoolExecutor(6) as ex:
    for sl, r in ex.map(read, todo[:LIMIT]):
        if not r: continue
        title, own, all_, o = r; ox = {"o": o} if o else {}   # o = the contents of this very product
        if not all_: OUT[sl] = {"e": "", "f": [], "all": [], "at": now, "v": 2, **ox}; continue
        e = pick(title, own, all_); f = next((x[2] for x in all_ if x[0] == e), [])
        OUT[sl] = {"e": e, "f": f, "all": sorted(all_, key=lambda x: {"STANDARD": 0, "PREMIUM": 2}.get(x[1], 1)), "at": now, "v": 2, **ox}; got += 1
        b = base(sl)   # the same editions for the game's base name, so every edition of it on the site finds them
        if b != sl and not (OUT.get(b) or {}).get("all"): OUT[b] = {k: v for k, v in dict(OUT[sl], e="").items() if k != "o"}
json.dump(OUT, open("pub/editions.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("editions:", len(todo), "to read,", got, "with editions;", sum(1 for x in OUT.values() if x.get("all")), "games in the file")
