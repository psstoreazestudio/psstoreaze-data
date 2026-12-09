import urllib.request, re, json, os
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36","Accept-Language":"en"}
os.makedirs('tmp/srch',exist_ok=True); out={}
t=urllib.request.urlopen(urllib.request.Request('https://www.ea.com/ea-play/games',headers=UA),timeout=30).read().decode('utf-8','ignore')
m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',t,re.S)
out['next']=len(m.group(1)) if m else 0
if m:
    s=m.group(1); out['sample']=s[:3000]
    out['ps']=re.findall(r'.{120}PS5.{120}',s)[:5]
out['titles']=re.findall(r'"title":"([^"]{2,60})"',t)[:80]
json.dump(out,open('tmp/srch/b.json','w'),indent=1,ensure_ascii=False)
