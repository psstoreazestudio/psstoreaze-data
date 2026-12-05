import json, urllib.request, urllib.parse, collections
HS="4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35"; CAT="4cbf39e2-5749-4970-ba81-93a489e4570c"
UA={"User-Agent":"Mozilla/5.0 Chrome/131","content-type":"application/json"}
def grid(cat,off=0,fb=[],fo=[],loc="en-TR",size=24):
    var={"id":cat,"pageArgs":{"size":size,"offset":off},"sortBy":{"name":"productReleaseDate","isAscending":False},"filterBy":fb,"facetOptions":fo}
    u="https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s"%(urllib.parse.quote(json.dumps(var)),urllib.parse.quote(json.dumps({"persistedQuery":{"version":1,"sha256Hash":HS}})))
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=dict(UA,**{"x-psn-store-locale-override":loc})),timeout=30).read())
    except Exception as e: return {"err":str(e)}
g=grid(CAT,0,[],["storeDisplayClassification","conceptGenres","productType","webBasePrice"])
d=g.get("data",{}).get("categoryGridRetrieve",{})
print("total",d.get("pageInfo"))
print(json.dumps(d.get("facetOptions"))[:2500])
print(json.dumps(d.get("products",[{}])[0])[:1500])
for fb in [["storeDisplayClassification:VIRTUAL_CURRENCY"],["storeDisplayClassification:ADD_ON"]]:
    g=grid(CAT,0,fb); d=(g.get("data") or {}).get("categoryGridRetrieve") or {}
    print(fb, d.get("pageInfo"), [ (p.get("name"),p.get("storeDisplayClassification")) for p in (d.get("products") or [])][:8], str(g)[:200] if not d else "")
