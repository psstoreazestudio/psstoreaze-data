import urllib.request, re, json, os, html
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36","Accept-Language":"en"}
os.makedirs('tmp/srch',exist_ok=True); out={}
for u in ['https://www.playstation.com/en-gb/ps-plus/games/','https://www.playstation.com/en-tr/ps-plus/games/']:
    try: t=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read().decode('utf-8','ignore')
    except Exception as e: out[u]=str(e); continue
    hs=[re.sub(r'<[^>]+>','',h).strip() for h in re.findall(r'<h[1-4][^>]*>(.*?)</h[1-4]>',t,re.S)]
    lis=re.findall(r'<li[^>]*>\s*(?:<[^>]+>\s*)*([^<]{2,80}?)\s*(?:<[^>]+>\s*)*</li>',t)
    out[u]={'len':len(t),'h':hs[:60],'nli':len(lis),'li':lis[:40],'txt':[m for m in re.findall(r'>([^<>]{3,70})<',t) if re.search(r'Battlefield|It Takes Two|Ape Escape|Alan Wake|Astro',m)][:20]}
json.dump(out,open('tmp/srch/b.json','w'),indent=1,ensure_ascii=False)
