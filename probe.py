import urllib.request, re, json
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36","Accept-Language":"en"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf8','ignore')
    except Exception as e: return "ERR "+str(e)
def apollo(h):
    out={}
    for m in re.finditer(r'<script id="env:[^"]*" type="application/json">(.*?)</script>',h,re.S):
        try: out.update(json.loads(m.group(1)).get('cache') or {})
        except Exception: pass
    for m in re.finditer(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',h,re.S):
        try: out.update(json.loads(m.group(1)).get('props',{}).get('apolloState',{}))
        except Exception: pass
    return out
import sys
for pid in sys.argv[1:]:
  for reg in ["en-tr","uk-ua"]:
    h=get(f"https://store.playstation.com/{reg}/product/{pid}"); ap=apollo(h)
    vc=[v for v in ap.values() if isinstance(v,dict) and v.get('storeDisplayClassification')=='VIRTUAL_CURRENCY']
    print("==",pid,reg,len(h),"vc",len(vc))
    for v in vc[:3]: print("  ",v.get('name'),json.dumps(v.get('price')), json.dumps(v.get('boxArt'))[:200])
