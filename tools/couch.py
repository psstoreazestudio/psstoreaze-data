# 10.62 (his rule: a game two people can play on one screen ALWAYS gets the note on the poster): the full PS5 and PS4 couch co-op
# lists of Co-Optimus (local co-op for at least 2 players on one console) → pub/couch.json {at, n: [names]}. The app puts
# "2 NƏFƏR BİR EKRANDA" by itself for these; local versus games (fighting, sports) stay in the app's sure list.
import json, re, time, os, urllib.request, html
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36", "X-Requested-With": "XMLHttpRequest"}
names = set(); M = {}
for sysid in (30, 22):
    for pg in range(1, 200):
        q = "system=%d&couch=true&playerCount=2&countDirection=at%%20least&page=%d" % (sysid, pg)
        try:
            s = urllib.request.urlopen(urllib.request.Request("https://www.co-optimus.com/ajax/ajax_games.php?" + q, headers=dict(UA, Referer="https://www.co-optimus.com/games.php?" + q)), timeout=30).read().decode("utf-8", "ignore")
        except Exception as e:
            print("stop", sysid, pg, e); break
        got = []
        for m in re.finditer(r'<tr class="result_row"[^>]*>\s*<td><strong>(.*?)</strong>.*?</td>\s*<td>(\d+)</td>\s*<td>(\d+)</td>', s, re.S):
            n = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
            if not n: continue
            got.append(n); o, c = int(m.group(2)), int(m.group(3)); old = M.get(n, [0, 0]); M[n] = [max(old[0], o), max(old[1], c)]
        got = [g for g in got if g]
        if not got: break
        before = len(names); names.update(got)
        if len(names) == before and pg > 1: break
        time.sleep(0.6)
    print("system", sysid, "→", len(names))
if len(names) > 300:
    os.makedirs("pub", exist_ok=True); json.dump({"at": int(time.time() * 1000), "n": sorted(names), "m": M}, open("pub/couch.json", "w"), ensure_ascii=False, separators=(",", ":"))
