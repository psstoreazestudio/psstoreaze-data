# 11.61 (his wish 09.12): the PlayStation Store's "Games to wishlist" list (PS5WM_GMA_GAMESTOWISHLIST_DYNA, the games that have
# no price yet) is read every morning → pub/wishlist.json. A game that leaves that list, or shows up in the store with a price, has
# opened for pre-order: the store search gives its TR and UKR price (every edition) and it goes to "pre" with today's time.
# The site shows the list (customers tap "Xəbər ver"), the app and the Pro notification show the "pre" ones with price and rate.
import json, re, time, os, urllib.request, urllib.parse
HS = "4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35"; CAT = "ca30992e-0de1-4092-b514-e00438fbc0d9"
SH = "4df6284f982e57bec70f23c77e2c219dc792eb19af7fb3d3a81767aa3f1958aa"; IMG = "https://image.api.playstation.com/"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36", "content-type": "application/json"}
KEEP = ("FULL_GAME", "GAME_BUNDLE", "PREMIUM_EDITION")
def gql(op, h, var, loc):
    u = "https://web.np.playstation.com/api/graphql/v1/op?operationName=%s&variables=%s&extensions=%s" % (op, urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": h}})))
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
def cover(M):
    for r in ("MASTER", "GAMEHUB_COVER_ART", "PORTRAIT_BANNER", "FOUR_BY_THREE_BANNER", "SCREENSHOT"):
        for m in M or []:
            if m.get("role") == r and m.get("type") == "IMAGE" and m.get("url"): u = m["url"]; return u[len(IMG):] if u.startswith(IMG) else u
    return ""
def extra(M):
    """11.62: up to 4 screenshots and the preview video, for the site's game page"""
    sh = [m["url"] for m in M or [] if m.get("role") == "SCREENSHOT" and m.get("type") == "IMAGE" and m.get("url")][:4]
    v = next((m["url"] for m in M or [] if m.get("type") == "VIDEO" and m.get("url")), "")
    return [u[len(IMG):] if u.startswith(IMG) else u for u in sh], v
def concepts():
    out, off = [], 0
    while off < 2400:
        g = gql("categoryGridRetrieve", HS, {"id": CAT, "pageArgs": {"size": 24, "offset": off}, "sortBy": None, "filterBy": [], "facetOptions": []}, "en-TR")
        g = g and g.get("categoryGridRetrieve")
        if not g: return None if not out else out
        for c in g.get("concepts") or []:
            if c.get("id") and c.get("name"): sh, v = extra(c.get("media")); out.append([str(c["id"]), clean(c["name"]), cover(c.get("media")), sh, v])
        pi = g.get("pageInfo") or {}
        if pi.get("isLast") or not g.get("concepts"): break
        off += 24; time.sleep(0.25)
    return out
def search(name):
    """the store search in TR and UKR: every priced game / edition / bundle whose name starts with the wishlist name"""
    k, R = key(name), {}
    for cc, lg, loc, rk in (("TR", "en", "en-TR", "tr"), ("UA", "uk", "uk-UA", "ua")):
        d = gql("getSearchResults", SH, {"countryCode": cc, "languageCode": lg, "nextCursor": "", "pageOffset": 0, "pageSize": 24, "searchTerm": name}, loc)
        for p in ((d or {}).get("universalSearch") or {}).get("results") or []:
            if not p or p.get("__typename") != "Product" or p.get("storeDisplayClassification") not in KEEP: continue
            pk = key(p.get("name"))
            if not (pk == k or pk.startswith(k + " ")) or re.search(r"(?i)\bupgrade\b|оновлення|обновление|yükseltme", p.get("name") or ""): continue
            pr = p.get("price") or {}; v = num(pr.get("discountedPrice") or pr.get("basePrice"))
            if not v: continue
            a = R.setdefault(p["id"], {"pid": p["id"], "n": clean(p.get("name")), "c": p.get("storeDisplayClassification"), "pf": [x for x in (p.get("platforms") or []) if x in ("PS4", "PS5")], "img": cover(p.get("media")), "tr": 0, "ua": 0})
            if rk == "tr": a["n"] = clean(p.get("name"))
            a[rk] = v
        time.sleep(0.4)
    return sorted(R.values(), key=lambda a: (a["tr"] or 1e9, a["ua"] or 1e9))
# 11.82 (his pick 2, 11.12): each wishlist game's release date from its public store page (releaseDate: COMING_SOON / YEAR /
# MONTH_YEAR / DAY_MONTH_YEAR). When a game gets its first date, or a more exact / another date, it goes to "dated" (45 days) →
# the app's list, the Pro notification and the «ÇIXIŞ TARİXİ AÇIQLANDI» post.
import concurrent.futures as CF
RANK = {"COMING_SOON": 0, "YEAR": 1, "MONTH_YEAR": 2, "DAY_MONTH_YEAR": 3}
def reldate(cid):
    for k in range(2):
        try:
            h = urllib.request.urlopen(urllib.request.Request("https://store.playstation.com/tr-tr/concept/" + cid, headers={"User-Agent": UA["User-Agent"], "Accept-Language": "tr-TR"}), timeout=25).read().decode("utf-8", "ignore")
            m = re.search(r'"Concept:' + re.escape(cid) + r'":\{[^{}]*?"releaseDate":\{"__typename":"ReleaseDate","type":"([A-Z_]+)","value":(null|"[^"]*")', h)
            if m: return [m.group(1), (m.group(2).strip('"')[:10] if m.group(2) != "null" else "")]
            return None
        except Exception: time.sleep(1 + k)
    return None
def main():
    now = int(time.time() * 1000)
    try: old = json.load(open("pub/wishlist.json"))
    except Exception: old = {}
    L = concepts()
    if not L or len(L) < 50: print("wishlist: store list not read, kept the old file"); return
    first = {x[0]: x[3] for x in old.get("items", []) if len(x) > 3}
    items = [[i, n, img, first.get(i) or (now if old else 0), sh, v] for i, n, img, sh, v in L]
    oldrel = {x[0]: x[6] for x in old.get("items", []) if len(x) > 6 and x[6]}
    with CF.ThreadPoolExecutor(8) as ex: RD = dict(zip([x[0] for x in items], ex.map(reldate, [x[0] for x in items])))
    dated = [d for d in (old.get("dated") or []) if now - d.get("at", 0) < 45 * 864e5]; got = 0
    for x in items:
        r = RD.get(x[0]) or oldrel.get(x[0]); x.append(r or "")
        if RD.get(x[0]): got += 1
        o, r2 = oldrel.get(x[0]), RD.get(x[0])
        if o and r2 and r2[0] != "COMING_SOON" and (RANK.get(r2[0], 0) > RANK.get(o[0], 0) or (RANK.get(r2[0]) == RANK.get(o[0]) and r2[1] != o[1])):
            dated = [d for d in dated if d["id"] != x[0]]; dated.insert(0, {"id": x[0], "n": x[1], "img": x[2], "t": r2[0], "v": r2[1], "was": o, "at": now})
    print("release dates read:", got, "of", len(items), "| newly dated:", [d["n"] for d in dated if d["at"] == now])
    here = {x[0] for x in items}
    # games that left the list wait in "gone" (up to 21 days) until the store shows a price for them
    gone = {k: v for k, v in (old.get("gone") or {}).items() if now - v[2] < 21 * 864e5 and k not in here}
    for x in old.get("items", []):
        if x[0] not in here and x[0] not in gone: gone[x[0]] = [x[1], x[2], now]
    pre = [p for p in old.get("pre", []) if now - p["at"] < 45 * 864e5]
    have = {p["id"] for p in pre}
    # a game still in the list may already sell (pre-order) in newgames.json, by name
    try: NG = {key(g["n"]): g for g in json.load(open("pub/newgames.json")).get("items", [])}
    except Exception: NG = {}
    chk = [(k, v[0], v[1]) for k, v in gone.items() if k not in have]
    chk += [(x[0], x[1], x[2]) for x in items if x[0] not in have and any(g == key(x[1]) or g.startswith(key(x[1]) + " ") for g in NG)]
    found = 0
    for cid, n, img in chk[:60]:
        E = search(n)
        if not E: continue
        s = E[0]
        pre.insert(0, {"id": cid, "n": n, "img": img or s["img"], "at": now, "pid": s["pid"], "pn": s["n"], "pf": s["pf"], "tr": s["tr"], "ua": s["ua"], "ed": [[e["pid"], e["n"], e["tr"], e["ua"]] for e in E[:6]]})
        gone.pop(cid, None); found += 1
    items = [x for x in items if x[0] not in {p["id"] for p in pre}]
    R = {"at": now, "n": len(items), "items": items, "pre": pre[:60], "gone": gone, "dated": dated[:60]}
    os.makedirs("pub", exist_ok=True); json.dump(R, open("pub/wishlist.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print("wishlist:", len(items), "in list,", len(gone), "waiting for a price,", found, "opened today:", [p["n"] for p in pre[:found]])
if __name__ == "__main__": main()
