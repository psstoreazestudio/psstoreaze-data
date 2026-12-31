# 14.4 (his 31.12 23:36 picks of page 100: 1, 2, 4, 6, 8): what an edition contains, for the site, in three languages.
# editions.json (PS Store, English) + edfix.json (read from the store's descriptions by hand) + site.json opt.edok (what he let through in the app)
# → pub/ed/00.json … 63.json {L: [[kind, az, ru, en]], p: {slug: [mine, [[edition, type, [line numbers]]]]}}; kind g = the game itself, n = a game of the
#   pack, "" = something more; mine = which of the editions this post is (-1 = not known). A page of the site reads one small file (bucket of its slug).
# → pub/edask.json: posts whose name says «Deluxe», «Gold»… and whose contents nobody wrote; what was found in the description waits for his yes.
import json, os, re, sys, time, urllib.request, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edwords as W
from edslug import slug
H = os.path.dirname(os.path.abspath(__file__))
def load(p, d):
    try: return json.load(open(p))
    except Exception: return d
E, V, S, FIX, ASK = load("pub/editions.json", {}), load("pub/vitrin.json", {}), load("pub/site.json", {}), load(H + "/edfix.json", {}), load("pub/edask.json", {"L": []})
OK = (S.get("opt") or {}).get("edok") or {}
EW = re.compile(r"(-(standard|deluxe|ultimate|premium|gold|complete|definitive|digital|cross-gen|edition|bundle|plus|collectors?|launch|vault|ps4|ps5|ps4-ps5|ps4-and-ps5|version))+$")
TRIAL = re.compile(r"(?i)\b(beta|open beta|trial|demo|deneme|playtest)\b")
EDW = re.compile(r"(?i)\b(deluxe|ultimate|premium|gold|complete|definitive|edition|bundle|goty|anniversary|collection|pack|legendary)\b")
STORE, PID = set(), {}
try:
    for l in open("pub/store/all.tsv"):
        x = l.rstrip("\n").split("\t")
        if len(x) > 3 and x[0] in ("g", "e", "b"): STORE.add(W.bare(x[3])); PID.setdefault(slug(x[3]), x[2])
except Exception as e: print("store list", e)
STORE = {x for x in STORE if len(x) > 5}
def bucket(sl):
    h = 0
    for c in sl: h = (h * 31 + ord(c)) & 0x7FFFFFFF
    return h & 63
posts = {}
for g in V.get("games", []) + [g for s in S.get("secs", []) if s.get("k") not in ("rev",) and not re.match(r"a-|bal|plus|ea", str(s.get("id"))) for g in s.get("items", [])]:
    if g.get("t") and not g.get("dl"): posts.setdefault(slug(g["t"]), g["t"])
def entry(sl):
    x = E.get(sl) or {}
    if not x.get("all"): x = E.get(EW.sub("", sl)) or x
    return [e for e in x.get("all") or [] if len(e) > 2 and e[0] and e[2] and not TRIAL.search(e[0])], x.get("e") or ""
def mine(sl, al, own):
    tw, best, n = " " + sl.replace("-", " ") + " ", -1, 0
    for i, e in enumerate(al):
        q = [z for z in slug(e[0]).split("-") if z and z not in ("edition", "the", "ps4", "ps5")]
        if q and all(" " + z + " " in tw for z in q) and len(q) > n: best, n = i, len(q)
    if best >= 0: return best
    for i, e in enumerate(al):
        if own and e[0] == own: return i
    if sl == EW.sub("", sl):
        for i, e in enumerate(al):
            if e[1] == "STANDARD": return i
    return -1
def names(sl, title, al):
    o = {W.bare(title), W.bare(EW.sub("", sl).replace("-", " "))}
    for e in al:
        if e[1] == "STANDARD" and len(e[2]) == 1: o.add(W.bare(e[2][0]))
    return sorted((x for x in o if x), key=len, reverse=True)
def lines(L, nm):
    o, seen, g = [], set(), 0
    for f in L:
        r = W.say(f, nm)
        if r[0] == "x" or not r[1]: continue
        if r[0] == "g": g += 1
        if r[0] == "" and r[1] == r[3] and W.bare(f) in STORE: r[0] = "n"
        k = r[1].lower()
        if k in seen: continue
        seen.add(k); o.append(r)
    return sorted(o, key=lambda r: {"g": 0, "n": 1}.get(r[0], 2))
B = [{"L": [], "p": {}, "_": {}} for _ in range(64)]
def put(sl, me, al):
    b = B[bucket(sl)]; A = []
    for n, ty, L in al:
        ix = []
        for r in L:
            k = json.dumps(r, ensure_ascii=False)
            if k not in b["_"]: b["_"][k] = len(b["L"]); b["L"].append(r)
            ix.append(b["_"][k])
        if ix: A.append([n, ty, ix])
    if A: b["p"][sl] = [me if me < len(A) else -1, A]
