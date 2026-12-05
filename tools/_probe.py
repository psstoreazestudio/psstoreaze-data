import json, urllib.request, urllib.parse
HS='4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35'
UA={"User-Agent":"Mozilla/5.0 Chrome/131","content-type":"application/json","x-psn-store-locale-override":"en-TR"}
def page(cat,sort,asc,off=0,filt=None):
    var={"id":cat,"pageArgs":{"size":24,"offset":off},"sortBy":{"name":sort,"isAscending":asc},"filterBy":filt or [],"facetOptions":[]}
    u='https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s'%(urllib.parse.quote(json.dumps(var)),urllib.parse.quote(json.dumps({"persistedQuery":{"version":1,"sha256Hash":HS}})))
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read())
    except Exception as e: return {'err':str(e)}
for cat in ('4cbf39e2-5749-4970-ba81-93a489e4570c','44d8bb20-653e-431e-8ad0-c0a365f68d2f','803cee19-e5a1-4d59-a463-0b6b2701bf7c'):
  for sort in ('productReleaseDate','releaseDate'):
    j=page(cat,sort,False)
    g=(j.get('data') or {}).get('categoryGridRetrieve') if isinstance(j,dict) else None
    if not g: print('ERR',cat,sort,str(j)[:200]); continue
    print('CAT',cat,sort,'total',g['pageInfo']['totalCount'],'keys',list(g['products'][0].keys()) if g['products'] else None)
    for p in g['products'][:12]: print('   ',p.get('name'),'|',p.get('storeDisplayClassification'),'|',(p.get('price') or {}).get('basePrice'),'|',(p.get('price') or {}).get('discountText'))
    j=page(cat,sort,False,0,["releaseStatus:comingSoon"]); g2=(j.get('data') or {}).get('categoryGridRetrieve') if isinstance(j,dict) else None
    print('  FILTER comingSoon', (g2 or {}).get('pageInfo',{}).get('totalCount') if g2 else str(j)[:150])
    break
