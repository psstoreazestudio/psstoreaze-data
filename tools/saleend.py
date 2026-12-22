# 22.12.2026 (his pick 40): a sale ends at 03:59 Baku but the lists were read again only at 07:23. At 04:05 this looks whether any sale of
# yesterday's list ended in the last hours; if so → .saleend, and the workflow reads the deals list and the site's own prices at once.
import json, os, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def ended(now, back=6 * 3600e3):
    n = set()
    try:
        for i, x in json.load(open(os.path.join(ROOT, 'pub/pricecheck.json')))['items'].items():
            for r in ('tr', 'ua'):
                p = x.get(r)
                if p and p[3] and now - back < p[3] <= now: n.add(i)
    except Exception as e: print('pricecheck', e)
    try:
        for x in json.load(open(os.path.join(ROOT, 'pub/deals.json')))['items']:
            f = x.get('e') or x.get('endAt') or 0
            if isinstance(f, (int, float)) and now - back < f <= now: n.add(x['id'])
    except Exception as e: print('deals', e)
    try:
        for c in json.load(open(os.path.join(ROOT, 'pub/campaign.json')))['list']:
            if now - back < float(c.get('endAt') or 0) <= now: n.add('camp:' + str(c.get('id') or c.get('n')))
    except Exception as e: print('campaign', e)
    return n
if __name__ == '__main__':
    n = ended(time.time() * 1000); print('ended in the last hours:', len(n), list(n)[:5])
    if n: open(os.path.join(ROOT, '.saleend'), 'w').write(str(len(n)))
