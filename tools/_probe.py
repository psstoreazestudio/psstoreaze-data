import re, json, urllib.request
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36","Accept-Language":"en"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','ignore')
    except Exception as e: return 'ERR '+str(e)
for u in ('https://store.playstation.com/en-tr/pages/browse','https://store.playstation.com/en-tr/pages/latest'):
    h=get(u); print('URL',u,len(h))
    for m in re.finditer(r'/en-tr/category/([0-9a-f-]{36})/?[^"]{0,5}"[^>]{0,200}>([^<]{0,60})<',h): print('  CAT',m.group(1),m.group(2))
    for m in re.finditer(r'"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})"[^{}]{0,300}?"(?:name|title|categoryName)":"([^"]{2,60})"',h): print('  ID',m.group(1),m.group(2))
    for m in re.finditer(r'(?i)(pre-?order|coming soon)[^"<]{0,40}',h): print('  TXT',m.group(0)[:60])
