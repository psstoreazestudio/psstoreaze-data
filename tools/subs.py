# 10.51 PS Plus and EA Play sale check (11.28: + GTA+, Ubisoft+ Classics, Fortnite Crew) (his wish): every morning reads the PS Plus prices for Turkey and Ukraine from playstation.com
# (/<loc>/ps-plus/: each tier and term with the store's base and sale price) and looks for EA Play in the stores' "all deals"
# list → pub/subs.json. The app shows which subscription is on sale, by how much, old / new price and AZN at the real rate.
import json, re, time, urllib.request, urllib.parse, os
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "en"}
TIER = {"1": "Essential", "2": "Extra", "3": "Deluxe"}
def get(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode("utf-8", "ignore")
        except Exception: time.sleep(3)
    return ""
def num(t):
    t = re.sub(r"[^\d,.]", "", str(t or ""))
    if not t: return 0
    t = t.replace(".", "").replace(",", ".") if "," in t else t.replace(".", "") if re.search(r"\.\d{3}$", t) else t
    try: return round(float(t), 2)
    except Exception: return 0
def plus(loc):
    h = get("https://www.playstation.com/%s/ps-plus/" % loc); out = {}
    for m in re.finditer(r"PLUS([123])T(\d\d)M", h):
        k = m.group(1) + ":" + m.group(2)
        w = h[m.end(): m.end() + 2500]
        b = re.search(r'"basePrice":"([^"]*)"', w); p = re.search(r'"discountedPrice":"([^"]*)"', w); d = re.search(r'"discountText":"([^"]*)"', w)
        if not b or not p: continue
        bb, pp = num(b.group(1)), num(p.group(1))
        if not bb or k in out: continue
        out[k] = {"t": TIER[m.group(1)], "m": int(m.group(2)), "b": bb, "p": pp, "d": (d.group(1) if d and d.group(1) else ("−%d%%" % round((1 - pp / bb) * 100) if pp < bb else ""))}
    return sorted(out.values(), key=lambda x: ("Essential Extra Deluxe".split().index(x["t"]), x["m"]))
HS = "4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35"; CAT = "3f772501-f6f8-49b7-abac-874a88ca4897"
def page(loc, off):
    var = {"id": CAT, "pageArgs": {"size": 24, "offset": off}, "sortBy": {"name": "sales30", "isAscending": False}, "filterBy": [], "facetOptions": []}
    u = "https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s" % (urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    for k in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"content-type": "application/json", "x-psn-store-locale-override": loc})), timeout=30).read())["data"]["categoryGridRetrieve"]
        except Exception: time.sleep(2)
    return None
def eaplay(loc):
    off, tot, out = 0, None, []
    while tot is None or off < tot:
        g = page(loc, off)
        if not g: break
        tot = (g.get("pageInfo") or {}).get("totalCount") or 0
        for p in g.get("products") or []:
            n = p.get("name") or ""; pr = p.get("price") or {}
            if re.search(r"(?i)\bEA\s*Play\b", n) and not re.search(r"(?i)\bpro\b", n) and pr.get("discountText"):
                out.append({"n": re.sub(r"[™®©]", "", n).strip(), "b": num(pr.get("basePrice")), "p": num(pr.get("discountedPrice")), "d": pr["discountText"].replace("-", "−")})
        off += 24; time.sleep(0.1)
    return out
# 11.28 (his wish): other subscriptions too — GTA+ and Ubisoft+ Classics (1 month) from their store pages, TR and UKR.
# Fortnite Crew is not sold in PS Store as a product (it is bought inside the game), so it has no store price: the app says so.
OTH = [("gta", "GTA+", "10008506", "GTAPLUS00001T01M"), ("ubi", "Ubisoft+ Classics", "10007950", "UBISOFTPLUS1T01M")]
def one(loc, concept, tail):
    h = get("https://store.playstation.com/%s/concept/%s" % (loc, concept))
    if not h: return None
    img = re.search(r'"image":"(https://image\.api\.playstation\.com/[^"]+)"', h)
    for m in re.finditer(r'"basePriceValue":(\d+),"discountedValue":(\d+)', h):
        w = h[max(0, m.start() - 1500): m.start()]
        if tail not in w: continue
        b, p = int(m.group(1)) / 100, int(m.group(2)) / 100; d = re.findall(r'"displayDiscountText":(null|"[^"]*")', w)
        dd = d[-1].strip('"') if d and d[-1] != "null" else ""
        if b: return {"b": b, "p": p, "d": (dd.replace("-", "−") if p < b else ""), "img": img and img.group(1)}
    for m in re.finditer(r'"priceOrText":"([^"]*)","originalPrice":"([^"]*)"', h):
        w = h[max(0, m.start() - 600): m.start()]
        if tail not in w: continue
        p = num(m.group(1)); b = num(m.group(2)) or p
        if p: return {"b": b, "p": p, "d": ("−%d%%" % round((1 - p / b) * 100) if p < b else ""), "img": img and img.group(1)}
    return None
def others():
    out = []
    for k, n, c, t in OTH:
        tr, ua = one("en-tr", c, t), one("uk-ua", c, t)
        img = (tr or {}).pop("img", None) or (ua or {}).pop("img", None)
        if ua: ua.pop("img", None)
        out.append({"k": k, "n": n, "m": 1, "tr": tr, "ua": ua, "img": img, "u": "https://store.playstation.com/en-tr/concept/" + c})
    out.append({"k": "fn", "n": "Fortnite Crew", "m": 1, "tr": None, "ua": None, "ingame": True})
    return out
R = {"at": int(time.time() * 1000), "plus": {"tr": plus("en-tr"), "ua": plus("uk-ua")}, "ea": {"tr": eaplay("en-TR"), "ua": eaplay("uk-UA")}, "oth": others()}
print("subs:", json.dumps(R, ensure_ascii=False)[:1500])
if R["plus"]["tr"] or R["plus"]["ua"]:
    os.makedirs("pub", exist_ok=True); json.dump(R, open("pub/subs.json", "w"), ensure_ascii=False, separators=(",", ":"))
