# 10.56 store price changes for games on our site (his pick "11"): after deals.py writes today's list, today is compared with
# yesterday's committed pub/deals.json for every game that is on the site (vitrin + site sections + his own posters): the store
# sale ended, the discount got deeper, or the price went up → pub/changes.json (last 7 days). The app warns him to update the poster.
import json, re, subprocess, time, datetime, os
slug = lambda n: re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", re.sub(r"[™®©]", "", str(n or "")).lower())).strip("-")
def load(path, ref=None):
    try: return json.loads(subprocess.check_output(["git", "show", ref + ":" + path]).decode()) if ref else json.load(open(path))
    except Exception: return None
new, old = load("pub/deals.json"), load("pub/deals.json", "HEAD")
v, s = load("pub/vitrin.json") or {}, load("pub/site.json") or {}
ours = {}
for g in v.get("games", []): ours[slug(g.get("t"))] = g.get("t")
for x in s.get("secs", []):
    if x.get("k") != "rev": [ours.__setitem__(slug(it.get("t")), it.get("t")) for it in x.get("items", []) if it.get("t")]
for k, L in (s.get("extra") or {}).items():
    if isinstance(L, list): [ours.__setitem__(slug(it.get("t")), it.get("t")) for it in L if isinstance(it, dict) and it.get("t")]
today = (datetime.datetime.utcnow() + datetime.timedelta(hours=4)).strftime("%d.%m.%Y")
prev = load("pub/changes.json") or {"items": []}
keep = [c for c in prev.get("items", []) if (datetime.datetime.utcnow() - datetime.datetime.utcfromtimestamp(c.get("at", 0) / 1000)).days < 7]
out = []
if new and old:
    N = {slug(x["n"]): x for x in new.get("items", [])}; O = {slug(x["n"]): x for x in old.get("items", [])}
    for k, title in ours.items():
        a, b = O.get(k), N.get(k)
        for r in ("tr", "ua"):
            pa = (a or {}).get(r) or {}; pb = (b or {}).get(r) or {}
            pa = pa if isinstance(pa, dict) else {}; pb = pb if isinstance(pb, dict) else {}
            if pa.get("p") and not pb.get("p"): out.append({"t": title, "r": r, "k": "ended", "old": pa.get("p"), "new": pa.get("b") or 0})
            elif pa.get("p") and pb.get("p") and abs(pb["p"] - pa["p"]) >= 0.01: out.append({"t": title, "r": r, "k": "lower" if pb["p"] < pa["p"] else "higher", "old": pa["p"], "new": pb["p"], "d": pb.get("d")})
            elif not pa.get("p") and pb.get("p") and a is None and old: out.append({"t": title, "r": r, "k": "sale", "old": pb.get("b") or 0, "new": pb["p"], "d": pb.get("d")})
now = int(time.time() * 1000)
for c in out: c["at"] = now; c["day"] = today
seen = {(c["t"], c["r"], c["k"], c["day"]) for c in out}
items = out + [c for c in keep if (c["t"], c["r"], c["k"], c["day"]) not in seen]
json.dump({"at": now, "items": items[:300]}, open("pub/changes.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("changes:", len(out), "today;", len(items), "kept;", [ (c["t"], c["r"], c["k"]) for c in out[:8]])
