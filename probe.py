import urllib.request, re, json, collections
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36","Accept-Language":"en"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf8','ignore')
    except Exception as e: return "ERR "+str(e)
def apollo(h):
    out={}
    for m in re.finditer(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',h,re.S):
        try: out.update(json.loads(m.group(1)).get('props',{}).get('apolloState',{}))
        except Exception: pass
    # also env:... json scripts
    for m in re.finditer(r'<script id="env:[^"]*" type="application/json">(.*?)</script>',h,re.S):
        try:
            j=json.loads(m.group(1)); c=j.get('cache') or {}
            out.update(c)
        except Exception: pass
    return out
h=get("https://store.playstation.com/en-tr/product/UP0006-PPSA34015_00-27STANDARDBUNDLE")
ap=apollo(h); print("prod len",len(h),"apollo",len(ap)); print(collections.Counter(v.get('__typename') for v in ap.values() if isinstance(v,dict)))
cks=[k for k in ap if k.startswith('Concept:')]; print("concept keys",cks)
for k,v in ap.items():
    if isinstance(v,dict) and v.get('__typename') in ('Concept','Product'): print(k, v.get('name'), v.get('storeDisplayClassification'), list(v.keys())[:25])
c=cks[0].split(':')[1]
a=get(f"https://store.playstation.com/en-tr/concept/{c}/add-ons"); ap=apollo(a)
print("addons len",len(a),"apollo",len(ap), collections.Counter(v.get('__typename') for v in ap.values() if isinstance(v,dict)))
n=0
for k,v in ap.items():
    if isinstance(v,dict) and v.get('__typename')=='Product':
        n+=1
        if n<=40: print(" P",v.get('name'),'|',v.get('localizedStoreDisplayClassification'),v.get('storeDisplayClassification'),'|',json.dumps(v.get('price'))[:160])
print(re.findall(r'<script id="([^"]+)"',a)[:20])
i=a.find('Points'); print(a[i-300:i+300] if i>0 else 'no Points')
