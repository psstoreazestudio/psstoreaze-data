import json, os, sys, collections
sys.argv=['x']; src=open('tools/plusdeals_src.py').read().split('tr, ua = read(')[0]; exec(src)
os.makedirs('tmp/srch',exist_ok=True); C=collections.Counter(); ex={}
for off in range(0, 24*60, 24):
    g=page('en-TR', off)
    if not g: break
    for p in g.get('products') or []:
        pr=p.get('price') or {}; k=(tuple(pr.get('upsellServiceBranding') or []), str(pr.get('upsellText')), tuple(pr.get('serviceBranding') or []))
        C[k]+=1; ex.setdefault(str(k), p.get('name'))
json.dump({'c':[[list(map(str,k)),v,ex[str(k)]] for k,v in C.most_common(30)]},open('tmp/srch/b.json','w'),indent=1,ensure_ascii=False)
