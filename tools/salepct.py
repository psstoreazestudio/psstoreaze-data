# 11.85 (his pick 47): the site's sale list can be sorted by the biggest discount — each sale post's PS Store discount (%) by its
# product id (vitrin "lgs") or name, from today's deals.json → pub/salepct.json {slug: pct}
import json, re, unicodedata
def slugN(n):
    n = unicodedata.normalize("NFD", str(n or "")); n = "".join(c for c in n if unicodedata.category(c) != "Mn").lower()
    n = re.sub(r"[™®©]", "", n); return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", n))[:50] or "oyun"
def load(p, d):
    try: return json.load(open(p))
    except Exception: return d
v, deals = load("pub/vitrin.json", {}), load("pub/deals.json", {})
def pc(x):
    best = 0
    for r in ("tr", "ua"):
        m = re.search(r"(\d+)", str((x.get(r) or {}).get("d") or ""))
        if m: best = max(best, int(m.group(1)))
    return best
byId, byN = {}, {}
for x in deals.get("items", []): p = pc(x); byId[x.get("id")] = p; byN.setdefault(slugN(x.get("n")), p)
out = {}
for g in v.get("games", []):
    m = re.search(r"[A-Z]{2}\d{4}-[A-Z]{4}\d{5}_\d\d-[A-Z0-9]{16}", str(g.get("lgs") or ""))
    p = (byId.get(m.group(0)) if m else 0) or byN.get(slugN(g.get("t"))) or byN.get(slugN(g.get("n")))
    if p: out[slugN(g.get("t"))] = p
json.dump(out, open("pub/salepct.json", "w"), separators=(",", ":"))
print("salepct", len(out), "of", len(v.get("games", [])))
