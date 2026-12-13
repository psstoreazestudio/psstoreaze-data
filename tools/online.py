#!/usr/bin/env python3
# 11.86.11 (his pick 194): what the PS Store product page itself says about playing — players on one console, players online,
# "online play requires PlayStation Plus" — for every game on the site. Read from the public product page (en-tr) of the product
# the language check already found (lgs). Nothing is guessed: a page without these notices gives nothing.
# → pub/online.json {at, g: {pid: {n: [[type, value], …], d: YYYYMMDD}}, k: {slug: pid}}   Usage: online.py [--probe N]
import json, re, sys, time, os, urllib.request, urllib.error, unicodedata, datetime
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36"
PID = re.compile(r"[A-Z]{2}\d{4}-[A-Z]{4}\d{5}_\d{2}-[A-Z0-9]{4,20}")
def slug(n):
    n = unicodedata.normalize("NFD", str(n or "")); n = "".join(c for c in n if unicodedata.category(c) != "Mn").lower(); n = re.sub(r"[™®©]", "", n)
    return re.sub(r"[^a-z0-9]+", "-", n).strip("-")[:50] or "oyun"
def page(pid):
    u = "https://store.playstation.com/en-tr/product/" + pid
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "en"}), timeout=30) as r: return r.read().decode("utf-8", "ignore")
        except urllib.error.HTTPError as e:
            if e.code == 404: return ""
        except Exception: pass
        time.sleep(2 + 3 * k)
    return None
def arr(html, at):
    # the JSON array that starts at html[at] ("[" ...), strings respected
    d = 0; q = False; e = False
    for j in range(at, min(len(html), at + 200000)):
        c = html[j]
        if q:
            if e: e = False
            elif c == "\\": e = True
            elif c == '"': q = False
        elif c == '"': q = True
        elif c == "[": d += 1
        elif c == "]":
            d -= 1
            if d == 0:
                try: return json.loads(html[at:j + 1])
                except Exception: return None
    return None
def notices(html, pid):
    # every "compatibilityNotices":[…] on the page; the product's own first (the apollo object "Product:<pid>")
    out = []; spots = [m.end() - 1 for m in re.finditer(r'"compatibilityNotices"\s*:\s*\[', html)]
    own = html.find('"Product:' + pid + '"')
    spots.sort(key=lambda s: (0 if own >= 0 and s > own else 1, abs(s - own) if own >= 0 else s))
    for s in spots:
        a = arr(html, s)
        if not isinstance(a, list): continue
        for x in a:
            if isinstance(x, dict):
                if x.get("__ref") and '"' + x["__ref"] + '":' in html:
                    i = html.find('"' + x["__ref"] + '":') + len(x["__ref"]) + 3; o = None
                    try: o = json.loads(html[i:html.find("}", i) + 1])
                    except Exception: o = None
                    x = o or {}
                t, v = x.get("type") or x.get("name"), x.get("value")
                if t: out.append([str(t), "" if v is None else str(v)])
        if out: break
    return out
def items():
    V = json.load(open("pub/vitrin.json", encoding="utf-8")); S = json.load(open("pub/site.json", encoding="utf-8"))
    L = list(V.get("games", []))
    for x in S.get("secs", []):
        if x.get("k") != "rev": L += [i for i in x.get("items", []) or [] if isinstance(i, dict)]
    for k, A in (S.get("extra") or {}).items():
        if isinstance(A, list): L += [i for i in A if isinstance(i, dict)]
    return L
def main():
    probe = int(sys.argv[sys.argv.index("--probe") + 1]) if "--probe" in sys.argv else 0
    try: O = json.load(open("pub/online.json", encoding="utf-8"))
    except Exception: O = {}
    G = O.get("g") or {}; K = {}; today = int(datetime.date.today().strftime("%Y%m%d")); n = 0
    for it in items():
        m = PID.search(str(it.get("lgs") or "")) or PID.search(str(it.get("pid") or ""))
        if not m: continue
        pid = m.group(0); K[slug(it.get("n") or it.get("t"))] = pid; K[slug(it.get("t"))] = pid
        g = G.get(pid)
        if g and not probe and today - g.get("d", 0) < 14: continue
        if probe and n >= probe: continue
        h = page(pid); time.sleep(0.5)
        if h is None: continue
        N = notices(h, pid) if h else []
        if probe:
            print("PROBE", pid, it.get("t"), N, "len", len(h), "has", h.count("compatibilityNotices"))
            for mm in list(re.finditer("compatibilityNotices", h))[1:6]: i = mm.start(); print("   @", i, h[max(0, i - 150): i + 900].replace("\n", " "))
        G[pid] = {"n": N, "d": today}; n += 1
    if probe: return
    out = {"at": int(time.time() * 1000), "g": {p: G[p] for p in set(K.values()) if p in G}, "k": K}
    json.dump(out, open("pub/online.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print("pages", n, "games", len(K))
main()
