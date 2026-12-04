import re, json, urllib.request, urllib.parse
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}
def get(u,h=None):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=dict(UA,**(h or {}))),timeout=25).read().decode('utf-8','ignore')
    except Exception as e: return 'ERR '+str(e)
h=get('https://store.playstation.com/tr-tr/pages/deals')
print('hrefs',sorted(set(re.findall(r'href="(/tr-tr/[a-z]+/[^"]{0,60})"',h)))[:20])
uu=sorted(set(re.findall(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}',h))); print('uuids',len(uu),uu[:12])
HASHES={'categoryGridRetrieve':['4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35','257713466fc3264850aa473409a29088e3a4115e6e69e9fb3e061c8dd5b9f5c6','9845afc0dbaab4965f6563fffc703f588c8e76792000e8610843b8d3ee9c4c09']}
def gql(op,var,hs,loc):
    u='https://web.np.playstation.com/api/graphql/v1/op?operationName=%s&variables=%s&extensions=%s'%(op,urllib.parse.quote(json.dumps(var)),urllib.parse.quote(json.dumps({"persistedQuery":{"version":1,"sha256Hash":hs}})))
    return get(u,{"x-psn-store-locale-override":loc,"content-type":"application/json"})
for cid in uu[:8]+['803cee19-e5a1-4d59-a463-0b6b2701bf7c','3f772501-f6f8-49b7-abac-874a88ca4897']:
    for hs in HASHES['categoryGridRetrieve']:
        r=gql('categoryGridRetrieve',{"id":cid,"pageArgs":{"size":24,"offset":0},"sortBy":None,"filterBy":[],"facetOptions":[]},hs,'tr-TR')
        ok='"products"' in r
        nm=re.findall(r'"name":"([^"]+)"',r)[:6]; tot=re.search(r'"totalCount":(\d+)',r)
        print(cid[:8],hs[:6],'products' if ok else r[:90].replace('\n',' '),'total',tot.group(1) if tot else '-',nm)
        if ok: break
