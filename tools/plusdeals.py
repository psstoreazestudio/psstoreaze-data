# 10.64 (his pick "11"): PS Plus-a özəl endirimlər. The store's sale list (deals.py) has only discounts for everyone; a members-only
# discount shows in the game grid as upsellServiceBranding PS_PLUS + "Save 15%" with no discountText. Every PS5 game of the Turkish and
# Ukrainian stores is read; such games are added to pub/deals.json as {d, b: normal price, p: PS Plus price, ps: 1} per store.
import json, re, time, os, urllib.request, urllib.parse
HS = "4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35"; CAT = "4cbf39e2-5749-4970-ba81-93a489e4570c"
UA = {"User-Agent": "Mozilla/5.0 Chrome/131", "content-type": "application/json"}
KEEP = ("FULL_GAME", "GAME_BUNDLE", "PREMIUM_EDITION")
def num(t):
    t = re.sub(r"[^\d,.]", "", str(t or ""))
    if not t: return 0
    t = t.replace(".", "").replace(",", ".") if "," in t else t.replace(".", "") if re.search(r"\.\d{3}$", t) else t
    try: return round(float(t), 2)
    except Exception: return 0
def page(loc, off):
    var = {"id": CAT, "pageArgs": {"size": 24, "offset": off}, "sortBy": {"name": "productReleaseDate", "isAscending": False}, "filterBy": [], "facetOptions": []}
    u = "https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s" % (urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    for k in range(5):  # 12.24.4: more patience — one failed page used to end the whole store's read (UA lost games)
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"x-psn-store-locale-override": loc})), timeout=30).read())["data"]["categoryGridRetrieve"]
        except Exception: time.sleep((2, 5, 10, 20, 30)[k])
    return None
def cover(p):
    for role in ("MASTER", "GAMEHUB_COVER_ART"):
        for m in p.get("media") or []:
            if m.get("role") == role and m.get("type") == "IMAGE" and m.get("url"): return m["url"]
    return ""
clean = lambda n: re.sub(r"\s+", " ", re.sub(r"[™®©]", "", str(n or "").replace("\xa0", " "))).strip()
EA = {}
def read(loc):
    out, off, total = {}, 0, None
    while total is None or off < min(total, 9000):
        g = page(loc, off)
        if not g:
            if total is None: break
            print("page failed", loc, off); off += 24; continue  # 12.24.4: skip that page only, keep reading
        total = (g.get("pageInfo") or {}).get("totalCount") or 0
        for p in g.get("products") or []:
            if p.get("storeDisplayClassification") not in KEEP: continue
            pr = p.get("price") or {}
            # 11.66 (his pick 29): EA Play — a game the membership includes ("EA Play" / "Included") or lets you try ("Game Trial")
            if loc == "en-TR" and "EA_ACCESS" in (pr.get("upsellServiceBranding") or []) and not re.match(r"(?i)save", str(pr.get("upsellText") or "")):
                EA[p.get("id")] = [p.get("id"), clean(p.get("name")), cover(p).replace("https://image.api.playstation.com/", ""), [x for x in (p.get("platforms") or []) if x in ("PS4", "PS5")], "trial" if re.search(r"(?i)trial", str(pr.get("upsellText") or "")) else "in", num(pr.get("basePrice"))]
            if pr.get("discountText") or "PS_PLUS" not in (pr.get("upsellServiceBranding") or []): continue
            m = re.search(r"(\d{1,2})\s*%", str(pr.get("upsellText") or ""))
            b = num(pr.get("basePrice"))
            if not m or not b: continue
            pct = int(m.group(1)); out[p.get("id")] = {"n": clean(p.get("name")), "img": cover(p), "pf": [x for x in (p.get("platforms") or []) if x in ("PS4", "PS5")], "c": p.get("storeDisplayClassification"),
                "x": {"d": "−%d%%" % pct, "b": b, "p": round(b * (100 - pct) / 100, 2), "ps": 1}}
        off += 24; time.sleep(0.12)
    return out
tr, ua = read("en-TR"), read("uk-UA")
if len(EA) >= 3:
    os.makedirs("pub", exist_ok=True); json.dump({"at": int(time.time() * 1000), "items": sorted(EA.values(), key=lambda x: (x[4] != "in", x[1].lower()))}, open("pub/eaplay.json", "w"), ensure_ascii=False, separators=(",", ":")); print("eaplay", len(EA))
print("plus-only: tr", len(tr), "ua", len(ua))
# 12.24.4 (his 18.12 10:09 «UKR qiymətini düz çəkməyib PS Plus-a özəl endirimdə» — Assassin's Creed Valhalla Complete: TR 146,25 TL,
# UA showed the full 4 295 UAH): (1) the Ukrainian store gives some games its own number (TR EP0001-PPSA22100_00-GAME… ↔ UA
# EP0001-PPSA20397_00-GAME…): same publisher, same last part, same consoles → one game; (2) a TR PS Plus price still without its UA
# one is read from that game's own Ukrainian page (PS Plus price + end), at most 60 a run.
def pkey(pid, x): a = pid.split("-"); return (a[0], a[-1], tuple(sorted(x.get("pf") or [])))
TK = {}
for pid, x in tr.items(): k = pkey(pid, x); TK[k] = None if k in TK else pid
nk = lambda pid, x: (pid.split("-")[0], re.sub(r"[^a-z0-9]", "", str(x.get("n") or "").lower()), tuple(sorted(x.get("pf") or [])))
NK = {}
for pid, x in tr.items(): k = nk(pid, x); NK[k] = None if k in NK else pid
for pid in [q for q in ua if q not in tr]:
    t = TK.get(pkey(pid, ua[pid])) or NK.get(nk(pid, ua[pid]))  # same last part, or (many share GAME000…) same publisher + name
    if t and t not in ua: ua[t] = dict(ua.pop(pid), uaid=pid)
try:
    import psx; miss = [q for q in tr if q not in ua][:60]; got = 0
    for q in miss:
        h = psx.get("https://store.playstation.com/uk-ua/product/" + q, tries=2) or ""; o = psx.price_of(h, q) if h else None
        if o and o.get("plus") and o["b"] > 0 and 0 < o["plus"]["p"] < o["b"]:
            pct = round((1 - o["plus"]["p"] / o["b"]) * 100); ua[q] = dict(tr[q], x={"d": "−%d%%" % pct, "b": o["b"], "p": o["plus"]["p"], "ps": 1}); got += 1
        time.sleep(0.3)
    print("UA from pages:", got, "/", len(miss))
except Exception as e: print("UA pages skipped", e)
p = "pub/deals.json"
if not os.path.exists(p) or not (tr or ua): raise SystemExit(0)
D = json.load(open(p)); items = D.get("items") or []; by = {x["id"]: x for x in items}; added = 0
for k, src in (("tr", tr), ("ua", ua)):
    for pid, x in src.items():
        a = by.get(pid)
        if k == "ua" and not a and x.get("uaid"): a = by.get(x["uaid"])
        if not a:
            a = {"id": pid, "n": x["n"], "pf": x["pf"], "img": x["img"], "c": x["c"], "tr": "", "ua": ""}; by[pid] = a; items.append(a); added += 1
        if not a.get(k): a[k] = x["x"]
        if k == "tr": a["n"] = x["n"]
D["items"] = items; D["n"] = len(items); D["ps"] = len(set(tr) | set(ua))
json.dump(D, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
print("deals + plus-only:", len(items), "added", added)
