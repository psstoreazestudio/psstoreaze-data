import urllib.request, re, json, os
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36","Accept-Language":"en"}
os.makedirs('tmp/srch',exist_ok=True)
t=urllib.request.urlopen(urllib.request.Request('https://www.playstation.com/en-tr/ps-plus/games/',headers=UA),timeout=40).read().decode('utf-8','ignore')
i=t.find('Alan Wake 2'); a=t.find('>A<'); 
out={'aw':t[i-1500:i+600],'A':t[a-300:a+2500],'json':re.findall(r'https?://[^"\']+\.json[^"\']*',t)[:20],'data':re.findall(r'data-[a-z-]+="[^"]{0,60}"',t)[:0]}
json.dump(out,open('tmp/srch/b.json','w'),indent=1,ensure_ascii=False)
