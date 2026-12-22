# 22.12.2026 (his picks 88, 26, 95, 98 …): pub/alerts.json — what the watchers on GitHub noticed. The Pro app reads it every few minutes and
# shows each new one once (id + at); the app's Problemlər lists the open ones.  {"at": ms, "items": [{"id", "at", "t", "b", "go", "lvl"}]}
import json, os, time
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pub/alerts.json')
def load():
    try: j = json.load(open(P)); return j if isinstance(j.get('items'), list) else {'at': 0, 'items': []}
    except Exception: return {'at': 0, 'items': []}
def save(j):
    j['items'] = [x for x in j['items'] if time.time() * 1000 - x['at'] < 14 * 864e5][-40:]; j['at'] = int(time.time() * 1000)
    json.dump(j, open(P, 'w'), ensure_ascii=False, indent=0)
# 22.12.2026 (his pick 70 «Səhvdir»): a note he called wrong does not come again — pub/skip.json {"items": [{"k", "t", "b", "at", "why"}]}, written by his
# app; k = the note's words without numbers, so the same case with another count is the same case
import re
def nkey(t): return re.sub(r'\s+', ' ', re.sub(r'[\d.,:]+', '', str(t or '').lower().replace('⚠️', ''))).strip()[:160]
def skips():
    try: return {x.get('k') for x in json.load(open(os.path.join(os.path.dirname(P), 'skip.json')))['items']}
    except Exception: return set()
# the same open alert with the same words is not repeated; new words = a new note
def put(id, t, b='', go='health', lvl=1):
    if nkey(t + ' ' + b) in skips(): print('skipped (he said it is wrong):', t); return False
    j = load(); o = next((x for x in j['items'] if x['id'] == id and not x.get('done')), None)
    if o and o['t'] == t and o['b'] == b: return False
    j['items'] = [x for x in j['items'] if x['id'] != id]; j['items'].append({'id': id, 'at': int(time.time() * 1000), 't': t, 'b': b, 'go': go, 'lvl': lvl}); save(j); print('ALERT', t, '|', b); return True
def done(id):
    j = load(); ch = False
    for x in j['items']:
        if x['id'] == id and not x.get('done'): x['done'] = int(time.time() * 1000); ch = True
    if ch: save(j); print('cleared', id)
    return ch
