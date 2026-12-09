import urllib.request, re, json, os
UA={"User-Agent":"Mozilla/5.0 Chrome/131"}
os.makedirs('tmp/srch',exist_ok=True); out={}
for u in ['https://blog.playstation.com/feed/','https://blog.playstation.com/category/ps-plus/feed/']:
    try: t=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','ignore'); out[u]=[(m[0],m[1]) for m in re.findall(r'<item>.*?<title>(.*?)</title>.*?<link>(.*?)</link>',t,re.S)][:15]
    except Exception as e: out[u]=str(e)
L=[x for x in out.get('https://blog.playstation.com/category/ps-plus/feed/',[]) if isinstance(x,tuple) or isinstance(x,list)]
if L:
    try: p=urllib.request.urlopen(urllib.request.Request(L[0][1],headers=UA),timeout=30).read().decode('utf-8','ignore'); out['h']=re.findall(r'<h[23][^>]*>(.*?)</h[23]>',p,re.S)[:40]
    except Exception as e: out['h']=str(e)
json.dump(out,open('tmp/srch/blog.json','w'),indent=1,ensure_ascii=False)
