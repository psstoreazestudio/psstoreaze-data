import json,urllib.request,urllib.parse,time
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36","content-type":"application/json","apollographql-client-name":"@sie-ppr-web-store/app","apollographql-client-version":"@sie-ppr-web-store/app@0.113.0"}
def op(name,var,h,loc):
    u='https://web.np.playstation.com/api/graphql/v1/op?operationName=%s&variables=%s&extensions=%s'%(name,urllib.parse.quote(json.dumps(var)),urllib.parse.quote(json.dumps({"persistedQuery":{"version":1,"sha256Hash":h}})))
    t=time.time()
    try: r=urllib.request.urlopen(urllib.request.Request(u,headers=dict(UA,**{"x-psn-store-locale-override":loc})),timeout=40).read().decode()
    except urllib.error.HTTPError as e: r='HTTP %s '%e.code+e.read().decode()[:300]
    except Exception as e: r=repr(e)
    return r,time.time()-t
j=json.load(open('pub/store/game.json'))
want=['elden ring','the witcher 3','the sims 4','cyberpunk 2077','ea sports fc 27','dying light 2','mortal kombat 1','tekken 8','diablo iv']
T=[]
for w in want:
    for k in ('game','edition','bundle'):
        for r in json.load(open('pub/store/%s.json'%k))['items']:
            if r[1].lower().startswith(w): T.append((r[1],r[0].split('-')[1])); break
        else: continue
        break
for n,t in T:
    for loc in ('en-TR','uk-UA'):
        r,dt=op('metGetAddOnsByTitleId',{"npTitleId":t,"pageArgs":{"size":100,"offset":0}},'e98d01ff5c1854409a405a5f79b5a9bcd36a5c0679fb33f4e18113c157d4d916',loc)
        try:
            d=json.loads(r); q=(d.get('data') or {}).get('addOnProductsByTitleIdRetrieve') or {}
            P=q.get('addOnProducts') or []; print(n,t,loc,'%.2fs'%dt,'N',len(P),q.get('pageInfo'),[ (p.get('id'),p.get('name'),p.get('storeDisplayClassification') or p.get('localizedStoreDisplayClassification'),(p.get('price') or {}).get('basePrice')) for p in P[:4]]); 
            if P and n==T[0][0] and loc=='en-TR': print(json.dumps(P[0],ensure_ascii=False)[:1800])
            if not q: print(r[:400])
        except Exception as e: print(n,t,loc,r[:400])
