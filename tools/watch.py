# 11.85 (his picks 5, 9, 10, 25, 26): PS Store events for the app's «📰 Xəbərlər» and one Pro notification → pub/watch.json
#  5  preprice — a site pre-order's TR / UKR store price changed (store search by name, matched by its product id)
#  9  dlc      — a new add-on (DLC, season pass, pack…) of a game on the site shows up in the store search
# 10  cur      — a new in-game currency pack (FC Points, V-Bucks, GTA cards, Valorant, CoD, Apex…) or its store price changed
# 25  ea+/ea-  — a game came to / left EA Play (pub/eaplay2.json)
# 26  ps-      — a game left PS Plus Extra / Deluxe (pub/pscat.json)
# The first run only takes a snapshot (no events). Events are kept 45 days (at most 300).
import json, re, time, os, urllib.request, urllib.parse, unicodedata
SH = "4df6284f982e57bec70f23c77e2c219dc792eb19af7fb3d3a81767aa3f1958aa"; IMG = "https://image.api.playstation.com/"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36", "content-type": "application/json"}
GAME = ("FULL_GAME", "GAME_BUNDLE", "PREMIUM_EDITION")
def load(p, d):
    try: return json.load(open(p))
    except Exception: return d
def gql(var, loc):
    u = "https://web.np.playstation.com/api/graphql/v1/op?operationName=getSearchResults&variables=%s&extensions=%s" % (urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": SH}})))
    for k in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"x-psn-store-locale-override": loc})), timeout=30).read())["data"]
        except Exception: time.sleep(2 + k * 2)
    return None
def num(t):
    t = re.sub(r"[^\d,.]", "", str(t or ""))
    if not t: return 0
    t = t.replace(".", "").replace(",", ".") if "," in t else t.replace(".", "") if re.search(r"\.\d{3}$", t) else t
    try: return round(float(t), 2)
    except Exception: return 0
def clean(n): return re.sub(r"\s+", " ", re.sub(r"[™®©]", "", str(n or "").replace("\xa0", " "))).strip()
def key(n): return re.sub(r"\s+", " ", re.sub(r"[^0-9a-zа-яёіїєґ]+", " ", clean(n).lower())).strip()
def slugN(n):
    n = unicodedata.normalize("NFD", str(n or "")); n = "".join(c for c in n if unicodedata.category(c) != "Mn").lower()
    n = re.sub(r"[™®©]", "", n); return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", n))[:50] or "oyun"
def cover(M):
    for r in ("MASTER", "GAMEHUB_COVER_ART", "PORTRAIT_BANNER", "FOUR_BY_THREE_BANNER", "SCREENSHOT"):
        for m in M or []:
            if m.get("role") == r and m.get("type") == "IMAGE" and m.get("url"): u = m["url"]; return u[len(IMG):] if u.startswith(IMG) else u
    return ""
def search(term):
    """TR and UKR store search: {id: {id, n, c, pf, img, tr: [base, price], ua: [base, price]}}"""
    R = {}
    for cc, lg, loc, rk in (("TR", "en", "en-TR", "tr"), ("UA", "uk", "uk-UA", "ua")):
        d = gql({"countryCode": cc, "languageCode": lg, "nextCursor": "", "pageOffset": 0, "pageSize": 24, "searchTerm": term}, loc)
        for p in ((d or {}).get("universalSearch") or {}).get("results") or []:
            if not p or p.get("__typename") != "Product": continue
            pr = p.get("price") or {}; b = num(pr.get("basePrice")); v = num(pr.get("discountedPrice") or pr.get("basePrice"))
            a = R.setdefault(p["id"], {"id": p["id"], "n": clean(p.get("name")), "c": p.get("storeDisplayClassification") or "", "pf": [x for x in (p.get("platforms") or []) if x in ("PS4", "PS5")], "img": cover(p.get("media")), "tr": 0, "ua": 0})
            if rk == "tr": a["n"] = clean(p.get("name"))
            if v: a[rk] = [b or v, v]
        time.sleep(0.35)
    return R
def row(x):
    """the same row the app's store lists use, so «🖼 Poster» works from an event: [id, name, pf, img, cls, tr, ua]"""
    pf = (1 if "PS4" in x["pf"] else 0) | (2 if "PS5" in x["pf"] else 0)
    pr = lambda q: [q[0], q[1], round((1 - q[1] / q[0]) * 100) if q and q[0] > q[1] else 0, 0] if q else 0
    return [x["id"], x["n"], pf or 2, x["img"], x["c"], pr(x["tr"]), pr(x["ua"])]
