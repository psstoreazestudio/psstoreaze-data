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
ALIAS = {"grand theft auto online": "grand-theft-auto-v"}  # GTA Online lives on the GTA V page
def slugs(title):
    t = norm(clean(title)); out = []
    base = re.sub(r"\s+", " ", re.sub(ED, " ", t)).strip(" -&")
    if base in ALIAS: out.append(ALIAS[base])
    cand = [base, t]; w = base.split()
    for k in (1, 2):
        if len(w) - k >= 1: cand.append(" ".join(w[:-k]))
    for c in cand:
        for v in (c, " ".join(ROM.get(x, x) for x in c.split())):
            s = re.sub(r"'", "", v); s = re.sub(r"&", "and", s); s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
            if s and s not in out and (len(s) > 4 or s == base.replace(" ", "-")): out.append(s)
    return out[:8]
def get(url):
    # 404 = no such page; anything else that failed (rate limit, network) is tried again
    for k in range(3):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r: return r.status, r.read().decode("utf-8", "ignore")
        except urllib.error.HTTPError as e:
            if e.code == 404: return 404, ""
        except Exception: pass
        time.sleep(2 + 3 * k)
    return 0, ""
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
    # on the page are used (GTA V and GTA Online on PS5 are one app, PPSA01721_00) — never those of another game.
    # Returns (pid, name, voice, screen) or ("", name, {}, {}) when the game is there but has no languages yet (pre-orders).
    P = objs(html); best = None; named = []
    m = re.search(r"<title[^>]*>([^<|]+)", html); ptitle = (m.group(1).strip() if m else "")
    langful = [(pid, o) for pid, o in P.items() if plat(o, "spoken") or plat(o, "screen")]
    for pid, o in P.items():
        nm = o.get("invariantName") or o.get("name") or ""
        # older pages carry no product names: a page with ONE product with languages is named by its own <title>
        if not nm and len(langful) == 1 and langful[0][0] == pid: nm = ptitle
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
    if named: return ("", named[0][1], {}, {})
    return None
STOP = {"the", "of", "and", "a", "s", "&"}
def toks(t): return {ROM.get(w, w) for w in norm(re.sub(ED, " ", norm(clean(t)))).replace("'", " ").split()} - STOP
def close(name, title):
    # strict: after the edition words are removed, the same words and numbers (Spider-Man 2 is not Spider-Man, FF VII Revelation is not FF VII)
    a, b = toks(name), toks(title)
    return bool(a) and a == b
def lookup(title, cache):
    # each region on its own: TR from tr-tr, UKR from uk-ua; a region whose page lacks the game simply has no entry
    res, src, pend = {}, "", False
    for r, loc in LOC.items():
        for sl in slugs(title):
            key = loc + "|" + sl + "|" + title
            if key not in cache:
                code, html = get("https://www.playstation.com/%s/games/%s/" % (loc, sl)); time.sleep(0.5)
                cache[key] = pick(html, title) if code == 200 and html else None
            p = cache[key]
            if not p: continue
            pid, nm, v, s = p
            if not pid: pend = True; continue
            res[r] = {"v4": v.get("PS4", []), "s4": s.get("PS4", []), "v5": v.get("PS5", []), "s5": s.get("PS5", [])}; src = src or (sl + " · " + pid); break
    return (src, res, pend)
