import urllib.request,re,urllib.parse
UA={"User-Agent":"Mozilla/5.0 (Linux; Android 16; SM-S938B) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36","accept-language":"tr-TR"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read(9000000).decode('utf8','ignore')
    except Exception as e: print('ERR',u,e); return ''
seen={}
def crawl(u,d=0):
    if u in seen or len(seen)>220: return
    b=get(u); seen[u]=b
for p in ['https://store.playstation.com/tr-tr/pages/latest','https://web-commerce-anywhere.playstation.com/static/shared-nav/shared-nav.js','https://store.playstation.com/tr-tr/pages/addfunds']:
    b=get(p); seen[p]=b
    for j in sorted(set(re.findall(r'https?://[^"\'\s\\]+?\.js|/_next/static[^"\'\s\\]+?\.js|(?<=src=")[^"]+\.js',b))): crawl(urllib.parse.urljoin(p,j))
print(len(seen),[k[-50:] for k in seen][:40])
out=set()
for k,b in seen.items():
    for w in ('transactAction','cartAction','redeemVoucher','addFunds','walletAdmin','web:wallet','managePayment','paymentMgmt','PAYMENT_MANAGEMENT','PAYMENT','management_ca','id/management','payment-management','Payment Management','msgid_payment_management','paymentmanagement','openTransact','TransactAction'):
        for i in list(re.finditer(re.escape(w),b))[:14]:
            s=b[max(0,i.start()-130):i.start()+230].replace('\n',' ')
            if (w,s[:120]) in out: continue
            out.add((w,s[:120])); print('##',w,k[-34:],'|',s)
