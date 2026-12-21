# 11.79 (his ask 10.12 16:12: "oyunların öz səhifələrində oyun içindən skrinşot və YouTube-dan treyler olsun"): for every game on the site
# the first YouTube search result for "<name> official trailer" (the YouTube results page, no API key) is kept → pub/trailers.json
# {slug: videoId}. Only games without a trailer yet are looked up, at most 150 per run; a game that found nothing is retried after 7 days.
import json, re, time, urllib.error, urllib.request, urllib.parse, unicodedata
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36", "Accept-Language": "en-US,en;q=0.8"}
def slugN(n):
    n = unicodedata.normalize("NFD", str(n or "")); n = "".join(c for c in n if unicodedata.category(c) != "Mn").lower()
    n = re.sub(r"[™®©]", "", n); return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", n))[:50] or "oyun"
def load(p, d):
    try: return json.load(open(p))
    except Exception: return d
v, s = load("pub/vitrin.json", {}), load("pub/site.json", {})
T = load("pub/trailers.json", {}); MISS = T.pop("_miss", {}) if isinstance(T.get("_miss"), dict) else {}
# 22.12.2026 (his pick 65 «Treyler yoxlaması»): a trailer YouTube took down is found (its oEmbed answers 404 / 401 / 403) and looked up again;
# the dead one is remembered so the same video is not chosen twice. 90 a run, the oldest-checked first.
BAD = T.pop("_bad", {}) if isinstance(T.get("_bad"), dict) else {}; CK = T.pop("_ck", {}) if isinstance(T.get("_ck"), dict) else {}
def alive(vid):
    try: urllib.request.urlopen(urllib.request.Request("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote("https://www.youtube.com/watch?v=" + vid), headers=UA), timeout=20).read(); return True
    except urllib.error.HTTPError as e: return False if e.code in (400, 401, 403, 404) else None
    except Exception: return None
gone = []
if "--nocheck" not in __import__("sys").argv:
    res = []
    for sl in sorted(T, key=lambda k: CK.get(k, 0))[:90]: res.append((sl, alive(T[sl]))); time.sleep(0.25)
    dead = [sl for sl, a in res if a is False]
    if len(dead) <= max(6, len(res) * 0.3):   # more than that at once = YouTube refuses this machine, not dead videos
        for sl, a in res:
            if a: CK[sl] = int(time.time())
        for sl in dead: BAD.setdefault(sl, []).append(T.pop(sl)); CK.pop(sl, None); MISS.pop(sl, None); gone.append(sl)
    print("trailers checked:", len(res), "dead:", len(dead), dead[:8])
games = list(v.get("games", []))
for x in s.get("secs", []):
    if x.get("kind") not in ("rev", "acc") and x.get("k") not in ("rev", "cat"): games += x.get("items", [])
for k, L in (s.get("extra") or {}).items():
    if isinstance(L, list): games += [i for i in L if isinstance(i, dict)]
EDW = re.compile(r"\b(digital|deluxe|ultimate|gold|premium|complete|standard|definitive|enhanced|special|collector'?s?|cross[- ]gen|bundle|edition|ps4|ps5|&)\b", re.I)
now = int(time.time()); todo, seen = [], set()
for g in games:
    t = g.get("n") or g.get("t"); sl = slugN(g.get("t"))
    if not t or sl in T or sl in seen or now - MISS.get(sl, 0) < 7 * 86400: continue
    seen.add(sl); base = re.sub(r"\s+", " ", EDW.sub(" ", re.sub(r"[™®©:\-–()]", " ", str(t)))).strip()
    todo.append((sl, base))
n = 0
for sl, q in todo[:150]:
    try:
        u = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(q + " official trailer") + "&sp=EgIQAQ%253D%253D"
        h = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf-8", "ignore")
        vid = ""
        for m in re.finditer(r'"videoRenderer":\{"videoId":"([\w-]{11})".{0,6000}?"title":\{"runs":\[\{"text":"([^"]+)"', h):
            if m.group(1) in BAD.get(sl, []): continue
            tt = m.group(2).lower()
            if "trailer" in tt or "launch" in tt or "reveal" in tt: vid = m.group(1); break
            if not vid: vid = m.group(1)
        if vid: T[sl] = vid; n += 1
        else: MISS[sl] = now
    except Exception as e: print("skip", sl, e); MISS[sl] = now
    time.sleep(1.0)
if MISS: T["_miss"] = MISS
if BAD: T["_bad"] = BAD
T["_ck"] = {k: v for k, v in CK.items() if k in T}
json.dump(T, open("pub/trailers.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("trailers:", n, "new,", len([k for k in T if not k.startswith("_")]), "total,", len(todo), "todo")
