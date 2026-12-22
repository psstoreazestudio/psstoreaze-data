# 22.12.2026 (his pick 31 «Bir oyunun qiymət tarixçəsi»): what each game cost on the site and who changed it → pub/phist.json
#   {"at", "h": {key: {"t": title, "l": [[at, tr, ua, tr-plus, ua-plus, sale end, who, where], …]}}}   oldest first, the last 40 kept
# who: s = his own app, a = the app's automatic rule, c = Claude, b = the server;  where: v = Endirim, else the section's id;  a row with "x" at the
# end = the post left that place. Runs after every write of the site's two files (BEFORE = the commit before the push).
#   python3 tools/phist.py            python3 tools/phist.py --seed   (reads the whole git history once)
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import guard
ROOT = os.environ.get('PH_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
P = 'pub/phist.json'; F = ('pub/vitrin.json', 'pub/site.json')
z = lambda v: re.sub(r'[^\d.]', '', str(v if v is not None else '').replace(',', '.')).rstrip('.')
def prices(V, S):
    out = {}
    def add(g, w, to=''):
        if not isinstance(g, dict): return
        k = guard.key({'t': g.get('t') or g.get('n')}); tr, ua = z(g.get('tr')), z(g.get('ua'))
        if not k or not (tr or ua) or g.get('svc') or str(g.get('k') or '').startswith('cur:'): return
        out.setdefault(k + '|' + w, (g.get('t') or g.get('n'), [tr, ua, z(g.get('trp')), z(g.get('uap')), g.get('pe') or g.get('to') or to]))
    for g in (V or {}).get('games') or []: add(g, 'v', (V or {}).get('to') or '')
    for x in (S or {}).get('secs') or []:
        if x.get('k') not in ('rev', 'ask'):
            for g in x.get('items') or []: add(g, str(x.get('id')))
    for g in ((S or {}).get('extra') or {}).get('games') or []: add(g, 'v')
    return out
def who(name, mail, msg):
    if re.search(r'claude|anthropic', name + ' ' + mail, re.I): return 'c'
    if re.search(r'bot\b', name, re.I): return 'b'
    return 'a' if re.search(r'avtomatik|gözətçi', msg, re.I) else 's'
def step(H, a, b, at, w):
    n = 0
    for k in set(a) | set(b):
        o, x = a.get(k), b.get(k)
        if o and x and o[1] == x[1]: continue
        key, sec = k.rsplit('|', 1); h = H.setdefault(key, {'t': (x or o)[0], 'l': []}); h['t'] = (x or o)[0]
        if x: row = [at] + x[1] + [w, sec]
        else: row = [at] + o[1] + [w, sec, 'x']
        if h['l'] and h['l'][-1][1:6] == row[1:6] and h['l'][-1][7:] == row[7:]: continue
        h['l'].append(row); h['l'] = h['l'][-40:]; n += 1
    return n
def commits(rng):
    o = subprocess.run(['git', 'log', '--reverse', '--first-parent', '--format=%H%x1f%an%x1f%ae%x1f%ct%x1f%s'] + rng + ['--'] + list(F), capture_output=True, text=True).stdout
    return [l.split('\x1f') for l in o.split('\n') if l]
def run(rng, H):
    last = None; n = 0
    for sha, an, ae, ct, msg in commits(rng):
        a = last if last is not None else prices(guard.show(sha + '~1', F[0]), guard.show(sha + '~1', F[1])); V, S = guard.show(sha, F[0]), guard.show(sha, F[1])
        if V is None and S is None: continue
        b = prices(V, S)
        if len(b) < 0.3 * len(a) and len(a) > 50: continue   # a broken write (21.12): the guard put the games back — not a price story
        n += step(H, a, b, int(ct) * 1000, who(an, ae, msg)); last = b
    return n
def main():
    try: J = json.load(open(P))
    except Exception: J = {'h': {}}
    seed = '--seed' in sys.argv; H = {} if seed else J['h']; before = os.environ.get('BEFORE', '')
    n = run(['origin/main'] if seed else [(before + '..HEAD') if before and set(before) != {'0'} else 'HEAD~1..HEAD'], H)
    if n or seed: json.dump({'at': int(time.time() * 1000), 'h': H}, open(os.environ.get('PH_OUT') or P, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('price history: games', len(H), 'new rows', n)
if __name__ == '__main__': main()