W = load("pub/watch.json", {}); SN = W.get("snap") or {}; first = not SN; RUNS = int(SN.get("runs") or 0) + 1
# the store search gives a different slice of add-ons each time: the first 4 runs only learn (no DLC / currency "new" events)
warm = RUNS <= 4; EV = W.get("ev") or []; now = int(time.time() * 1000); new = []
s, v = load("pub/site.json", {}), load("pub/vitrin.json", {})
def ev(k, **o): o.update({"k": k, "at": now}); new.append(o)
# 5 — site pre-orders
pre = [dict(it, pid=it.get("pid") or "") for sc in s.get("secs", []) if sc.get("k") == "pre" for it in sc.get("items", [])]
P0 = SN.get("pre") or {}; P1 = {}
for it in pre:
    name = re.sub(r"(?i)\s*(standard|deluxe|ultimate|premium|gold|digital|cross-gen|complete)?\s*(edition|bundle)\s*$", "", clean(it.get("n") or it.get("t")))
    R = search(name); x = (R.get(it["pid"]) if it["pid"] else None) or next((y for y in R.values() if y["c"] in GAME and key(y["n"]) == key(it.get("n") or it.get("t"))), None) or next((y for y in R.values() if y["c"] in GAME and key(y["n"]) == key(name)), None)
    if not x and not it["pid"]: continue
    it["pid"] = it["pid"] or x["id"]   # a post without a product id: the store search's match by name
    if not x:   # not in the search: its own store page (TR and UKR) by product id
        x = {"id": it["pid"], "n": clean(it.get("n") or it.get("t")), "c": "FULL_GAME", "pf": [q.upper() for q in (it.get("pf") or ["ps5"])], "img": "", "tr": 0, "ua": 0}
        for loc, rk in (("en-tr", "tr"), ("uk-ua", "ua")):
            try:
                h = urllib.request.urlopen(urllib.request.Request("https://store.playstation.com/" + loc + "/product/" + it["pid"], headers={"User-Agent": UA["User-Agent"]}), timeout=25).read().decode("utf-8", "ignore")
                i0 = h.find('"Product:' + it["pid"]); m = re.search(r'"basePrice":"([^"]+)","discountedPrice":"([^"]+)"', h[i0 if i0 >= 0 else 0:])
                if m and num(m.group(2)): x[rk] = [num(m.group(1)) or num(m.group(2)), num(m.group(2))]
            except Exception: pass
            time.sleep(0.3)
        if not (x["tr"] or x["ua"]): continue
    cur = [x["tr"][1] if x["tr"] else 0, x["ua"][1] if x["ua"] else 0]; old = P0.get(it["pid"])
    if old: cur = [cur[0] or old[0], cur[1] or old[1]]
    P1[it["pid"]] = cur
    if old and ((old[0] and cur[0] and abs(old[0] - cur[0]) > 0.009) or (old[1] and cur[1] and abs(old[1] - cur[1]) > 0.009)):
        ev("preprice", id=it["pid"], sid=it.get("id"), n=clean(it.get("n") or it.get("t")), t=it.get("t"), was=old, now=cur, his=[it.get("tr") or "", it.get("ua") or ""], img=x["img"], r=row(x))
# 9 — add-ons of the site's most popular games
games = sorted([g for g in v.get("games", [])] + [it for sc in s.get("secs", []) if sc.get("k") in ("cat", "custom", "pre", "new") for it in sc.get("items", [])], key=lambda g: -(g.get("pop") or 0))
base = []
for g in games:
    b = re.sub(r"(?i)\s*[-:–]?\s*(standard|deluxe|ultimate|premium|gold|digital|cross-gen|complete|definitive|game of the year|goty|legacy|remastered|enhanced)?\s*(edition|bundle|version)?\s*(ps4|ps5|ps4 & ps5)?\s*$", "", clean(g.get("n") or g.get("t")))
    b = re.split(r"\s*[:–-]\s+", b)[0] if len(b) > 28 else b
    if len(b) >= 3 and key(b) not in [key(q) for q in base]: base.append(b)
    if len(base) >= 30: break
D0 = set(SN.get("dlc") or []); D1 = set(D0); C0 = SN.get("cur") or {}; C1 = dict(C0); CS0 = set(SN.get("cursale") or []); CS1 = set()
for b in base:
    R = search(b)
    for x in R.values():
        if x["c"] in GAME or x["c"] == "VIRTUAL_CURRENCY" or not x["tr"] or re.search(r"[А-Яа-яЁёІіЇїЄєҐґ]", x["n"]): continue
        if not key(x["n"]).startswith(key(b).split(" ")[0]): continue
        if x["id"] not in D1:
            D1.add(x["id"])
            if not first and not warm and x["id"] not in D0: ev("dlc", id=x["id"], n=x["n"], game=b, img=x["img"], tr=x["tr"], ua=x["ua"], r=row(x))
