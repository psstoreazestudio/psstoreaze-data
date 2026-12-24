import urllib.request,re,urllib.parse
from concurrent.futures import ThreadPoolExecutor
UA={"User-Agent":"Mozilla/5.0 (Linux; Android 16; SM-S938B) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36","accept-language":"tr-TR"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read(9000000).decode('utf8','ignore')
    except Exception as e: return ''
S={}
todo=['https://store.playstation.com/tr-tr/pages/latest','https://web-commerce-anywhere.playstation.com/static/shared-nav/shared-nav.js','https://checkout.playstation.com/','https://static.playstation.com/wca/v2/js/telemetry.c7720fa8a3d952697814.js']
for r in range(4):
    nxt=set()
    with ThreadPoolExecutor(12) as ex: R=list(zip(todo,ex.map(get,todo)))
    for u,b in R:
        S[u]=b
        for j in re.findall(r'https?:(?:\\?/){2}[^"\'\s<>]+?\.js',b): nxt.add(j.replace('\\/','/'))
        for j in re.findall(r'(?<=src=")[^"]+\.js',b): nxt.add(urllib.parse.urljoin(u,j))
        # chunk maps: {"name-or-num":"hash",...}+".js"
        for m in re.finditer(r'(?:"([^"]{0,40})"\s*\+\s*)?(?:\(?\{([^{}]{40,60000})\}\[\w+\]\s*\|\|\s*\w+\)?\s*\+\s*"\."\s*\+\s*)?\{([^{}]{40,90000})\}\[\w+\]\s*\+\s*"([^"]*\.js)"',b):
            pre,nm,hs,suf=m.groups(); N=dict(re.findall(r'"?([\w~./-]+)"?:"([^"]+)"',nm or '')); H=dict(re.findall(r'"?([\w~./-]+)"?:"([^"]+)"',hs))
            base=u.rsplit('/',1)[0]+'/' if 'static' in u and 'wca' in u else 'https://static.playstation.com/wca/v2/js/'
            print('MAP',u[-60:],pre,suf,len(N),len(H),list(H.items())[:2])
            for k,h in H.items(): nxt.add(base+(N.get(k,k))+'.'+h+suf)
    todo=[x for x in nxt if x not in S and 'gensen' not in x and ('playstation.com' in x)][:900]; print('round',r,len(S),len(todo),todo[:6])
    if not todo: break
print('files',sum(1 for b in S.values() if b),'wca',[k for k in S if 'wca' in k and S[k]][:30])
out=set()
for k,b in S.items():
    for w in ('transactAction','redeemVoucher','viewSubscriptionList','managePaymentMethods','msgid_payment_management','msgid_payment_settings','viewWallet','walletAdmin'):
        for i in list(re.finditer(re.escape(w),b))[:25]:
            s=b[max(0,i.start()-160):i.start()+300].replace('\n',' ')
            if s[100:260] in out: continue
            out.add(s[100:260]); print('##',w,k[-40:],'|',s)
