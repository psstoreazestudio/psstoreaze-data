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
# 25.12.2026: on 24.12 the workflow's own «pull --autostash» left conflict marks in this file, it could not be read and the whole memory began again from nothing
# («Ən ucuz qiyməti» and the golden light went from the site). Now a file that cannot be read is taken from the newest good commit, and a memory that shrank is never saved.
def good(t):
    try: d = json.loads(t); return d if isinstance(d.get('items'), dict) and len(d['items']) > 5000 else None
    except Exception: return None
def git(*a): return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True).stdout
def saved():
    git('fetch', '-q', '--deepen=60')   # a workflow has only the newest commit
    for h in git('log', '-8', '--format=%H', '--', 'pub/pricemin.json').split():
        d = good(git('show', h + ':pub/pricemin.json'))
        if d: return d
    return None
def load():
    try: d = good(open(P, encoding='utf-8').read())
    except Exception: d = None
    if d: return d
    print('pricemin: the file cannot be read, taking the last good one'); d = saved()
    if d: return d
    if '--seed' in sys.argv: return {'at': 0, 'since': today(), 'items': {}}
    print('pricemin: no good memory, nothing is changed'); sys.exit(0)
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

# 12.67 (his 24.12 pick «Rekord ucuz kartda işıq»): the site's own sale posts whose store price is at its lowest since we watch it → pub/lows.json (small: titles only). The same rule as the app's isRec.
try:
    import re
    dd = json.load(open(os.path.join(ROOT, 'pub', 'deals.json'))).get('items') or []; vt = json.load(open(os.path.join(ROOT, 'pub', 'vitrin.json'))).get('games') or []
    def days(a):
        a = int(a); import datetime as T
        return (T.date.today() - T.date(a // 10000, a // 100 % 100, a % 100)).days
    def rec(x):
        L = x.get('lo')
        if not isinstance(L, list) or len(L) < 5 or not L[4]: return False
        for r, i in (('tr', 0), ('ua', 2)):
            o = x.get(r)
            if isinstance(o, dict) and (o.get('p') or 0) > 0 and (L[i] or 0) > 0 and o['p'] <= L[i] + 0.01 and (L[i + 1] or 0) > L[4] and days(L[4]) >= 3: return True
        return False
    by = {x['id']: x for x in dd}; im = {}
    for x in dd:
        if x.get('img'): im.setdefault(x['img'].split('?')[0], x)
    out = []
    for g in vt:
        if g.get('arch'): continue
        m = re.search(r'[A-Z]{2}\d{4}-[A-Z0-9]+_00-[A-Z0-9]+', str(g.get('lgs') or '')); x = by.get(m.group(0)) if m else None
        if x is None: x = im.get(str(g.get('ps') or '').split('?')[0])
        # we watch the prices only since December, so most sales are at their lowest: the light goes only to the deepest cuts among them (at least -80 %), else every card would shine
        if x is not None and rec(x) and max([1 - o['p'] / o['b'] for o in (x.get('tr'), x.get('ua')) if isinstance(o, dict) and o.get('b') and o.get('p')] or [0]) >= 0.795: out.append(g.get('t'))
    json.dump({'at': int(time.time() * 1000), 't': sorted(set(t for t in out if t))}, open(os.path.join(ROOT, 'pub', 'lows.json'), 'w'), ensure_ascii=False, separators=(',', ':')); print('lows', len(out), 'of', len(vt))
except Exception as e: print('lows', e)
