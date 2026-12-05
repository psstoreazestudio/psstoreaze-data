import json, time, collections, sys
import types
D=types.SimpleNamespace(); _src=open('tools/deals.py').read().split('tr, ttr =')[0]; _g={'__file__':'tools/deals.py'}; exec(_src,_g); D.page=_g['page']; D.KEEP=_g['KEEP']
for loc in ('en-TR','uk-UA'):
    off=0; tot=None; cls=collections.Counter(); nod=collections.Counter(); free=0; ids=set(); dup=0; ps=0; plat=collections.Counter()
    while tot is None or off<tot:
        g=None
        for k in range(3):
            g=D.page(loc,off) if hasattr(D,'page') else None
            if g: break
            time.sleep(2)
        if not g: print('fail at',off); break
        tot=(g.get('pageInfo') or {}).get('totalCount') or 0
        for p in g.get('products') or []:
            pr=p.get('price') or {}; c=p.get('storeDisplayClassification')
            if p.get('id') in ids: dup+=1
            ids.add(p.get('id'))
            if not pr.get('discountText'): nod[c]+=1; continue
            if pr.get('isFree'): free+=1; continue
            cls[c]+=1
            if c in D.KEEP:
                if pr.get('isTiedToSubscription'): ps+=1
                plat[tuple(sorted(x for x in (p.get('platforms') or []) if x in('PS4','PS5')))]+=1
        off+=24; time.sleep(0.1)
    print('RES',loc,'total',tot,'uniq',len(ids),'dup',dup,'disc by class',dict(cls),'no-disc',dict(nod),'free',free,'ps+only',ps,'plat',dict(plat))
