import urllib.request, re, json
s=json.load(open("pub/site.json")); pre=[it for sc in s["secs"] if sc.get("k")=="pre" for it in sc["items"] if it.get("pid")]
for it in pre[:3]:
    h=urllib.request.urlopen(urllib.request.Request("https://store.playstation.com/en-tr/product/"+it["pid"],headers={"User-Agent":"Mozilla/5.0 Chrome/131"}),timeout=25).read().decode("utf-8","ignore")
    print(it["pid"], len(h), [m.start() for m in re.finditer("basePrice", h)][:5]); i=h.find("basePrice"); print(h[max(0,i-200):i+250].replace("\n"," "))
