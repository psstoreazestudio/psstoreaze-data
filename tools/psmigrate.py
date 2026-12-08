#!/usr/bin/env python3
# 11.44 (his choice "Mağaza"): the site shows each game like the PlayStation Store page — the store's own cover (ps), its name
# as the store writes it (n), PS4 / PS5 (pf) and "(N oyun)" for a bundle (k). This fills those fields for the games already on
# the site, from the PS Store product id each game already carries (lgs / lgp / pid; written when the game was taken from the
# store), else from the store's search by name. His prices, dates, texts stay as they are; a game not found keeps its poster.
# Usage: psmigrate.py <pub dir> [--apply]   (without --apply it only reports)
import json, re, sys, time, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
PUB = sys.argv[1]; APPLY = "--apply" in sys.argv
# langs.py's helpers (PS Store GraphQL, name matching) without running its main part
_argv = sys.argv[:]; sys.argv = [sys.argv[0], PUB, "--dry"]
src = open(os.path.join(HERE, "langs.py"), encoding="utf-8").read(); src = src[:src.index("\ndef main()")]
L = {"__name__": "langs"}; exec(compile(src, "langs.py", "exec"), L); sys.argv = _argv
gql, product, norm, close, ED, clean, walk = L["gql"], L["product"], L["norm"], L["close"], L["ED"], L["clean"], L["walk"]
IDRE = re.compile(r"[A-Z]{2}\d{4}-[A-Z]{4}\d{5}_\d{2}-[A-Z0-9]{16}")

def cover(d):
    # the square store cover: MASTER first, then the other square roles
    media = d.get("media") or []
    for role in ("MASTER", "GAMEHUB_COVER_ART", "FOUR_BY_THREE_BANNER"):
        for m in media:
            if isinstance(m, dict) and m.get("role") == role and m.get("type") == "IMAGE" and str(m.get("url", "")).startswith("https://image.api.playstation.com/"):
                return m["url"].split("?")[0]
    return ""
def info(pid):
    for loc in ("tr-TR", "uk-UA"):
        d = product(pid, loc); time.sleep(0.35)
        if d:
            img = cover(d)
            if img: return {"ps": img, "n": d.get("invariantName") or d.get("name") or "", "pf": [p.lower() for p in (d.get("platforms") or []) if p in ("PS4", "PS5")]}
    return None
def search(title):
    term = re.sub(r"\s+", " ", re.sub(r"\(\s*\d+\s*oyun\s*\)", " ", str(title), flags=re.I)).strip()
    for C, Lg, loc in (("TR", "tr", "tr-TR"), ("UA", "uk", "uk-UA")):
        sj = gql("getSearchResults", {"countryCode": C, "languageCode": Lg, "nextCursor": "", "pageOffset": 0, "pageSize": 24, "searchTerm": term}, loc); time.sleep(0.4)
        best = None
        for o in walk(sj, []):
            nm = o.get("invariantName") or o.get("name") or ""
            if not nm: continue
            # the same game AND the same edition words (Deluxe is not Standard)
            if norm(nm) == norm(clean(title)) or (close(nm, title) and set(re.findall(ED, norm(nm))) == set(re.findall(ED, norm(clean(title))))):
                best = o["id"]; break
        if best:
            r = info(best)
            if r: return best, r
        if "--debug" in sys.argv: print("   cand", C, term, "→", [(o.get("invariantName") or o.get("name"), o.get("id")) for o in walk(sj, []) if (o.get("invariantName") or o.get("name"))][:8])
    return "", None
def tidy(n):
    # the store's name without ™ ® and without a trailing "PS4 & PS5" (the marks on the picture say that)
    n = re.sub(r"[™®©]", "", str(n)); n = re.sub(r"\s*[\(\-–]?\s*PS4\s*(?:&|and|/|\+)\s*PS5\s*\)?\s*$", "", n, flags=re.I); n = re.sub(r"\s*[\(\-–]?\s*PS[45]\s*\)?\s*$", "", n, flags=re.I)
    return re.sub(r"\s+", " ", n).strip()
def eds(t):
    # the edition words of a name (Deluxe, Ultimate, Cross-Gen…): the store product must have the same ones as his title
    x = norm(clean(t)).replace("cross gen", "cross-gen")
    return set(re.findall(ED, x)) - {"digital"}
