import json, urllib.request, urllib.parse, os
HS='4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35'
out={}
for loc in ['en-TR','uk-UA']:
    var={"id":"ca30992e-0de1-4092-b514-e00438fbc0d9","pageArgs":{"size":24,"offset":0},"sortBy":None,"filterBy":[],"facetOptions":[]}
    u='https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s'%(urllib.parse.quote(json.dumps(var)),urllib.parse.quote(json.dumps({"persistedQuery":{"version":1,"sha256Hash":HS}})))
    out[loc]=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0 Chrome/131","content-type":"application/json","x-psn-store-locale-override":loc}),timeout=30).read())
os.makedirs('tmp/srch',exist_ok=True); json.dump(out,open('tmp/srch/wl.json','w'),indent=1)
