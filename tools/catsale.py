# 11.27 (his wish 07.12 21:54): a game he put in the site's Oyunlar (or another games section) that goes on sale in the PS Store
# shows its sale price there by itself, and goes back to the old price when the sale ends. Every morning after "deals": each
# such site game is matched with the store's sale list (by product id when the card has it, else by name) → pub/catsale.json
# {item id: {tr: [sale, base], ua: [sale, base]}}; the site turns that ratio into the sale price from HIS own AZN price.
import json, re, time
nk = lambda s: re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", re.sub(r"\(?\s*ps4\s*(?:&|and)\s*ps5\s*\)?|\bps[45]\b", " ", str(s or "").lower().replace("’", "'")))).strip()
ED = re.compile(r"\b(ultimate|deluxe|gold|premium|definitive|complete|collector'?s?|digital deluxe|super deluxe|legendary|special|champions?|vault|goty|game of the year|anniversary|director'?s cut|royal|cross gen|enhanced|remastered|bundle|collection|trilogy|season pass|pack)\b")
ed = lambda s: " ".join(sorted(set(m.group(1) for m in ED.finditer(nk(s)))))
D = json.load(open("pub/deals.json")).get("items", [])
byid, byn = {}, {}
for x in D:
    byid[x.get("id")] = x; byn.setdefault(nk(x.get("n")), x)
# 12.73: the add-ons of his «DLC» section: only by their own product number (tools/addons.py), the store's full list of add-ons
for f in ("dlc", "map"):
    try:
        for r in json.load(open("pub/store/%s.json" % f)).get("items", []):
            o = lambda v: {"p": v[1], "b": v[0], "ps": v[3]} if v else {}
            for i in [r[0]] + ([r[7]] if len(r) > 7 and r[7] else []): byid.setdefault(i, {"id": i, "n": r[1], "tr": o(r[5]), "ua": o(r[6])})
    except Exception as e: print("add-ons not read:", f, e)
S = json.load(open("pub/site.json")); out = {}
for sec in S.get("secs", []):
    if sec.get("id") in ("pre",) or sec.get("k") in ("rev", "acc"): continue
    for it in sec.get("items") or []:
        # 12.31.4 (his 19.12 23:38: «UFC 6 Ultimate Edition endirimdə deyil, PS Plus ilə endirimdə olan Standart versiyadır»): a post can
        # carry the store number of the game's other edition — the number alone is trusted only when the edition words agree
        x = byid.get(it.get("pid")); x = x if x and ed(x.get("n")) == ed(it.get("n") or it.get("t")) else None
        x = x or byn.get(nk(it.get("t")))
        if not x: continue
        r = {}
        for k in ("tr", "ua"):
            o = x.get(k) or {}
            if o.get("p") and o.get("b") and o["p"] < o["b"]: r[k] = [o["p"], o["b"]]
        # 11.44.1: a sale only for PS Plus members says so on the site
        if r and any((x.get(k) or {}).get("ps") for k in ("tr", "ua")): r["pl"] = 1
        if r: out[it["id"]] = r
print("site games on sale in the store:", len(out))
p = "pub/catsale.json"
try: old = json.load(open(p)).get("items")
except Exception: old = None
if old == out: print("same"); raise SystemExit(0)
json.dump({"at": int(time.time() * 1000), "items": out}, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
