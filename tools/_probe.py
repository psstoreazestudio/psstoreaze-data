import json, time, urllib.request, urllib.parse
HS='4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35'
UA={"User-Agent":"Mozilla/5.0 Chrome/131","content-type":"application/json"}
def page(cat,loc,off):
    var={"id":cat,"pageArgs":{"size":24,"offset":off},"sortBy":{"name":"sales30","isAscending":False},"filterBy":[],"facetOptions":[]}
    u='https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s'%(urllib.parse.quote(json.dumps(var)),urllib.parse.quote(json.dumps({"persistedQuery":{"version":1,"sha256Hash":HS}})))
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=dict(UA,**{"x-psn-store-locale-override":loc})),timeout=30).read())['data']['categoryGridRetrieve']
    except Exception as e: return {'err':str(e)}
CATS={'cur':'803cee19-e5a1-4d59-a463-0b6b2701bf7c','ps5all':'4cbf39e2-5749-4970-ba81-93a489e4570c','ps4all':'44d8bb20-653e-431e-8ad0-c0a365f68d2f','deals1':'3f772501-f6f8-49b7-abac-874a88ca4897','deals2':'d0446d4b-dc9a-4f1e-86ec-651f099c9b29'}
for k,c in CATS.items():
    g=page(c,'tr-TR',0)
    if not g or 'err' in g: print(k,'ERR',g); continue
    tot=(g.get('pageInfo') or {}).get('totalCount'); print(k,'total',tot, (g.get('name') or g.get('id')))
    if not tot: continue
    off=0; hits=[]; disc=0
    while off<min(tot,5000):
        g=page(c,'tr-TR',off)
        if not g or 'err' in g: break
        for p in g.get('products') or []:
            pr=p.get('price') or {}
            if pr.get('discountText'): disc+=1
            if 'FC 2' in (p.get('name') or '') or 'FC2' in (p.get('name') or ''): hits.append((p['name'],p.get('id'),pr.get('discountText'),pr.get('isTiedToSubscription')))
        off+=24; time.sleep(0.15)
    print('  discounted',disc,'FC hits',hits[:8])
