# his pick 66 (22.12.2026): the store changed a game's cover → pub/covers.json [{t,n,old,new:[..]}] for the app's «Yenilə» list.
# Sure cases only: the post's picture is no longer used by ANY product in our store lists, and a product with exactly the same name has another.
import json, re
L = lambda f, d: json.load(open("pub/" + f)) if __import__("os").path.exists("pub/" + f) else d
nz = lambda t: re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", re.sub(r"[™®©]", "", t or "").lower())).strip()
b = lambda u: (u or "").split("?")[0].split("/")[-1]
c, d, v, s = L("catalog.json", {}).get("items", []), L("deals.json", {}).get("items", []), L("vitrin.json", {}), L("site.json", {})
if len(c) < 5000: raise SystemExit("catalog short")
ab = lambda u: u if u.startswith("http") else "https://image.api.playstation.com/" + u
use, N = set(), {}
for n, i in [(x["n"], x.get("img")) for x in d] + [(x[0], x[1]) for x in c]:
    if i: use.add(b(i)); N.setdefault(nz(n), []).append(ab(i))
out, seen = [], set()
for g in v.get("games", []) + [i for x in s.get("secs", []) if x.get("k") not in ("rev", "ask") for i in x.get("items", [])]:
    k = nz(g.get("n") or g.get("t")); p = g.get("ps")
    if p and k in N and b(p) not in use and (k, p) not in seen: seen.add((k, p)); out.append({"t": g["t"], "n": g.get("n") or g["t"], "old": p, "new": list(dict.fromkeys(N[k]))[:3]})
try: o = json.load(open("pub/covers.json"))["items"]
except Exception: o = None
if o != out: json.dump({"at": int(__import__("time").time() * 1000), "items": out}, open("pub/covers.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(out))