def edname(t):
    m = re.search(r"(?i)((?:digital deluxe|deluxe|ultimate|premium|gold|complete|definitive|legendary|royal|jason|shadows|xxl|apex|enhanced|special|digital|console|classic|year 1|game of the year|game of the yorha|10th anniversary|crimewave)(?: edition)?)", t); return m[1].title() if m else "Paket"
want = []
for sl in sorted(set(posts) | set(E)):
    t = posts.get(sl) or sl.replace("-", " "); al, own = entry(sl); nm = names(sl, t, al); A = [[W.clean(e[0]), e[1], lines(e[2], nm)] for e in al]; me = mine(sl, al, own); fx = OK.get(sl) or FIX.get(sl)
    if isinstance(fx, str): k = [i for i, a in enumerate(A) if a[0] == W.clean(fx[1:])]; me = k[0] if k else -1; fx = None
    if not fx and (E.get(sl) or {}).get("o") and EDW.search(t) and (me < 0 or A[me][1] == "STANDARD" and len(A[me][2]) < 2) and len(E[sl]["o"]) > 1: fx = lines(E[sl]["o"], nm)   # the store's own list of this very product
    if fx:
        A = [a for a in A if a[1] == "STANDARD"]; std = bool(re.search(r"(?i)standard", t)); A.append([edname(t), "STANDARD" if std else "PREMIUM", fx]); me = len(A) - 1
    # 14.4.1 (his 01.01 00:09 picture): one game under its short name («Modern Warfare 4») is the game itself, and an edition of another game of the series is no «other edition» of this one
    if me >= 0 and not any(r[0] == "g" for r in A[me][2]):
        G = [r for r in A[me][2] if r[0] == "n"]
        if len(G) == 1:
            k = W.bare(G[0][3]); same = lambda r: r[0] == "n" and W.bare(r[3]) == k; cur = A[me]; A = [a for a in A if a is cur or any(same(r) for r in a[2])]
            A = [[a[0], a[1], [["g", "Əsas oyun", "Основная игра", r[3]] if same(r) else r for r in a[2]]] for a in A if True]; me = [a[0] for a in A].index(cur[0])
    if A and sl in posts and me >= 0 and A[me][1] == "STANDARD" and len(A[me][2]) < 2 and re.search(r"(?i)\b(bundle|collection|pack)\b", t) and not fx: me = -1
    if A and not (sl in posts and me < 0 and re.search(r"(?i)\b(bundle|collection|pack)\b", t)): put(sl, me, A)
    elif sl in posts and EDW.search(t) and OK.get(sl) != 0: want.append((sl, t))
# ---- the empty ones: the edition's own page, then its description
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36", "Accept-Language": "en"}; old = {x["s"]: x for x in ASK.get("L", [])}; now = int(time.time() * 1000); out = []
def js(x):
    try: return json.loads('"' + x + '"')
    except Exception: return x
def read(t, sl):
    pid = PID.get(sl)
    if not pid: return None
    try: h = urllib.request.urlopen(urllib.request.Request("https://store.playstation.com/en-tr/product/" + pid, headers=UA), timeout=30).read().decode("utf-8", "ignore")
    except Exception as e: print("skip", pid, str(e)[:50]); return None
    nm = names(sl, t, []); D = re.findall(r'"type":"LONG","value":"((?:[^"\\]|\\.)*)"', h); d = js(max(D, key=len)) if D else ""
    d = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br ?/?>|</li>|\r", "\n", d))); R, on = [], 0
    for l in (x.strip() for x in d.split("\n")):
        if not l: continue
        if re.search(r"(?i)\b(include[sd]?|contains?|comes with|following)\b.*:?$", l) and len(l) < 160: on = 1; continue
        if on and re.match(r"[-•*·–o>]\s*\S", l) and len(l) < 90: R.append(re.sub(r"^[-•*·–>o]\s*", "", l)); continue
        if on and R: break
    return lines(R[:14], nm)
for sl, t in want[:60]:
    o = old.get(sl)
    if o and now - o.get("at", 0) < 20 * 864e5: out.append(o); continue
    r = read(t, sl); out.append({"s": sl, "t": t, "l": r or [], "at": now}); time.sleep(.4)
os.makedirs("pub/ed", exist_ok=True)
for i, b in enumerate(B): del b["_"]; json.dump(b, open("pub/ed/%02d.json" % i, "w"), ensure_ascii=False, separators=(",", ":"))
json.dump({"at": now if out != ASK.get("L") else ASK.get("at", now), "L": out}, open("pub/edask.json", "w"), ensure_ascii=False, separators=(",", ":"))
n = sum(1 for sl in posts if sl in B[bucket(sl)]["p"]); print("site posts", len(posts), "with contents", n, "| all", sum(len(b["p"]) for b in B), "| waiting", [(x["t"], len(x["l"])) for x in out])
