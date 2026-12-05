# 10.57 official screenshots for the game pages (his pick "10"): for every game on the site the PS Store product page is read once
# (product id from the language lookup "lgs" or from today's deals list) and its SCREENSHOT pictures are kept → pub/shots.json
# {slug: [urls]}. Only games without pictures yet are read, at most 200 per run.
import json, re, time, urllib.request, os
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36", "Accept-Language": "en"}
def slugN(n):
    import unicodedata
    n = unicodedata.normalize("NFD", str(n or "")); n = "".join(c for c in n if unicodedata.category(c) != "Mn").lower()
    n = re.sub(r"[™®©]", "", n); return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", n))[:50] or "oyun"
def load(p, d):
    try: return json.load(open(p))
    except Exception: return d
v, s, deals = load("pub/vitrin.json", {}), load("pub/site.json", {}), load("pub/deals.json", {})
S = load("pub/shots.json", {})
D = {slugN(x.get("n")): x.get("id") for x in deals.get("items", [])}
games = list(v.get("games", []))
for x in s.get("secs", []):
    if x.get("k") not in ("rev", "cat"): games += x.get("items", [])
for k, L in (s.get("extra") or {}).items():
    if isinstance(L, list): games += [i for i in L if isinstance(i, dict)]
todo = []
for g in games:
    t = g.get("t");  sl = slugN(t)
    if not t or sl in S: continue
    pid = ""
    m = re.search(r"[A-Z]{2}\d{4}-[A-Z]{4}\d{5}_00-[A-Z0-9]{16}", str(g.get("lgs") or ""))
    if m: pid = m.group(0)
    pid = pid or D.get(sl, "")
    if pid: todo.append((sl, pid))
n = 0
for sl, pid in todo[:200]:
    try:
        h = urllib.request.urlopen(urllib.request.Request("https://store.playstation.com/en-tr/product/" + pid, headers=UA), timeout=30).read().decode("utf-8", "ignore")
        sh = []
        for m in re.finditer(r'"role":"SCREENSHOT","type":"IMAGE","url":"([^"]+)"|"type":"IMAGE","role":"SCREENSHOT","url":"([^"]+)"|"url":"([^"]+)","role":"SCREENSHOT"', h):
            u = next(x for x in m.groups() if x)
            if u not in sh: sh.append(u)
        S[sl] = sh[:10]; n += 1
    except Exception as e: print("skip", sl, e)
    time.sleep(0.4)
json.dump(S, open("pub/shots.json", "w"), separators=(",", ":"))
print("shots:", n, "read;", sum(1 for x in S.values() if x), "games with pictures;", len(todo) - n, "left")
