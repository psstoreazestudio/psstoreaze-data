import urllib.request, json, urllib.parse
u='https://image.api.playstation.com/vulcan/ap/rnd/202203/1409/CXqwcNlSWn5wvQUWI4seBG0K.jpg?w=720'
req=urllib.request.Request(u,headers={"Origin":"https://psstoreaze.com","User-Agent":"Mozilla/5.0"})
r=urllib.request.urlopen(req,timeout=20); print('status',r.status,'acao',r.headers.get('Access-Control-Allow-Origin'),'type',r.headers.get('Content-Type'),'len',len(r.read()))
HS='4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35'
n=0; disc=0
for off in range(0,1648,100):
    var={"id":"803cee19-e5a1-4d59-a463-0b6b2701bf7c","pageArgs":{"size":100,"offset":off},"sortBy":{"name":"sales30","isAscending":False},"filterBy":[],"facetOptions":[]}
    u='https://web.np.playstation.com/api/graphql/v1/op?operationName=categoryGridRetrieve&variables=%s&extensions=%s'%(urllib.parse.quote(json.dumps(var)),urllib.parse.quote(json.dumps({"persistedQuery":{"version":1,"sha256Hash":HS}})))
    j=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0","x-psn-store-locale-override":"tr-TR"}),timeout=25).read())
    P=j['data']['categoryGridRetrieve']['products'] or []; n+=len(P); disc+=sum(1 for p in P if (p.get('price') or {}).get('discountText'))
print('tr total read',n,'with discount',disc)