def same_ed(name, title): return eds(name) == eds(title)
# the store's own lists already in this repo (sale list, catalogue, new games): exact name + edition first
LOCAL = {}
for f, get in (("deals.json", lambda j: [(x.get("n"), x.get("img"), x.get("pf") or [], x.get("id", "")) for x in j.get("items", [])]),
               ("newgames.json", lambda j: [(x.get("n"), x.get("img"), x.get("pf") or [], x.get("id", "")) for x in j.get("items", [])]),
               ("catalog.json", lambda j: [(x[0], x[1], ["PS" + q for q in str(x[2] or "")], x[3] if len(x) > 3 else "") for x in j.get("items", [])])):
    try:
        for n, img, pf, i in get(json.load(open(os.path.join(PUB, f), encoding="utf-8"))):
            if n and img: LOCAL.setdefault(norm(tidy(n)), {"ps": img.split("?")[0], "n": n, "pf": [p.lower() for p in pf if p in ("PS4", "PS5")]})
    except Exception as e: print("skip", f, e)
def count(t, n):
    m = re.search(r"\((\d+)\s*oyun\)", str(t), re.I)
    if m: return int(m.group(1))
    l = (str(n) + " " + str(t)).lower()
    if "quadrilogy" in l: return 4
    if "triple" in l: return 3
    if "trilogy" in l and "+" not in l: return 3
    # "A + B": only parts that are games themselves (two words or a number), not an add-on ("Devil May Cry 5 Deluxe + Vergil")
    parts = [p.strip() for p in re.split(r"\s\+\s", str(n))]
    if len(parts) > 1 and "trilogy" not in l and all(len(p.split()) >= 2 or re.search(r"\d", p) for p in parts[1:]): return len(parts)
    return 0

V = json.load(open(os.path.join(PUB, "vitrin.json"), encoding="utf-8")); S = json.load(open(os.path.join(PUB, "site.json"), encoding="utf-8"))
items = [("sale", g) for g in V.get("games", [])]
for s in S.get("secs", []):
    if s.get("k") in ("rev",) or s.get("id") in ("rev",): continue
    for it in s.get("items", []):
        if it.get("t") and (it.get("tr") or it.get("ua")): items.append((s.get("id"), it))
# 11.44.1 (his note: these are all in the store, he took them from the app's search): the store products of the cards the name
# search could not settle (written differently from the store, or with a different edition word)
MAP = {"DIRT 5 YEAR 1": "EP4001-PPSA01551_00-DIRT5YEARONEEDIT", "SEA OF THIEVES DELUXE EDITION": "EP6311-PPSA17668_00-DELUXEPACK202600",
       "HITMAN WORLD OF ASSASSINATION PART ONE INCLUDES BAWMA MISSION": "EP3969-PPSA01769_00-000000WOAPARTONE",
       "CUPHEAD & CUPHEAD IN THE DELICIOUS LAST COURSE": "EP8254-CUSA20469_00-4979936889641357", "NFS UNBOUND PALACE EDITION": "EP0006-PPSA01717_00-DELUXEEDITION000",
       "HOGWARTS LEGACY DELUXE EDITION": "EP1018-PPSA01603_00-HOGWARTSLGCYDELX", "Fable": "UP6312-PPSA31381_00-0202050640964065",
       "Forza Horizon 6 Deluxe": "UP6312-PPSA32152_00-0915536134724905"}
ALT = {"MORTAL KOMBAT 11 ULTIMATE + INJUSTICE 2 LEGENDARY EDITION ULTIMATE FIGHTER BUNDLE": ["Ultimate Fighter Bundle", "Mortal Kombat 11 Ultimate Injustice 2"],
       "WWI GALLIPOLI OTTOMAN FRONTS": ["Gallipoli Ottoman Fronts", "WWI Gallipoli"],
       "CRASH BANDICOOT N. SANE TRILOGY + SPYRO REIGNITED TRILOGY + CRASH TEAM RACING NITRO-FUELED": ["Crash Spyro Triple Play"]}
