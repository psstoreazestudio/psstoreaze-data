# his pick 69 (22.12.2026): State of Play / big PlayStation showcase — every game the PlayStation Blog posted from it, with its picture
# → pub/sop.json {"at","ev":{"t","at"},"items":[{"t","n","img","u","at"}]}; the app lists them and makes the «Tezliklə» posters he ticks
import json, re, html, time, urllib.request, email.utils
UA = {"User-Agent": "Mozilla/5.0"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf-8", "replace")
    except Exception as e: print("miss", u, e); return ""
def items(x):
    out = []
    for m in re.findall(r"<item>(.*?)</item>", x, re.S):
        g = lambda t: html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", (re.search(r"<%s[^>]*>(.*?)</%s>" % (t, t), m, re.S) or [0, ""])[1])).strip()
        cats = [html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", c)).strip().lower() for c in re.findall(r"<category[^>]*>(.*?)</category>", m, re.S)]
        im = re.search(r'<(?:media:content|media:thumbnail|enclosure)[^>]*url="([^"]+)"', m) or re.search(r'<img[^>]*src="([^"]+)"', html.unescape(m))
        try: at = int(email.utils.parsedate_to_datetime(g("pubDate")).timestamp() * 1000)
        except Exception: at = 0
        out.append({"t": g("title"), "u": g("link"), "at": at, "img": html.unescape(im[1]) if im else "", "c": cats})
    return out
def name(t):
    t = re.sub(r"\s+", " ", t); m = re.match(r"^(?:\([^)]*\)\s*)?(?:First look at|Introducing|Announcing|Meet|New look at|Watch)\s+(.+)$", t, re.I); t = m[1] if m else t
    return re.split(r"\s+(?:launches|launching|arrives|arriving|comes|coming|revealed|reveals?|announced|gets|available|out|is|hits|lands|unveiled|details|gameplay|new|trailer|hands-on|debuts|brings|for PS5|on PS5|to PS5)\b|[:,–—]\s", t, 1)[0].strip(" -–—:")[:80] or t[:80]
def main():
    L = {}
    for u in ["https://blog.playstation.com/tag/state-of-play/feed/", "https://blog.playstation.com/tag/state-of-play/feed/?paged=2", "https://blog.playstation.com/tag/playstation-showcase/feed/"]:
        for i in items(get(u)): L.setdefault(i["u"], i)
    A = sorted(L.values(), key=lambda x: -x["at"])
    if not A: raise SystemExit("no feed")
    now = time.time() * 1000; rx = re.compile(r"state of play|showcase", re.I)
    ev = next((x for x in A if rx.search(x["t"])), A[0]); day = 864e5
    G = [x for x in A if abs(x["at"] - ev["at"]) < 2.5 * day and not rx.search(x["t"])]
    for x in G:
        if not x["img"]:
            p = get(x["u"]); m = re.search(r'property="og:image" content="([^"]+)"', p); x["img"] = html.unescape(m[1]) if m else ""
    J = {"at": int(now), "ev": {"t": ev["t"], "at": ev["at"], "u": ev["u"]}, "items": [{"t": x["t"], "n": name(x["t"]), "img": x["img"], "u": x["u"], "at": x["at"]} for x in G[:60]]}
    try: old = json.load(open("pub/sop.json"))
    except Exception: old = {}
    if old.get("items") == J["items"]: print("same"); return
    json.dump(J, open("pub/sop.json", "w"), ensure_ascii=False, separators=(",", ":")); print(ev["t"], len(J["items"])); [print(" ", x["n"], "|", x["t"][:70], "|", x["img"][:60]) for x in J["items"][:20]]
main()
