# temporary: find the PS Store web app's persisted GraphQL queries (names + hashes) — removed after
import urllib.request, re, json
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "tr-TR"}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf-8", "ignore")
h = get("https://store.playstation.com/tr-tr/pages/deals")
src = sorted(set(re.findall(r'<script[^>]+src="([^"]+\.js)"', h)))
print("scripts", len(src))
seen = set()
for s in src:
    u = s if s.startswith("http") else "https://store.playstation.com" + s
    try: js = get(u)
    except Exception as e: print("ERR", u, e); continue
    for m in re.finditer(r'([A-Za-z]{6,60})["\']?\s*[:,]\s*\{?[^{}]{0,120}?sha256Hash["\']?\s*:\s*["\']([0-9a-f]{64})', js):
        k = (m.group(1), m.group(2))
        if k not in seen: seen.add(k); print("Q", m.group(1), m.group(2))
    for m in re.finditer(r'"([0-9a-f]{64})"', js):
        ctx = js[max(0, m.start() - 160): m.start()]
        n = re.findall(r'([a-z][A-Za-z]{5,50}(?:Retrieve|Query|ByAlias|Page|Strand|Grid|View)[A-Za-z]*)', ctx)
        if n and (n[-1], m.group(1)) not in seen: seen.add((n[-1], m.group(1))); print("H", n[-1], m.group(1))
print("done", len(seen))
