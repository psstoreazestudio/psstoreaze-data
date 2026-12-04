import json, time, urllib.request, urllib.parse, collections
HS='4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35'
UA={"User-Agent":"Mozilla/5.0 Chrome/131","content-type":"application/json"}
def page(cat,loc,off,size=24):
    var={"id":cat,"pageArgs":{"size":size,"offset":off},"sortBy":{"name":"sales30","isAscending":False},"filterBy":[],"facetOptions":[]}
    u='https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s'%(urllib.parse.quote(json.dumps(var)),urllib.parse.quote(json.dumps({"persistedQuery":{"version":1,"sha256Hash":HS}})))
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=dict(UA,**{"x-psn-store-locale-override":loc})),timeout=30).read())['data']['categoryGridRetrieve']
    except Exception as e: return {'err':str(e)}
C='3f772501-f6f8-49b7-abac-874a88ca4897'
for loc in ('en-TR','en-UA'):
    g=page(C,loc,0); print(loc,'first', 'ERR' if 'err' in g else (g['pageInfo']['totalCount'], [(p['name'],p.get('storeDisplayClassification'),p['price']) for p in g['products'][:2]]))
for loc in ('en-TR','uk-UA'):
    off=0; tot=None; cls=collections.Counter(); fc=[]; t0=time.time()
    while tot is None or off<tot:
        g=page(C,loc,off)
        if 'err' in g: print('err at',off,g['err']); time.sleep(3); g=page(C,loc,off)
        if 'err' in g: break
        tot=g['pageInfo']['totalCount']
        for p in g['products']:
            cls[p.get('storeDisplayClassification')]+=1
            n=(p.get('name') or '').replace('™','')
            if 'FC 27' in n or 'FC 26' in n: fc.append((n,p.get('storeDisplayClassification'),p['price'].get('basePrice'),p['price'].get('discountedPrice'),p['price'].get('discountText')))
        off+=24; time.sleep(0.1)
    print(loc,'total',tot,'secs',int(time.time()-t0),dict(cls)); print('  FC',fc[:6])