# 10 — in-game currency
for term in ("FC Points", "V-Bucks", "Grand Theft Auto Online Cash Card", "Valorant Points", "Call of Duty Points", "Apex Coins", "Rainbow Six Siege Credits", "Overwatch Coins", "Robux", "Minecraft Minecoins", "eFootball Coins", "NBA 2K VC"):
    R = search(term)
    for x in R.values():
        if x["c"] != "VIRTUAL_CURRENCY" or not x["tr"] or re.search(r"[А-Яа-яЁёІіЇїЄєҐґ]", x["n"]): continue
        # 82 (his pick): a currency pack on sale (its price under its base price) — once per sale
        on = (x["tr"] and x["tr"][1] < x["tr"][0] - 0.009) or (x["ua"] and x["ua"][1] < x["ua"][0] - 0.009)
        if on: CS1.add(x["id"])
        cur = [x["tr"][0] if x["tr"] else 0, x["ua"][0] if x["ua"] else 0]; old = C0.get(x["id"])
        # a region the search did not return this time keeps its old price (no false change)
        if old: cur = [cur[0] or old[0], cur[1] or old[1]]
        C1[x["id"]] = cur
        if first: continue
        if old is None:
            if not warm: ev("cur", id=x["id"], n=x["n"], img=x["img"], tr=x["tr"], ua=x["ua"], r=row(x), new=1)
        elif (old[0] and cur[0] and abs(old[0] - cur[0]) > 0.009) or (old[1] and cur[1] and abs(old[1] - cur[1]) > 0.009): ev("cur", id=x["id"], n=x["n"], img=x["img"], tr=x["tr"], ua=x["ua"], was=old, r=row(x))
# 12.64 (his 23.12 pick 1): the currency he sells, read on each game's own page → pub/curwatch.json; a sale begins / ends → one event for each game
CW = SN.get("cw") or {}; CW1 = {}
try:
    import sys; sys.path.insert(0, "tools"); import curwatch
    J = curwatch.scan(s, load("pub/catalog.json", {}).get("items") or [])
    if J: json.dump({"at": now, "L": J}, open("pub/curwatch.json", "w"), ensure_ascii=False, separators=(",", ":"))
    beg, end = {}, {}; ended = lambda q: q.get("endAt") and q["endAt"] < now
    for x in J:
        k = x["t"]; old = CW.get(k) or {}
        if not x["ok"]: CW1[k] = old; continue   # the store did not answer: nothing is said
        CW1[k] = {str(q["a"]): q["p"] for q in x["sale"]}
        name = re.sub(r"\s+(TR|UKR)$", "", x["n"], flags=re.I)
        for q in x["sale"]:
            if str(q["a"]) not in old: beg.setdefault(name, []).append((x["reg"], q))
        for a in old:
            if a not in CW1[k]: end.setdefault(name, []).append(x["reg"])
    for n, L in beg.items():
        q = L[0][1]; c = len({x[1]["a"] for x in L}); d = round((1 - q["p"] / q["b"]) * 100); reg = "/".join(z for r, z in (("tr", "TR"), ("ua", "UKR")) if any(x[0] == r for x in L))
        ev("cursale", id=q["id"], n="%s: %d paket −%d%%, %s%s" % (n, c, d, reg, ", %s-dək" % q["end"][:5] if q["end"] else ""), g=1)
    for n, L in end.items(): ev("curend", id="", n=n + ": endirim bitdi", g=1)
except Exception as e: print("curwatch:", e); CW1 = CW
# 25 — EA Play;  26 — PS Plus Extra / Deluxe
ea = {x[0]: x for x in load("pub/eaplay2.json", {}).get("items", []) if isinstance(x, list) and x}
pc = load("pub/pscat.json", {}); ps = {x[0]: (x, t) for t in ("extra", "deluxe") for x in (pc.get(t) or []) if isinstance(x, list) and x}
E0, S0 = set(SN.get("ea") or []), set(SN.get("ps") or [])
if not first and ea and E0:
    for i in set(ea) - E0: ev("ea+", id=i, n=ea[i][1], img=ea[i][2])
    for i in E0 - set(ea): ev("ea-", id=i, n=(SN.get("ean") or {}).get(i, i))
if not first and ps and S0 and len(ps) > len(S0) * 0.7:
    for i in S0 - set(ps): ev("ps-", id=i, n=(SN.get("psn") or {}).get(i, i))
SN = {"cursale": sorted(CS1), "cw": CW1, "runs": RUNS, "pre": dict(P0, **P1), "dlc": sorted(D1)[-3000:], "cur": C1, "ea": sorted(ea) or sorted(E0), "ean": {i: x[1] for i, x in ea.items()} or SN.get("ean", {}), "ps": sorted(ps) or sorted(S0), "psn": {i: x[0][1] for i, x in ps.items()} or SN.get("psn", {})}
EV = [e for e in EV + new if now - e.get("at", 0) < 45 * 864e5 and e.get("v") != 0][-300:]
if RUNS <= 2: EV = [e for e in EV if e["k"] not in ("dlc", "cur")]   # the early learning runs' noise is dropped
json.dump({"at": now, "snap": SN, "ev": EV}, open("pub/watch.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("watch:", "first snapshot" if first else "%d new events" % len(new), "| pre", len(P1), "dlc", len(D1), "cur", len(C1), "ea", len(ea), "ps", len(ps))
