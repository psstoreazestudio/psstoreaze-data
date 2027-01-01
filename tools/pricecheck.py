# 11.99.17 (his picks 4 + 5): every night (04:35 Baku, after Sony's 03:59 campaign end) each game on the site is read from its own
# PlayStation Store pages (tools/psx.py — also games the store lists miss, and the Ukrainian store's own numbers):
#   pub/pricecheck.json  {"at": ms, "n": count, "items": {pid: {"t", "tr": [base, price, disc%, endAt] | 0, "ua": [...] | 0, "uaid", "cid"}}}
#   → the app's «Endirimi bitən postlar» has the full prices ready in the morning, «Qiymət yoxlanışı» sees every post (loss / too high / low),
#   and a full price that moved (or a game the store took away) goes to pub/changes.json — the Pro notification he already gets.
import json, os, re, sys, time, datetime
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import psx
R = re.compile(r'(?:EP|UP|HP|JP|EB|UB|HB|JB)\d{4}-[A-Z]{4}\d{5}_00-[A-Z0-9]{16}')
def load(p, d):
    try: return json.load(open(os.path.join(ROOT, p)))
    except Exception: return d
V, S = load('pub/vitrin.json', {}), load('pub/site.json', {})
posts = {}
for g in (V.get('games') or []) + [i for x in (S.get('secs') or []) if x.get('k') != 'rev' for i in (x.get('items') or [])] + [i for L in (S.get('extra') or {}).values() if isinstance(L, list) for i in L if isinstance(i, dict)]:
    m = R.search(str(g.get('pid') or g.get('lgs') or ''))
    if m: posts.setdefault(m.group(0), g.get('t') or g.get('n') or '')
print('site games with a store number:', len(posts))
# 12.23.1 (his 18.12 00:27 «bunları niyə zərər göstərir»): a post can carry the store number of the game's other edition (FOR HONOR
# Ultimate with the Standard one's number, Detroit with another SKU): its price then looked like a loss. When the store's sale list has
# the post's exact name under the same game (same CUSA), that number is read instead; the answer stays under the post's own number.
def nk(t): return re.sub(r'[^a-z0-9]+', ' ', re.sub(r'\b(ps4|ps5|playstation)\b', ' ', str(t or '').lower().replace('™', '').replace('®', ''))).strip()
ALT, D = {}, load('pub/deals.json', {})
BYN = {}
for x in (D.get('items') or []):
    for nm in (x.get('n'), x.get('ntr'), x.get('nua')):
        if nm: BYN.setdefault(nk(nm), []).append(x.get('id') or '')
for pid, t in posts.items():
    root = pid.split('_00-')[0]
    for cand in BYN.get(nk(t), []):
        if cand and cand != pid and cand.split('_00-')[0] == root: ALT[pid] = cand; break
# 29.12 (his «şübhəli qiymətlər var»): HALLOWEEN - DIGITAL DELUXE EDITION carried the number of «Halloween Bundle», another publisher's product;
# when the number's own name in the sale list is a different one and exactly one product has the post's exact name, that one is read
OWN = {x.get('id'): {nk(x.get(k)) for k in ('n', 'ntr', 'nua') if x.get(k)} for x in (D.get('items') or [])}
for pid, t in posts.items():
    c = [i for i in dict.fromkeys(BYN.get(nk(t), [])) if i]
    if pid not in ALT and pid in OWN and nk(t) not in OWN[pid] and len(c) == 1: ALT[pid] = c[0]; print('another product:', t, pid, '->', c[0])
print('posts read under their exact edition:', len(ALT))
def one(pid):
    try: return pid, psx.lookup(ALT.get(pid, pid))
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
    it['rid'] = ALT.get(pid, pid)  # 12.23.3: which store number was read — another edition read is not a price change
    items[pid] = it; was = old.get(pid)
    if not was or was.get('rid', pid) != it['rid']: continue
    if not it['tr'] and not it['ua'] and (was.get('tr') or was.get('ua')):
        ch.append({'t': posts[pid], 'r': 'tr' if was.get('tr') else 'ua', 'k': 'gone', 'old': (was.get('tr') or was.get('ua'))[0], 'new': 0, 'at': now, 'day': day}); continue
    for r in ('tr', 'ua'):
        a, b = was.get(r), it[r]
        # 12.31.4 (his 19.12 09:01: RE Remake Trilogy «qiymət qalxdı» while its sale goes on): the store sometimes answers a game on
        # sale with only the sale price (base = price, no discount, no end) — that is a misread, not a new full price:
        # the night it happens the old row stays; the night after, coming back to the real full price is not a change either
        same = lambda x, y: abs(x - y) < 0.01
        flat = lambda x: x and same(x[0], x[1]) and not x[2]
        live = lambda x: x and x[2] and (not x[3] or x[3] > now)
        if a and b and flat(b) and live(a) and same(b[1], a[1]): it[r] = a; continue
        if a and b and flat(a) and live(b) and same(a[1], b[1]): continue
        if a and b and abs(a[0] - b[0]) >= 0.01: ch.append({'t': posts[pid], 'r': r, 'k': 'baseup' if b[0] > a[0] else 'basedown', 'old': a[0], 'new': b[0], 'at': now, 'day': day})
json.dump({'at': now, 'n': len(items), 'items': items}, open(os.path.join(ROOT, 'pub/pricecheck.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
if ch:
    C = load('pub/changes.json', {'items': []}); keep = [c for c in C.get('items', []) if now - c.get('at', 0) < 7 * 864e5]
    C['items'] = ch + keep; C['at'] = now; json.dump(C, open(os.path.join(ROOT, 'pub/changes.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('checked', len(items), 'changes', len(ch))
