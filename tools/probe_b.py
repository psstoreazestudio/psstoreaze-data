import urllib.request, re, json, os
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36","Accept-Language":"en"}
os.makedirs('tmp/srch',exist_ok=True); out={}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','ignore')
    except Exception as e: return 'ERR '+str(e)
h=get('https://store.playstation.com/en-tr/product/UP9000-PPSA01411_00-ASTROBOTPS5GAME0')
out['size']=re.findall(r'.{80}(?:fileSize|"size"|GB|MB)\W.{80}',h)[:8]
out['lang']=re.findall(r'.{60}(?:spokenLanguages|screenLanguages|subtitleLanguages).{200}',h)[:4]
for u in ['https://store.playstation.com/en-tr/pages/subscriptions','https://store.playstation.com/en-tr/pages/browse','https://www.ea.com/ea-play/games']:
    t=get(u); out[u]=[len(t)]+list(dict.fromkeys(re.findall(r'category/([0-9a-f-]{36})[^"]{0,80}',t)))[:40]+re.findall(r'.{60}EA Play.{60}',t)[:6]
json.dump(out,open('tmp/srch/b.json','w'),indent=1,ensure_ascii=False)
