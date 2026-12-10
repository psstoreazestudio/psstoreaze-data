# 11.79.4 (his ask 10.12 22:47: "saytda endirimlərdə də, oyunlar bölməsində də filtrə «yeni əlavə olunanlar» qoy"):
# pub/sitefirst.json = {game title (lower case): first time it was on the site, ms}. Runs when the app writes vitrin.json / site.json.
# The first run takes the PS Store "first seen on sale" time (dealseen.json) for sale games and the "at" time of his Yeni oyunlar;
# everything else already there counts as old (0).
import json, os, time, re
now = int(time.time() * 1000); p = "pub/sitefirst.json"
F = json.load(open(p)) if os.path.exists(p) else None; first = F is None; F = F or {}
k = lambda t: re.sub(r"\s+", " ", str(t or "")).strip().lower()
try: SEEN = json.load(open("pub/dealseen.json"))
except Exception: SEEN = {}
add = 0
def put(t, ts):
    global add
    key = k(t)
    if key and key not in F: F[key] = ts; add += 1
v = json.load(open("pub/vitrin.json"))
for g in v.get("games") or []:
    pid = str(g.get("lgs") or "").split(" · ")[-1]
    put(g.get("t"), (SEEN.get(pid) or 0) if first else now)
s = json.load(open("pub/site.json"))
for sc in s.get("secs") or []:
    for it in sc.get("items") or []:
        if it.get("t"): put(it.get("t"), (it.get("at") or 0) if first else (it.get("at") or now))
print("added", add, "total", len(F))
if add: json.dump(F, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
