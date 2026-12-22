"""22.12.2026 (his pick «Bir qayda, hər yerdə»): the SAME rule as the app's window.psRule — is this PS Store product the game of this post?
Any change here is made in the app (psRule) and in PriceBook.k too; tools/rule-cases.json holds the examples all of them must pass.
python3 tools/rule.py  → runs the examples."""
import json, os, re, unicodedata
_I = re.I
def key(t):
    t = unicodedata.normalize('NFD', str(t or '').lower()); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    t = ' ' + re.sub(r'[^a-z0-9]+', ' ', t) + ' '
    for a, b in ((' iii ', ' 3 '), (' ii ', ' 2 '), (' iv ', ' 4 ')): t = t.replace(a, b)
    return re.sub(r' +', ' ', t).strip()
def name(t):
    t = re.sub(r'[™®©]', '', str(t or '')); t = re.sub(r'\bcall of duty\b', 'cod', t, flags=_I); t = re.sub(r'\bgrand theft auto\b', 'gta', t, flags=_I).replace('&', ' and ')
    for p in (r'\(?\s*\bPS\s?[45]\b\s*(?:&|and|və|та|и|/|\+|,)\s*(?:and\s+)?PS\s?[45]\b\s*\)?', r'\b(?:for|для)\s+PS[45]\b', r'\bPS[45]\b(?:\s+version)?', r'\bplaystation\s?[45]\b(?:\s+version)?',
              r'\bcross[- ]gen(?:eration)?\b(?:\s+(?:bundle|edition|version))?', r'\bstandard\b(?:\s+edition)?'): t = re.sub(p, ' ', t, flags=_I)
    k = key(t).replace(' v ', ' 5 '); k = re.sub(r'^(.*) v$', r'\1 5', k); return re.sub(r' for$', '', k)
def plat(pf, t=''):
    p = [str(x).lower() for x in (pf if isinstance(pf, list) else [])]; a, b = 'ps4' in p, 'ps5' in p
    return '4' if re.search(r'\sPS4\s*$', str(t or '').strip(), _I) or (a and not b) else '5' if b and not a else '45'
def match(post, item):
    """post {t, n, pf} · item {n, pf} of the store"""
    p, x = plat(post.get('pf'), post.get('t')), plat(item.get('pf'))
    if x == '4' and p == '5' or x == '5' and p == '4' or x == '45' and re.search(r'\sPS4\s*$', str(post.get('t') or '').strip(), _I): return False
    k = name(item.get('n')); return bool(k) and k in (name(post.get('t')), name(post.get('n')))
if __name__ == '__main__':
    C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rule-cases.json'))); bad = [c for c in C if match(c[0], c[1]) != c[2]]
    for c in bad: print('WRONG', c)
    print(len(C), 'examples,', len(bad), 'wrong'); raise SystemExit(1 if bad else 0)
