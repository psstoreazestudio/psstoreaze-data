# 11.77 (his pick 2 "Ən ucuz qiymət yaddaşı"): the lowest price ever seen for every game / edition / bundle, per store, with the day it
# was first seen → pub/pricemin.json {at, since, items: {id: [trMin, trDay, uaMin, uaDay, firstDay]}} (days as YYYYMMDD numbers).
# Sources each run: pub/deals.json (sale prices) and pub/store/{game,edition,bundle}.json (today's price). Run by deals.yml after deals.py.
# Seed once with --seed: walks the git history of pub/deals.json so the memory starts with what was already seen.
import json, os, sys, time, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'pub', 'pricemin.json')
def today(ms=None):
    t = time.gmtime(((ms / 1000) if ms else time.time()) + 4 * 3600)
    return t.tm_year * 10000 + t.tm_mon * 100 + t.tm_mday
def load():
    try: return json.load(open(P))
    except Exception: return {'at': 0, 'since': today(), 'items': {}}
def feed(M, pid, r, price, day):
    if not pid or not (price and price > 0): return
    rec = M.setdefault(pid, [0, 0, 0, 0, day])
    i = 0 if r == 'tr' else 2
    if rec[i] == 0 or price < rec[i] - 0.004: rec[i], rec[i + 1] = round(price, 2), day
    if day < rec[4]: rec[4] = day
def from_deals(M, d, day):
    for x in d.get('items') or []:
        for r in ('tr', 'ua'):
            o = x.get(r)
            if isinstance(o, dict): feed(M, x.get('id'), r, o.get('p'), day)
def from_store(M, day):
    for k in ('game', 'edition', 'bundle'):
        try: d = json.load(open(os.path.join(ROOT, 'pub', 'store', k + '.json')))
        except Exception: continue
        for it in d.get('items') or []:
            try:
                if isinstance(it[5], list) and it[5][1] > 0: feed(M, it[0], 'tr', it[5][1], day)
                if isinstance(it[6], list) and it[6][1] > 0: feed(M, it[0], 'ua', it[6][1], day)
            except Exception: pass
D = load(); M = D['items']
if '--seed' in sys.argv:
    revs = subprocess.run(['git', 'log', '--reverse', '--format=%H %ct', '--', 'pub/deals.json'], cwd=ROOT, capture_output=True, text=True).stdout.split('\n')
    for ln in revs:
        if not ln.strip(): continue
        h, ct = ln.split()
        try: d = json.loads(subprocess.run(['git', 'show', h + ':pub/deals.json'], cwd=ROOT, capture_output=True, text=True).stdout)
        except Exception: continue
        dd = today(int(ct) * 1000); from_deals(M, d, dd); D['since'] = min(D.get('since') or dd, dd)
try: from_deals(M, json.load(open(os.path.join(ROOT, 'pub', 'deals.json'))), today())
except Exception as e: print('deals', e)
from_store(M, today())
# the app reads only pub/deals.json, so each sale game carries its memory (lo = [trMin, trDay, uaMin, uaDay, firstDay]) and its genres (g)
try:
    dp = os.path.join(ROOT, 'pub', 'deals.json'); dd = json.load(open(dp))
    try: GG = json.load(open(os.path.join(ROOT, 'pub', 'genres.json'))).get('g') or {}
    except Exception: GG = {}
    for x in dd.get('items') or []:
        r = M.get(x.get('id'))
        if r: x['lo'] = r
        if GG.get(x.get('id')): x['g'] = GG[x['id']]
    dd['lo0'] = D.get('since')
    json.dump(dd, open(dp, 'w'), ensure_ascii=False, separators=(',', ':'))
except Exception as e: print('annotate', e)
D['at'] = int(time.time() * 1000)
json.dump(D, open(P, 'w'), ensure_ascii=False, separators=(',', ':'))
print('pricemin', len(M), 'items, since', D.get('since'))
