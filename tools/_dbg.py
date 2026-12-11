import urllib.request, re, json
c=json.load(open("pub/campaign.json"))
for x in c["list"][:2]:
    g=x["games"][0]; pid=g["id"]
    h=urllib.request.urlopen(urllib.request.Request("https://store.playstation.com/en-tr/product/"+pid,headers={"User-Agent":"Mozilla/5.0 Chrome/131"}),timeout=25).read().decode("utf-8","ignore")
    print("==",x["id"],pid,len(h))
    for m in list(re.finditer(re.escape(x["id"]),h))[:3]: print(h[max(0,m.start()-400):m.start()+300].replace("\n"," ")); print("--")
    for m in list(re.finditer(r'"(campaign|promotion|offer)[A-Za-z]*":',h))[:5]: print(h[m.start():m.start()+250])
