# 11.99.17 (his picks 4 + 5): every night (04:35 Baku, after Sony's 03:59 campaign end) each game on the site is read from its own
# PlayStation Store pages (tools/psx.py — also games the store lists miss, and the Ukrainian store's own numbers):
#   pub/pricecheck.json  {"at": ms, "n": count, "items": {pid: {"t", "tr": [base, price, disc%, endAt] | 0, "ua": [...] | 0, "uaid", "cid"}}}
#   → the app's «Endirimi bitən postlar» has the full prices ready in the morning, «Qiymət yoxlanışı» sees every post (loss / too high / low),
#   and a full price that moved (or a game the store took away) goes to pub/changes.json — the Pro notification he already gets.
import json, os, re, sys, time, datetime
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import psx
R = re.compile(r'(?:EP|UP|HP|JP)\d{4}-[A-Z]{4}\d{5}_00-[A-Z0-9]{16}')
def load(p, d):
    try: return json.load(open(os.path.join(ROOT, p)))
    except Exception: return d
V, S = load('pub/vitrin.json', {}), load('pub/site.json', {})
posts = {}
for g in (V.get('games') or []) + [i for x in (S.get('secs') or []) if x.get('k') != 'rev' for i in (x.get('items') or [])] + [i for L in (S.get('extra') or {}).values() if isinstance(L, list) for i in L if isinstance(i, dict)]:
    m = R.search(str(g.get('pid') or g.get('lgs') or ''))
    if m: posts.setdefault(m.group(0), g.get('t') or g.get('n') or '')
print('site games with a store number:', len(posts))
def one(pid):
    try: return pid, psx.lookup(pid)
    except Exception as e: return pid, {'answered': False}
def slow(pid):
    time.sleep(0.6); return one(pid)
with ThreadPoolExecutor(3) as ex: res = dict(ex.map(slow, posts))
# the ones the store did not answer get one more, slower try after a pause
miss = [p for p, o in res.items() if not o.get('answered')]
if miss:
    print('not answered on the first pass:', len(miss)); time.sleep(60)
    for pid in miss: time.sleep(2); res[pid] = one(pid)[1]
ans = [p for p, o in res.items() if o.get('answered')]
print('answered', len(ans), '/', len(res))
if len(res) and len(ans) < len(res) * 0.6: raise SystemExit('the store answered too few — keeping the old check')
row = lambda o: [o['b'], o['p'], o.get('d') or 0, o.get('endAt') or 0] if o else 0
old = load('pub/pricecheck.json', {}).get('items') or {}
items, ch = {}, []
day = (datetime.datetime.utcnow() + datetime.timedelta(hours=4)).strftime('%d.%m.%Y'); now = int(time.time() * 1000)
for pid, o in res.items():
    if not o.get('answered'):
        if pid in old: items[pid] = old[pid]          # not answered tonight: yesterday's stays
        continue
    it = {'t': posts[pid], 'tr': row(o['tr']), 'ua': row(o['ua']), 'cid': o.get('cid') or ''}
    if o['ua'] and o['ua'].get('id') and o['ua']['id'] != pid: it['uaid'] = o['ua']['id']
    items[pid] = it; was = old.get(pid)
    if not was: continue
    if not it['tr'] and not it['ua'] and (was.get('tr') or was.get('ua')):
        ch.append({'t': posts[pid], 'r': 'tr' if was.get('tr') else 'ua', 'k': 'gone', 'old': (was.get('tr') or was.get('ua'))[0], 'new': 0, 'at': now, 'day': day}); continue
    for r in ('tr', 'ua'):
        a, b = was.get(r), it[r]
        if a and b and abs(a[0] - b[0]) >= 0.01: ch.append({'t': posts[pid], 'r': r, 'k': 'baseup' if b[0] > a[0] else 'basedown', 'old': a[0], 'new': b[0], 'at': now, 'day': day})
json.dump({'at': now, 'n': len(items), 'items': items}, open(os.path.join(ROOT, 'pub/pricecheck.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
if ch:
    C = load('pub/changes.json', {'items': []}); keep = [c for c in C.get('items', []) if now - c.get('at', 0) < 7 * 864e5]
    C['items'] = ch + keep; C['at'] = now; json.dump(C, open(os.path.join(ROOT, 'pub/changes.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('checked', len(items), 'changes', len(ch))
