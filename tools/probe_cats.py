import json, urllib.request, urllib.parse, time, os
HS='4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35'
UA={"User-Agent":"Mozilla/5.0 Chrome/131","content-type":"application/json","x-psn-store-locale-override":"en-TR"}
def grid(cid, off=0, size=24):
    var={"id":cid,"pageArgs":{"size":size,"offset":off},"sortBy":None,"filterBy":[],"facetOptions":[]}
    u='https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s'%(urllib.parse.quote(json.dumps(var)),urllib.parse.quote(json.dumps({"persistedQuery":{"version":1,"sha256Hash":HS}})))
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read())['data']['categoryGridRetrieve']
    except Exception as e: return {'err':str(e)[:80]}
out=[]
for cid in json.load(open('tools/catids.json')):
    g=grid(cid)
    if not g or 'err' in g: out.append([cid, g]); continue
    ps=g.get('products') or []
    nop=[p['name'] for p in ps if not ((p.get('price') or {}).get('basePrice'))]
    out.append([cid, g.get('name') or g.get('reportingName'), (g.get('pageInfo') or {}).get('totalCount'), len(nop), [p['name'] for p in ps[:4]], nop[:4], [ (p.get('price') or {}).get('basePrice') for p in ps[:3]]])
    time.sleep(0.3)
os.makedirs('tmp/srch',exist_ok=True); json.dump(out,open('tmp/srch/cats.json','w'),indent=1)
