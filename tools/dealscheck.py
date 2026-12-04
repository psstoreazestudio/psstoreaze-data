import re, json, urllib.request, urllib.parse
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}
def get(u,h=None):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=dict(UA,**(h or {}))),timeout=25).read().decode('utf-8','ignore')
    except Exception as e: return 'ERR '+str(e)
HS='4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35'
def grid(cid,loc,off=0,size=24):
    var={"id":cid,"pageArgs":{"size":size,"offset":off},"sortBy":{"name":"sales30","isAscending":False},"filterBy":[],"facetOptions":[]}
    u='https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s'%(urllib.parse.quote(json.dumps(var)),urllib.parse.quote(json.dumps({"persistedQuery":{"version":1,"sha256Hash":HS}})))
    return get(u,{"x-psn-store-locale-override":loc,"content-type":"application/json"})
for cid in ('803cee19-e5a1-4d59-a463-0b6b2701bf7c',):
  for loc in ('tr-TR','uk-UA'):
    r=grid(cid,loc)
    try: j=json.loads(r)
    except Exception: print(loc,r[:200]); continue
    g=j['data']['categoryGridRetrieve']; print('==',loc,'name:',g.get('name') if isinstance(g,dict) else '', 'total',g.get('pageInfo',{}).get('totalCount'))
    print('keys',list(g.keys()))
    for p in (g.get('products') or [])[:8]:
        pr=p.get('price') or {}
        imgs=[m.get('url') for m in (p.get('media') or []) if m.get('role') in ('MASTER','GAMEHUB_COVER_ART','FOUR_BY_THREE_BANNER')][:1]
        print(' -',p.get('name'),'|',p.get('platforms'),'|',pr.get('basePrice'),'->',pr.get('discountedPrice'),pr.get('discountText'),'| end',pr.get('endTime'),'|',p.get('storeDisplayClassification'),'|',imgs)
    print(' price keys', list(((g.get('products') or [{}])[0].get('price') or {}).keys()))
