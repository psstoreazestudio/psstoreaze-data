#!/usr/bin/env python3
# 10.38 Dil dəstəyi: per region (TR = tr-tr, UKR = uk-ua) voice and screen languages for each game on the site,
# read from the official playstation.com game page of that country (its server-rendered store data: spokenLanguagesByPlatform /
# screenLanguagesByPlatform of the game's own product). Nothing is guessed: a game whose page is not found keeps no "lg".
# Usage: langs.py <pub dir> [--dry]   (writes pub/vitrin.json and pub/site.json in place unless --dry)
import json, re, sys, time, urllib.request, urllib.error, unicodedata, os
PUB = sys.argv[1]; DRY = "--dry" in sys.argv; MISS = "--miss" in sys.argv  # --miss (scheduled runs only): count a miss, give up after 14
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36"
LOC = {"tr": "tr-tr", "ua": "uk-ua"}
ED = r"\b(standard|standart|deluxe|digital deluxe|digital|ultimate|gold|complete|definitive|premium|special|super deluxe|cross-gen|game of the year|goty|director'?s cut|anniversary|legendary|collector'?s|launch|enhanced|remastered bundle|vault|edition|version|surumu|bundle|ps4|ps5|ps4 & ps5|ps4 and ps5|ps4™ & ps5™|playstation ?5|playstation ?4)\b"
def norm(t):
    t = re.sub(r"[™®©]", "", str(t)).replace("\u2019", "'").replace("\xa0", " ")
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower(); return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9&' ]+", " ", t)).strip()
ROM = {"ii": "2", "iii": "3", "iv": "4", "v": "5", "vi": "6", "vii": "7", "viii": "8", "ix": "9", "x": "10", "xi": "11", "xii": "12", "xiii": "13", "xiv": "14", "xv": "15", "xvi": "16"}
def clean(t): return re.sub(r"\(\s*\d+\s*oyun\s*\)", " ", str(t), flags=re.I)
def slugs(title):
    t = norm(clean(title)); out = []
    base = re.sub(r"\s+", " ", re.sub(ED, " ", t)).strip(" -&")
    dig = " ".join(ROM.get(w, w) for w in base.split())
    for s in [base, t, dig]:
        s = re.sub(r"'", "", s); s = re.sub(r"&", "and", s); s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
        if s and s not in out: out.append(s)
    w = base.split()
    for k in (1, 2):
        if len(w) - k >= 2:
            s = re.sub(r"[^a-z0-9]+", "-", " ".join(w[:-k]).replace("'", "")).strip("-")
            if s not in out: out.append(s)
    return out
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: return r.status, r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e: return e.code, ""
    except Exception: return 0, ""
def objs(html):
    # every apollo "Product:<id>": {...} object on the page, merged per id (the page keeps several caches)
    P = {}
    for m in re.finditer(r'"Product:([A-Z0-9_\-]+)":\{', html):
        i = m.end() - 1; d = 0; q = False; e = False
        for j in range(i, min(len(html), i + 400000)):
            c = html[j]
            if q:
                if e: e = False
                elif c == "\\": e = True
                elif c == '"': q = False
            elif c == '"': q = True
            elif c == "{": d += 1
            elif c == "}":
                d -= 1
                if d == 0:
                    try: P.setdefault(m.group(1), {}).update(json.loads(html[i:j + 1]))
                    except Exception: pass
                    break
    return P
def plat(o, kind):
    r = {}
    for el in o.get(kind + "LanguagesByPlatform") or []:
        if el.get("platform") in ("PS4", "PS5") and el.get(kind + "Languages"): r[el["platform"]] = el[kind + "Languages"]
    return r
def tid(pid):
    # the application inside a product id: EP1004-PPSA01721_00-GTAVCROSSGENBUND -> PPSA01721_00 (same app = same languages)
    m = re.match(r"^[A-Z]{2}\d{4}-([A-Z]{4}\d{5}_\d{2})-", pid); return m.group(1) if m else ""
def pick(html, title):
    # the product whose English (invariant) name is the same game as the title, with languages on it; when that product
    # carries no languages itself (e.g. GTA V's PS4 & PS5 bundle), the languages of another product of the SAME application
    # on the page are used (GTA V and GTA Online on PS5 are one app, PPSA01721_00) — never those of another game
    P = objs(html); best = None; named = []
    for pid, o in P.items():
        nm = o.get("invariantName") or ""
        if not nm or not close(nm, title): continue
        named.append((pid, nm)); v, s = plat(o, "spoken"), plat(o, "screen")
        if v or s:
            best = (pid, nm, v, s)
            if not re.search(r"(bundle|upgrade|demo|trial)", nm, re.I): break
    if best: return best
    for pid, nm in named:
        t = tid(pid)
        if not t: continue
        for qid, o in P.items():
            if qid != pid and tid(qid) == t:
                v, s = plat(o, "spoken"), plat(o, "screen")
                if v or s: return (pid + " (" + qid + ")", nm, v, s)
    return None
STOP = {"the", "of", "and", "a", "s", "&"}
def toks(t): return {ROM.get(w, w) for w in norm(re.sub(ED, " ", norm(clean(t)))).replace("'", " ").split()} - STOP
def close(name, title):
    # strict: after the edition words are removed, the same words and numbers (Spider-Man 2 is not Spider-Man, FF VII Revelation is not FF VII)
    a, b = toks(name), toks(title)
    return bool(a) and a == b
def lookup(title, cache):
    for sl in slugs(title):
        key = sl + "|" + title
        if key in cache: return cache[key]
        res = {}; src = ""
        for r, loc in LOC.items():
            code, html = get("https://www.playstation.com/%s/games/%s/" % (loc, sl)); time.sleep(0.6)
            if code != 200 or "LanguagesByPlatform" not in html: res = None; break
            p = pick(html, title)
            if not p: res = None; break
            pid, nm, v, s = p; src = src or (sl + " · " + pid)
            res[r] = {"v4": v.get("PS4", []), "s4": s.get("PS4", []), "v5": v.get("PS5", []), "s5": s.get("PS5", [])}
        cache[key] = (src, res) if res else None
        if res: return cache[key]
    return None
def main():
    vp, sp = os.path.join(PUB, "vitrin.json"), os.path.join(PUB, "site.json")
    V = json.load(open(vp, encoding="utf-8")); S = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
    items = [("v", g) for g in V.get("games", [])]
    for sec in S.get("secs", []):
        if sec.get("k") in ("pre", "new", "custom", "cat", "ask") and not sec.get("auto"): items += [("s", it) for it in sec.get("items", [])]
    cache, n, miss = {}, 0, []
    for kind, it in items:
        t = it.get("t") or ""
        if not t or it.get("lg") or (it.get("lgx", 0) >= 14): continue
        r = lookup(t, cache)
        if r: it["lg"] = r[1]; it["lgs"] = r[0]; it.pop("lgx", None); n += 1; print("OK ", t, "->", r[0], json.dumps(r[1], ensure_ascii=False))
        else:
            miss.append(t); print("MISS", t, slugs(t)[:3])
            if MISS: it["lgx"] = it.get("lgx", 0) + 1
    print("found", n, "missing", len(miss))
    if not DRY and (n or (miss and MISS)):
        json.dump(V, open(vp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        if S: json.dump(S, open(sp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
main()
