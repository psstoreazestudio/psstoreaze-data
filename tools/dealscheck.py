import re, json, urllib.request
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36","Accept-Language":"tr-TR"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read().decode('utf-8','ignore')
    except Exception as e: print('ERR',u,e); return ''
for loc in ('tr-tr','uk-ua'):
    h=get('https://store.playstation.com/%s/pages/deals'%loc)
    print('==',loc,'deals page bytes',len(h))
    cats=list(dict.fromkeys(re.findall(r'/%s/category/([0-9a-f-]{36})'%loc,h)))
    print('categories',len(cats),cats[:6])
    names=re.findall(r'"(?:name|title)":"([^"]{3,80})"',h); print('names sample',names[:12])
    for c in cats[:3]:
        ch=get('https://store.playstation.com/%s/category/%s/1'%(loc,c))
        m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',ch,re.S)
        prods=re.findall(r'"__typename":"Product","id":"([^"]+)","name":"([^"]+)"',ch)
        imgs=re.findall(r'https://image\.api\.playstation\.com/[^"\\]+',ch)
        title=re.search(r'<title>([^<]*)',ch)
        tot=re.search(r'"totalCount":(\d+)',ch)
        print('  cat',c,'title:',title.group(1) if title else '-', 'next_data',bool(m),'products',len(prods),'total',tot.group(1) if tot else '-','imgs',len(imgs))
        print('   ',[p[1] for p in prods[:8]]); print('   ',imgs[:2])
