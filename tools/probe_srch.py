import json, urllib.request, urllib.parse, hashlib, os
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36","content-type":"application/json","x-psn-store-locale-override":"en-TR","Origin":"https://store.playstation.com","Referer":"https://store.playstation.com/"}
Q='''query getSearchResults($countryCode: String, $languageCode: String, $pageOffset: Float, $pageSize: Float, $searchDomains: String, $searchTerm: String!) { universalSearch(countryCode: $countryCode, languageCode: $languageCode, pageOffset: $pageOffset, pageSize: $pageSize, searchDomains: $searchDomains, searchTerm: $searchTerm) { pageInfo { totalCount isLast } results { __typename ... on Product { id name storeDisplayClassification platforms price { basePrice discountedPrice discountText isFree } } ... on Concept { id name products { id } } } } }'''
V={"countryCode":"TR","languageCode":"en","pageOffset":0,"pageSize":50,"searchTerm":"uncharted"}
B='https://web.np.playstation.com/api/graphql/v1/op'
out={}
def go(name, req):
    try: r=urllib.request.urlopen(req,timeout=30); out[name]=[r.status, r.read().decode()[:6000]]
    except urllib.error.HTTPError as e: out[name]=[e.code, e.read().decode()[:1500]]
    except Exception as e: out[name]=['ERR',str(e)]
go('post_query', urllib.request.Request(B, data=json.dumps({"operationName":"getSearchResults","query":Q,"variables":V}).encode(), headers=UA))
go('get_query', urllib.request.Request(B+'?operationName=getSearchResults&query='+urllib.parse.quote(Q)+'&variables='+urllib.parse.quote(json.dumps(V)), headers=UA))
h=hashlib.sha256(Q.encode()).hexdigest(); ext=json.dumps({"persistedQuery":{"version":1,"sha256Hash":h}})
go('apq_reg', urllib.request.Request(B, data=json.dumps({"operationName":"getSearchResults","query":Q,"variables":V,"extensions":{"persistedQuery":{"version":1,"sha256Hash":h}}}).encode(), headers=UA))
for dom in ["MobileUniversalSearchGame","MobileUniversalSearchProduct","ConceptGameMobileApp"]:
    V2=dict(V, searchDomains=dom)
    go('post_'+dom, urllib.request.Request(B, data=json.dumps({"operationName":"getSearchResults","query":Q,"variables":V2}).encode(), headers=UA))
os.makedirs('tmp/srch',exist_ok=True); json.dump(out,open('tmp/srch/probe2.json','w'),indent=1)
