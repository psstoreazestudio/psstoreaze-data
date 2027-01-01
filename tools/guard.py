# 22.12.2026 (his pick 88 «Sayt gözətçisi»; 21.12 13:31 and 16:19: a send left 1 and then 58 games of 440): after every write of the
# site's list this looks at what was there before. Posts that vanished although their sale still runs and nobody deleted them → they go
# back at once (the new ones stay), and the app gets a note. A delete he makes himself (its commit says so) is never undone.
#   python3 tools/guard.py            (GitHub: the pushed range is in BEFORE)      python3 tools/guard.py --test A B   (only prints)
import json, os, re, subprocess, sys, time, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import alerts
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
# the app's own words for a wanted removal (commitMany.KEEP_OK) and the restores
OK = re.compile(r'avtomatik qayda|silindi|arxiv|geri qaytar|→|Oyunlar-a|Oyunlar /|dəyişiklik|redaktə|çıxdı|köhnə|təkrar|bağlı|yoxlama|bərpa|restore|sıra|gözətçi', re.I)
def show(rev, p):
    r = subprocess.run(['git', 'show', rev + ':' + p], capture_output=True)
    if r.returncode: return None
    try: return json.loads(r.stdout)
    except Exception: return None
def key(g):
    t = unicodedata.normalize('NFD', str(g.get('t') or g.get('n') or '')); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn').lower()
    return re.sub(r'[^a-z0-9а-яё]+', ' ', re.sub(r'[™®©]', '', t)).strip()
def over(to):  # a sale on D ends 03:59 Baku of D
    m = re.match(r'^(\d\d)\.(\d\d)\.(\d{4})$', str(to or ''))
    if not m: return False
    import calendar
    return calendar.timegm((int(m[3]), int(m[2]), int(m[1]), 0, 0, 0)) - 1 < time.time()
def pid(g):
    m = re.search(r'(?:EP|UP|HP|JP|EB|UB|HB|JB)\d{4}-([A-Z]{4}\d{5}_00-[A-Z0-9]{16})', str(g.get('pid') or g.get('lgs') or '')); return m and m.group(1)
def lost(a, b, to=''):
    K = set(key(x) for x in b); I = set(filter(None, (pid(x) for x in b)))
    return [x for x in a if key(x) and key(x) not in K and not (pid(x) and pid(x) in I) and not over(x.get('pe') or x.get('to') or to)]
def look(old, new, msg):
    """→ (games to put back, services to put back, why)"""
    if not old: return [], [], ''
    A, B = old.get('games') or [], (new or {}).get('games') or []; sA, sB = old.get('svc') or [], (new or {}).get('svc') or []
    if new is None: return A, sA, 'siyahı oxunmur'
    L = lost(A, B, old.get('to') or ''); ks = lambda x: str(x.get('id') or '') + '|' + str(x.get('r') or '') + '|' + key(x); SB = set(map(ks, sB)); LS = [x for x in sA if ks(x) not in SB]
    if OK.search(msg or ''): return [], [], ''
    return (L, LS, 'itdi') if (len(L) >= 5 and len(L) >= 0.05 * max(1, len(A))) or len(L) >= 15 or (len(sA) >= 2 and not sB) else ([], [], '')
def main():
    if '--test' in sys.argv:
        a, b = sys.argv[-2:]; m = subprocess.run(['git', 'log', '-1', '--format=%s', b], capture_output=True, text=True).stdout.strip()
        L, S, w = look(show(a, 'pub/vitrin.json'), show(b, 'pub/vitrin.json'), m); print(b, '|', m[:60], '→', len(L), 'games,', len(S), 'services', w); return
    before = os.environ.get('BEFORE', ''); revs = subprocess.run(['git', 'rev-list', '--reverse', (before + '..HEAD') if before and set(before) != {'0'} else 'HEAD~1..HEAD', '--', 'pub/vitrin.json'], capture_output=True, text=True).stdout.split()
    back, svc = {}, {}
    for r in revs:
        m = subprocess.run(['git', 'log', '-1', '--format=%s', r], capture_output=True, text=True).stdout.strip()
        L, S, w = look(show(r + '~1', 'pub/vitrin.json'), show(r, 'pub/vitrin.json'), m); print(r[:7], m[:70], len(L), len(S), w)
        for x in L: back[key(x)] = x
        for x in S: svc[str(x.get('id')) + str(x.get('r')) + key(x)] = x
    if not back and not svc: return
    cur = None
    try: cur = json.load(open('pub/vitrin.json'))
    except Exception: cur = show(revs[0] + '~1', 'pub/vitrin.json')
    G = cur.get('games') or []; add = lost(list(back.values()), G); have = set(str(x.get('id')) + str(x.get('r')) + key(x) for x in cur.get('svc') or []); addS = [x for k, x in svc.items() if k not in have]
    cur['games'] = G + add; cur['svc'] = (cur.get('svc') or []) + addS
    if not add and not addS: return
    json.dump(cur, open('pub/vitrin.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    alerts.put('guard', 'Sayt gözətçisi: %d oyun geri qaytarıldı' % len(add), ('Son göndərişdə itmişdi' + (', %d xidmət də' % len(addS) if addS else '') + '. Yeni oyunların yerindədir, saytda indi %d oyun var.' % len(cur['games'])), 'site', 2)
    open('.guard', 'w').write('vitrin: gözətçi — %d oyun, %d xidmət geri qaytarıldı' % (len(add), len(addS)))
if __name__ == '__main__': main()
