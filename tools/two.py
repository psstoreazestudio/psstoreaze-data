# 22.12.2026 (his pick 95 «Qiyməti iki yoldan yoxla»): the same game's price read two ways — the store's sale LIST (deals.json) and the game's
# own PAGE (pricecheck.json, every night). All site games are compared; the ones that differ are read once more from the page now, and
# only what still differs is reported → pub/pricetwo.json {"at", "n", "bad": [{"t", "pid", "r", "list", "page"}]} + a morning note.
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import psx
def near(a, b): return abs(a - b) <= max(0.02 * max(a, b), 0.6)
def pairs(P, D, now):
    out = []
    for pid, it in P.items():
        d = D.get(it.get('rid') or pid)
        if not d or d.get('ps'): continue
        for r in ('tr', 'ua'):
            a, b = d.get(r) or {}, it.get(r) or 0
            if not b or not a.get('p') or (r == 'ua' and it.get('uaid')): continue
            if b[3] and b[3] < now: continue                       # that sale has ended since the night check
            if not near(a['p'], b[1]): out.append({'t': it['t'], 'pid': it.get('rid') or pid, 'r': r, 'list': a['p'], 'page': b[1]})
    return out
def main(read=psx.lookup):
    PC = json.load(open('pub/pricecheck.json')); DJ = json.load(open('pub/deals.json')); now = time.time() * 1000
    if now - PC.get('at', 0) > 40 * 36e5 or now - DJ.get('at', 0) > 20 * 36e5: print('one of the two is old — not compared'); return
    D = {x['id']: x for x in DJ['items']}; P = PC['items']; n = sum(1 for k, v in P.items() if (v.get('rid') or k) in D); C = pairs(P, D, now); print('compared', n, 'differ', len(C))
    bad, seen = [], {}
    for x in C[:50]:
        if x['pid'] not in seen: seen[x['pid']] = read(x['pid']); time.sleep(0.8 if read is psx.lookup else 0)
        o = (seen[x['pid']] or {}).get(x['r'])
        if o and o.get('p') and not near(o['p'], x['list']) and not (o.get('plus') and near(o['plus']['p'], x['list'])):  # a PS Plus-only price is the same price, not a fault
             x['page'] = o['p']; bad.append(x)
    json.dump({'at': int(now), 'n': n, 'bad': bad}, open('pub/pricetwo.json', 'w'), ensure_ascii=False)
    print('still differ', len(bad), bad[:5])
if __name__ == '__main__': main()
