# temporary: dump the PS Store web app's GraphQL query texts (getExperience / getView / categoryStrandRetrieve) — removed after
import urllib.request, re, json, hashlib
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept-Language": "tr-TR"}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf-8", "ignore")
h = get("https://store.playstation.com/tr-tr/pages/deals")
src = sorted(set(re.findall(r'<script[^>]+src="([^"]+\.js)"', h)))
for s in src:
    u = s if s.startswith("http") else "https://store.playstation.com" + s
    if "_app" not in u and "/890-" not in u: continue
    js = get(u)
    for name in ("getExperience", "getView", "categoryStrandRetrieve", "getExperienceId", "getDefaultView"):
        for m in re.finditer(r'(query|fragment) ' + name + r'\b', js):
            st = m.start(); print("=====", name, u[-40:]); print(js[max(0, st - 300): st + 2500].replace("\\n", "\n")); break
