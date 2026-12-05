import re, json, urllib.request
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36","Accept-Language":"en"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','ignore')
    except Exception as e: return 'ERR '+str(e)
for loc in ('en-tr','uk-ua'):
    for u in ('https://store.playstation.com/%s/pages/subscriptions'%loc, 'https://www.playstation.com/%s/ps-plus/'%loc, 'https://store.playstation.com/%s/search/EA%%20Play'%loc):
        h=get(u); print('URL',u,len(h),h[:80].replace('\n',' ') if h.startswith('ERR') else '')
        # prices
        pr=re.findall(r'(?:TL|UAH|грн|₺|₴)\s?[\d.,]+|[\d.,]+\s?(?:TL|UAH|грн|₺|₴)',h)
        print('  PRICES',len(pr),pr[:25])
        for m in re.finditer(r'"(?:name|productName|title)":"([^"]{3,90})"',h):
            n=m.group(1)
            if re.search(r'(?i)plus|ea play',n): print('  NAME',n)
        for m in re.finditer(r'"discountText":"([^"]*)"|"basePrice":"([^"]*)"|"discountedPrice":"([^"]*)"',h): print('  PR',m.group(0)); 
        ids=set(re.findall(r'[A-Z]{2}\d{4}-[A-Z]{4}\d{5}_00-[A-Z0-9]{16}',h)); print('  IDS',len(ids),list(ids)[:12])
