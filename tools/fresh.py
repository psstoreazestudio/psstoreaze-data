# 22.12.2026 (his pick 98 «PS Store oxunmur»): the lists the app and the site live on must keep coming. Too old, unreadable or suddenly
# much shorter → a note at once, instead of silently showing yesterday's prices; it clears itself when the list is back.
import json, os, sys, time, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import alerts
L = [('deals', 'pub/deals.json', 'items', 15, 'Endirim siyahısı'), ('storecamp', 'pub/storecamp.json', 'list', 34, 'Kampaniyalar'), ('newgames', 'pub/newgames.json', 'items', 20, 'Ön sifariş və yeni oyunlar'),
     ('subs', 'pub/subs.json', None, 20, 'PS Plus və EA Play qiymətləri'), ('pricecheck', 'pub/pricecheck.json', 'items', 40, 'Saytdakı oyunların gecə yoxlanışı')]
def main():
    for id, p, k, hours, az in L:
        why = ''
        try: j = json.load(open(p))
        except Exception: j = None; why = 'fayl oxunmur'
        if j:
            age = (time.time() * 1000 - (j.get('at') or 0)) / 36e5
            if age > hours: why = '%d saatdır yenilənmir' % age
            elif k == 'items' and id == 'deals':
                try: a = json.loads(subprocess.run(['git', 'show', 'HEAD~1:' + p], capture_output=True).stdout); n0, n1 = len(a['items']), len(j['items'])
                except Exception: n0 = n1 = 0
                if n0 > 500 and n1 < 0.35 * n0: why = 'birdən azaldı: %d → %d oyun' % (n0, n1)
        if why: alerts.put('fresh-' + id, 'PS Store oxunmur: ' + az, why + '. Tətbiqdə və saytda köhnə məlumat görünə bilər.', 'health', 1)
        else: alerts.done('fresh-' + id)
    # his pick 94 «Kampaniya tamdır?»: Sony's own number of games against ours, per campaign and store
    try:
        less = ['%s (%s): Sony %d, bizdə %d' % (c['n'].get('tr') or c['n'].get('en') or c['n'].get('uk') or '?', 'TR' if r == 'tr' else 'UKR', c['cnt'][r], g) for c in json.load(open('pub/storecamp.json'))['list'] for r, g in (c.get('got') or {}).items() if g < 0.985 * (c['cnt'].get(r) or 0)]
        if less: alerts.put('campfull', 'Kampaniya tam çəkilmədi', '; '.join(less[:4]) + '. Növbəti yoxlamada yenidən çəkiləcək.', 'camp', 1)
        else: alerts.done('campfull')
    except Exception as e: print('campaign check', e)
    # his pick 95: what the two readings of the same price still disagree on (tools/two.py)
    try:
        j = json.load(open('pub/pricetwo.json')); bad = j['bad']
        if bad and time.time() * 1000 - j['at'] < 30 * 36e5: alerts.put('pricetwo', '%d oyunun qiyməti iki mənbədə fərqlidir' % len({b['pid'] for b in bad}), '; '.join('%s %s: siyahıda %g, öz səhifəsində %g' % (b['t'][:34], 'TR' if b['r'] == 'tr' else 'UKR', b['list'], b['page']) for b in bad[:5]) + (' …' if len(bad) > 5 else ''), 'sitechg', 1)
        else: alerts.done('pricetwo')
    except FileNotFoundError: pass
    except Exception as e: print('two-way check', e)
if __name__ == '__main__': main()
