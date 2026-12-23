# 12.65 (his 23.12 pick 6 «Satmadığın valyutalar»): well-known games whose currency the TR / UKR store sells, with every pack's price there → pub/curnew.json
# The app leaves out the games he already sells (site.json a-cur) and opens its own currency poster for the one he picks. Nothing goes to the site by itself.
import json, os, re, time
from psx import get, LOC
from curwatch import packs, amount
G = ['Roblox', 'Apex Legends PS5', 'Rocket League', 'Overwatch', 'NBA 2K27', 'Genshin Impact', 'Honkai: Star Rail', 'Zenless Zone Zero', 'Wuthering Waves', 'Marvel Rivals', 'Destiny 2', 'Warframe', 'Diablo IV - Standard Edition', 'World of Tanks Modern Armor', 'War Thunder', 'Dead by Daylight', 'Tom Clancy’s Rainbow Six', 'Red Dead Online', 'Brawlhalla', 'THE FINALS', 'Throne and Liberty', 'Delta Force', 'NHL 27 Standard', 'UFC 6', 'WORLD OF WARSHIPS: LEGENDS', 'Street Fighter 6', 'TEKKEN 8', 'Fall Guys', 'Sea of Thieves', 'ARC Raiders', 'Where Winds Meet', 'Infinity Nikki', 'SMITE 2', 'NARAKA: BLADEPOINT', 'Black Desert', 'Once Human', 'skate.', 'The First Descendant', 'Asphalt Legends', 'Rust Console Edition', 'Madden NFL 27', 'Gran Turismo 7', 'Forza Horizon 6', 'NFL 2K', 'Undisputed', 'Trove', 'Enlisted', 'Crossout', 'DC Universe Online', 'The Elder Scrolls Online', 'Fallout 76', 'Battlefield 6']
cl = lambda s: re.sub(r'\s+', ' ', re.sub(r'[™®©]', '', s or '').replace('’', "'")).strip().lower()
def main():
    cat = json.load(open('pub/catalog.json'))['items']; out = []; old = {}
    try: old = {x['id']: x for x in json.load(open('pub/curnew.json'))['L']}
    except Exception: pass
    for q in G:
        k = cl(q); L = [x for x in cat if cl(x[0]).startswith(k) and x[3]]
        if not L: print('--', q, 'not in the catalog'); continue
        L.sort(key=lambda x: (cl(x[0]) != k, '5' not in str(x[2]), len(x[0]))); x = L[0]; o = {'id': x[3], 'n': re.sub(r'[™®©]', '', x[0]).strip(), 'img': x[1]}
        for r in ('tr', 'ua'):
            h = get('https://store.playstation.com/%s/product/%s' % (LOC[r], x[3]), 2); time.sleep(.5)
            if h is None and x[3] in old: o[r] = old[x[3]].get(r) or []; continue   # the store did not answer: the last known packs stay
            P = {}
            for i, n, b, d, img in packs(h): 
                a = amount(n)
                if a and (a not in P or d < P[a]['p']): P[a] = {'id': i, 'n': n, 'a': a, 'b': b, 'p': d, 'img': img}
            o[r] = [P[a] for a in sorted(P)]
        print(q, '→', o['n'], len(o['tr']), len(o['ua']), [p['n'] for p in o['tr']][:4])
        if o['tr'] or o['ua']: out.append(o)
    if len(out) < 3 and old: print('almost nothing was read, the old list stays'); return
    json.dump({'at': int(time.time() * 1000), 'L': out}, open('pub/curnew.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('written', len(out))
if __name__ == '__main__': main()
