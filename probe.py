import urllib.request, re, json, sys
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36","Accept-Language":"en"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf8','ignore')
    except Exception as e: return "ERR "+str(e)
for reg in ["en-tr","uk-ua"]:
    h=get(f"https://store.playstation.com/{reg}/search/valorant")
    print("==",reg,"search len",len(h))
    m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',h,re.S)
    if m:
        d=json.loads(m.group(1)); s=json.dumps(d)
        print("next keys", list(d.get('props',{}).get('apolloState',{}).keys())[:40])
        ap=d.get('props',{}).get('apolloState',{})
        for k,v in list(ap.items())[:60]:
            if isinstance(v,dict) and v.get('__typename') in ('Concept','Product'):
                print(k, v.get('name'), v.get('__typename'), str(v.get('price'))[:120], v.get('localizedStoreDisplayClassification'), v.get('storeDisplayClassification'))
    else:
        print(h[:300])
    # concept add-ons
    cids=re.findall(r'Concept:(\d+)',h)
    print("concepts",cids[:5])
    if cids:
        a=get(f"https://store.playstation.com/{reg}/concept/{cids[0]}/add-ons")
        print("addons len",len(a))
        m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',a,re.S)
        if m:
            ap=json.loads(m.group(1)).get('props',{}).get('apolloState',{})
            n=0
            for k,v in ap.items():
                if isinstance(v,dict) and v.get('__typename')=='Product':
                    n+=1
                    if n<=12: print(" P",k,v.get('name'),v.get('localizedStoreDisplayClassification'),v.get('storeDisplayClassification'),json.dumps(v.get('price'))[:200], [x.get('url') for x in (v.get('media') or [])][:1] if isinstance(v.get('media'),list) else str(v.get('media'))[:100])
            print(" products",n)
            ks=[k for k in ap.keys()][:30]; print(ks)
        else: print(a[:500])
