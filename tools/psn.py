# 22.12.2026 (his pick 26 «PSN işləyir?»): Sony's own status page for Türkiye and Ukraine → pub/psn.json {"at", "on": [{"s", "c": ["tr","ua"], "at"}]}
# Written only when something changes; an outage goes to the site's strip and to his phone. Old notices (over 3 days) are not an outage now.
import json, os, sys, time, datetime, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import alerts
U = 'https://status.playstation.com/data/statuses/region/SCEE.json'; UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36'}
N = {'Account_Management': 'acc', 'Gaming_And_Social': 'game', 'PlayStation_Store': 'store', 'PlayStation_Now': 'game', 'PlayStation_Plus': 'game', 'PlayStation_Video': '', 'PlayStation_Direct': ''}
AZ = {'acc': 'Hesaba giriş', 'game': 'Onlayn oyun', 'store': 'PlayStation Store', 'all': 'PlayStation şəbəkəsi'}
def ts(s):
    try: return datetime.datetime.fromisoformat(str(s).replace('Z', '+00:00')).timestamp()
    except Exception: return 0
def parse(j, now=None):
    now = now or time.time(); on = {}
    def add(k, c, st):
        for x in st or []:
            t = ts(x.get('startDate') or x.get('createdDate'))
            if t and (now - t > 3 * 86400 or t > now + 60): continue
            if str(x.get('statusType') or '').lower() not in ('outage', 'degraded', 'maintenance', 'partial outage'): continue
            o = on.setdefault(k, {'s': k, 'c': [], 'at': int(t * 1000), 'm': 1 if 'maint' in str(x.get('statusType')).lower() else 0}); o['c'] = sorted(set(o['c'] + [c]))
    for c in j.get('countries') or []:
        cc = {'TR': 'tr', 'UA': 'ua'}.get(c.get('countryCode'))
        if not cc: continue
        add('all', cc, c.get('status'))
        for s in c.get('services') or []:
            k = N.get(s.get('serviceId'), 'all')
            if not k: continue
            add(k, cc, s.get('status'))
            for r in s.get('resources') or []: add(k, cc, r.get('status'))
    return sorted(on.values(), key=lambda x: x['s'])
def main():
    try: j = json.loads(urllib.request.urlopen(urllib.request.Request(U, headers=UA), timeout=40).read())
    except Exception as e: print('status page not read', e); return
    if not any(c.get('countryCode') == 'TR' for c in j.get('countries') or []): print('no Türkiye in the answer'); return
    on = parse(j); P = 'pub/psn.json'
    try: old = json.load(open(P))
    except Exception: old = None
    if old is not None and [(x['s'], x['c'], x['m']) for x in old.get('on') or []] == [(x['s'], x['c'], x['m']) for x in on]: print('no change', on); return
    json.dump({'at': int(time.time() * 1000), 'on': on}, open(P, 'w'), ensure_ascii=False)
    if on: alerts.put('psn', 'PlayStation şəbəkəsində nasazlıq', ', '.join(AZ[x['s']] + ' (' + ' + '.join({'tr': 'TR', 'ua': 'UKR'}[c] for c in x['c']) + ')' for x in on) + '. Saytda müştərilərə yazılıb.', 'site', 1)
    elif alerts.done('psn'): alerts.put('psnok', 'PlayStation şəbəkəsi düzəldi', 'Saytdakı yazı götürüldü.', 'site', 0)
if __name__ == '__main__': main()
