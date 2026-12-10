# 11.79 (his report 10.12 20:55: "The Game Awards endirimi gəlib, tətbiqdə bildiriş gəlmədi"): the full deals list (deals.yml, ~27 min)
# runs only 3 times a day and GitHub often starts it hours late. This light check runs every hour: one request per store for the
# size of PS Store's "all deals" list; when it grew or shrank by 15+ since the last look, a new sale started (or one ended) →
# the deals list is read right away (deals.yml, which then starts campaign.yml), so the app hears about it within the hour.
import json, os, sys, time, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deals import page
P = "pub/salewatch.json"
old = json.load(open(P)) if os.path.exists(P) else {}
now = {}
for loc in ("en-tr", "uk-ua"):
    g = page(loc, 0); now[loc] = int(((g or {}).get("pageInfo") or {}).get("totalCount") or 0)
print("now", now, "was", old)
if not all(now.values()): raise SystemExit("store did not answer")
moved = any(abs(now[k] - int(old.get(k) or 0)) >= 15 for k in now)
out = os.environ.get("GITHUB_OUTPUT")
if out: open(out, "a").write("run=%s\n" % ("1" if moved and old else "0"))
if moved or not old:
    now["at"] = int(time.time() * 1000); json.dump(now, open(P, "w"), separators=(",", ":")); print("changed" if old else "first look")
