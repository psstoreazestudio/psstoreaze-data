import json, os, sys, collections, re, time, urllib.request, urllib.parse
src=open('tools/plusdeals_src.py').read().split('tr, ua = read(')[0]; exec(src)
os.makedirs('tmp/srch',exist_ok=True); out={}
def grid(cat, loc, off):
    var = {"id": cat, "pageArgs": {"size": 24, "offset": off}, "sortBy": {"name": "productReleaseDate", "isAscending": False}, "filterBy": [], "facetOptions": []}
    u = "https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s" % (urllib.parse.quote(json.dumps(var)), urllib.parse.quote(json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HS}})))
    for k in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, **{"x-psn-store-locale-override": loc})), timeout=30).read())["data"]["categoryGridRetrieve"]
        except Exception: time.sleep(2)
for cat in ["4cbf39e2-5749-4970-ba81-93a489e4570c","44d8bb20-653e-431e-8ad0-c0a365f68d2f"]:
    g=grid(cat,'en-TR',0); tot=(g or {}).get('pageInfo',{}).get('totalCount'); C=collections.Counter(); names=[]
    off=0
    while g and off < (tot or 0):
        g=grid(cat,'en-TR',off)
        if not g: break
        for p in g.get('products') or []:
            pr=p.get('price') or {}
            if 'EA_ACCESS' in (pr.get('upsellServiceBranding') or []): C[str(pr.get('upsellText'))]+=1; names.append(p.get('name'))
        off+=24; time.sleep(0.08)
    out[cat]={'total':tot,'read':off,'texts':C.most_common(),'n':len(names),'names':names[:200]}
json.dump(out,open('tmp/srch/b.json','w'),indent=1,ensure_ascii=False)
