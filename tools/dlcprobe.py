import urllib.request,re,sys
UA={"User-Agent":"Mozilla/5.0 (Linux; Android 16; SM-S938B) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36","accept-language":"tr-TR"}
class NR(urllib.request.HTTPRedirectHandler):
    def redirect_request(s,*a): return None
op=urllib.request.build_opener(NR)
def get(u,n=2500000):
    for i in range(6):
        try: r=op.open(urllib.request.Request(u,headers=UA),timeout=30); return r.status,u,r.read(n).decode('utf8','ignore')
        except urllib.error.HTTPError as e:
            if e.code in(301,302,303,307,308): print('  ->',e.code,e.headers.get('location','')[:300]); u=urllib.parse.urljoin(u,e.headers.get('location','')); continue
            return e.code,u,''
        except Exception as e: return repr(e)[:100],u,''
    return 'loop',u,''
import urllib.parse
for u in ['https://www.playstation.com/acct/payment','https://www.playstation.com/acct/payment-management','https://www.playstation.com/acct/payment-methods','https://www.playstation.com/acct/wallet','https://www.playstation.com/acct/management','https://store.playstation.com/tr-tr/payment-methods','https://store.playstation.com/tr-tr/wallet','https://checkout.playstation.com/','https://checkout.playstation.com/payment-settings','https://checkout.playstation.com/wallet','https://store.playstation.com/en-us/addfunds','https://store.playstation.com/redeem','https://store.playstation.com/tr-tr/payment-management','https://store.playstation.com/tr-tr/paymentmanagement']:
    print(u); s,f,b=get(u); print('  ',s,f[:200],len(b),re.findall(r'<title>(.*?)</title>',b)[:1])
P=re.compile(r'["\'`(]([^"\'`()\s]{0,140}(?:[pP]ayment[-_]?(?:[mM]anagement|[sS]ettings|[mM]ethods?)|checkout\.playstation|paymentManagement|wallet)[^"\'`()\s]{0,140})')
seen=set(); found={}
for page in ['https://store.playstation.com/tr-tr/pages/latest','https://checkout.playstation.com/','https://www.playstation.com/tr-tr/','https://web-commerce-anywhere.playstation.com/']:
    s,f,b=get(page); print('PAGE',page,s,len(b))
    for m in P.findall(b): found.setdefault(m[:260],page)
    for j in set(re.findall(r'(?:src|href)="([^"]+\.js[^"]*)"',b)):
        j=urllib.parse.urljoin(f,j)
        if j in seen or len(seen)>140: continue
        seen.add(j); s2,_,c=get(j)
        for m in P.findall(c): found.setdefault(m[:260],j[-60:])
        for i in re.finditer(r'paymentManagement|PaymentManagement|payment-management|payment_management|paymentSettings',c):
            found.setdefault('CTX '+c[max(0,i.start()-160):i.start()+200],j[-60:])
for k in list(found)[:160]: print(found[k],'|',k)