def loose(terms, title):
    # the store's search for another wording; the first product whose words cover the card's main words
    for term in terms:
        sj = gql("getSearchResults", {"countryCode": "TR", "languageCode": "en", "nextCursor": "", "pageOffset": 0, "pageSize": 24, "searchTerm": term}, "en-TR"); time.sleep(0.4)
        cands = [(o.get("invariantName") or o.get("name") or "", o.get("id")) for o in walk(sj, []) if (o.get("invariantName") or o.get("name"))]
        print("   alt", term, "→", cands[:6])
        want = set(norm(term).split())
        for nm, i in cands:
            if want <= set(norm(nm).split()) and not re.search(r"pack|level|upgrade|demo|trial|coins|points", nm, re.I):
                r = info(i)
                if r: return i, r
    return "", None
cache, ok, miss = {}, 0, []
for sec, it in items:
    if it.get("ps"): ok += 1; continue
    ids = IDRE.findall(" ".join(str(it.get(k) or "") for k in ("lgs", "lgp", "pid")))
    r, pid = LOCAL.get(norm(tidy(clean(it["t"])))), ""
    if not r:
        for pid in ids[:2]:
            if pid not in cache: cache[pid] = info(pid)
            r = cache[pid] if cache[pid] and same_ed(cache[pid]["n"], it["t"]) else None
            if r: break
    if not r and it["t"] in MAP: pid = MAP[it["t"]]; r = info(pid)
    if not r: pid, r = search(it["t"])
    if not r and it["t"] in ALT: pid, r = loose(ALT[it["t"]], it["t"])
    if not r: miss.append(sec + " · " + it["t"]); print("MISS", sec, "|", it["t"], "|", ids[:1]); continue
    it["ps"] = r["ps"]; it["n"] = tidy(r["n"]) or it["t"]
    if not it.get("pf") and r["pf"]: it["pf"] = r["pf"]
    k = count(it["t"], it["n"])
    if k > 1: it["k"] = k
    ok += 1; print("OK  ", sec, "|", it["t"], "→", it["n"], "|", (it.get("pf") or []), ("k=%d" % k if k > 1 else ""))
DL = {}
try:
    for x in json.load(open(os.path.join(PUB, "deals.json"), encoding="utf-8")).get("items", []):
        if (x.get("tr") or {}).get("ps") or (x.get("ua") or {}).get("ps"): DL[norm(tidy(x.get("n")))] = 1
except Exception: pass
npl = 0
for sec, it in items:
    if it.get("n") and DL.get(norm(tidy(it["n"]))): it["pl"] = 1; npl += 1
print("PS Plus-only sales:", npl)
# the two sale slides' titles (the app writes them itself from now on)
TX = {"ilin-son-fursetleri": {"az": {"top": "XÜSUSİ ENDİRİMLƏR", "l1": "İLİN SON", "l2": "FÜRSƏTLƏRİ", "tag": "Məhdud müddətli təklif"}, "ru": {"top": "СПЕЦИАЛЬНЫЕ СКИДКИ", "l1": "ПРЕДЛОЖЕНИЯ", "l2": "КОНЦА ГОДА", "tag": "Ограниченное предложение"}, "en": {"top": "SPECIAL DEALS", "l1": "YEAR-END", "l2": "DEALS", "tag": "Limited-time offer"}},
      "daha-ucuz-oyunlar": {"az": {"top": "XÜSUSİ ENDİRİMLƏR", "l1": "DAHA UCUZ", "l2": "OYUNLAR", "tag": "Məhdud müddətli təklif"}, "ru": {"top": "СПЕЦИАЛЬНЫЕ СКИДКИ", "l1": "ИГРЫ", "l2": "ДЕШЕВЛЕ", "tag": "Ограниченное предложение"}, "en": {"top": "SPECIAL DEALS", "l1": "GAMES", "l2": "FOR LESS", "tag": "Limited-time offer"}}}
for b in S.get("ban", []):
    if b.get("sale") in TX and not b.get("tx"): b["tx"] = TX[b["sale"]]
print("\nfound %d of %d · missing %d" % (ok, len(items), len(miss)))
for m in miss: print("  -", m)
if APPLY:
    json.dump(V, open(os.path.join(PUB, "vitrin.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump(S, open(os.path.join(PUB, "site.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("written")