# 10.41.1 PS Store itself (the same data the store app shows) for games without a playstation.com game page:
# its search (getSearchResults) finds the product per region, productRetrieve gives that product's languages.
GQL = "https://web.np.playstation.com/api/graphql/v1/op"
HASH = {"getSearchResults": "4df6284f982e57bec70f23c77e2c219dc792eb19af7fb3d3a81767aa3f1958aa", "metGetProductById": "a128042177bd93dd831164103d53b73ef790d56f51dae647064cb8f9d9fc9d1a"}
SLOC = {"tr": ("TR", "tr", "tr-TR"), "ua": ("UA", "uk", "uk-UA")}
def gql(op, var, loc):
    import urllib.parse
    u = GQL + "?operationName=" + op + "&variables=" + urllib.parse.quote(json.dumps(var, separators=(",", ":"))) + "&extensions=" + urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HASH[op]}}, separators=(",", ":")))
    for k in range(3):
        try:
            req = urllib.request.Request(u, headers={"x-psn-store-locale-override": loc, "content-type": "application/json", "User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read().decode("utf-8", "ignore"))
        except urllib.error.HTTPError as e:
            try: return json.loads(e.read().decode("utf-8", "ignore"))
            except Exception: pass
        except Exception: pass
        time.sleep(2 + 3 * k)
    return {}
def walk(o, out):
    if isinstance(o, dict):
        i = o.get("id")
        if isinstance(i, str) and re.match(r"^[A-Z]{2}\d{4}-[A-Z]{4}\d{5}_\d{2}-", i): out.append(o)
        for v in o.values(): walk(v, out)
    elif isinstance(o, list):
        for v in o: walk(v, out)
    return out
def langs_of(o):
    # productRetrieve: spoken / screen languages by platform (or plain lists when the platform split is missing)
    v, s = plat(o, "spoken"), plat(o, "screen")
    if not (v or s):
        pf = [x for x in (o.get("platforms") or []) if x in ("PS4", "PS5")] or ["PS5"]
        sv, ss = o.get("spokenLanguages") or [], o.get("screenLanguages") or []
        if sv or ss: v = {p: sv for p in pf if sv}; s = {p: ss for p in pf if ss}
    return v, s
def product(pid, loc):
    j = gql("metGetProductById", {"productId": pid}, loc); d = (j.get("data") or {}).get("productRetrieve") if isinstance(j, dict) else None
    return d if isinstance(d, dict) else None
def store_lookup(title):
    res, src, pend = {}, "", False
    term = re.sub(r"\s+", " ", re.sub(ED, " ", norm(clean(title)))).strip() or norm(title)
    trp = None
    for r in ("tr", "ua"):
        C, Lg, loc = SLOC[r]
        # the product found in the TR store is asked for directly in the UA store first (same product, its UA data)
        cands = []
        if r == "ua" and trp: cands.append(trp)
        sj = gql("getSearchResults", {"countryCode": C, "languageCode": Lg, "nextCursor": "", "pageOffset": 0, "pageSize": 24, "searchTerm": term}, loc)
        for o in walk(sj, []):
            nm = o.get("invariantName") or o.get("name") or ""
            if nm and close(nm, title) and o["id"] not in cands: cands.append(o["id"])
        got = None
        for pid in cands[:4]:
            d = product(pid, loc); time.sleep(0.4)
            if not d: continue
            nm = d.get("invariantName") or d.get("name") or ""
            if r == "tr" and nm and not close(nm, title): continue
            v, s = langs_of(d)
            if v or s: got = (pid, v, s); break
            pend = pend or bool(nm)
        if got:
            pid, v, s = got; trp = trp or pid
            res[r] = {"v4": v.get("PS4", []), "s4": s.get("PS4", []), "v5": v.get("PS5", []), "s5": s.get("PS5", [])}; src = src or ("store · " + pid)
    return (src, res, pend and not res)
def main():
    vp, sp = os.path.join(PUB, "vitrin.json"), os.path.join(PUB, "site.json")
    V = json.load(open(vp, encoding="utf-8")); S = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
    items = [("v", g) for g in V.get("games", [])]
    for sec in S.get("secs", []):
        if sec.get("k") in ("pre", "new", "custom", "cat", "ask") and not sec.get("auto"): items += [("s", it) for it in sec.get("items", [])]
    # 10.50.5 his own ready posters in Endirim / PS Plus endirim (site.extra) get the language support too
    for k in ("games", "plussale"):
        items += [("s", it) for it in ((S.get("extra") or {}).get(k) or []) if isinstance(it, dict)]
    cache, n, miss = {}, 0, []
    for kind, it in items:
        t = it.get("t") or ""
        if not t or it.get("lg") or (it.get("lgx", 0) >= 14 and not it.get("lgp")): continue
        src, res, pend = lookup(t, cache)
        if not res:
            s2, r2, p2 = store_lookup(t)
            if r2: src, res, pend = s2, r2, False
            else: pend = pend or p2
        if res: it["lg"] = res; it["lgs"] = src; it.pop("lgx", None); it.pop("lgp", None); n += 1; print("OK ", t, "->", src, json.dumps(res, ensure_ascii=False)[:160])
        elif pend:
            # the game's page is there but its languages are not published yet (usually a pre-order): keep trying, never give up
            if not it.get("lgp"): it["lgp"] = 1; n += 1
            print("WAIT", t)
        else:
            miss.append(t); print("MISS", t, slugs(t)[:3])
            if MISS: it["lgx"] = it.get("lgx", 0) + 1
    print("found", n, "missing", len(miss))
    if not DRY and (n or (miss and MISS)):
        json.dump(V, open(vp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        if S: json.dump(S, open(sp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
main()
