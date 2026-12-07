import runpy,json
try: runpy.run_path("tools/subs.py")
except SystemExit: pass
print("OTH:", json.dumps(json.load(open("pub/subs.json")).get("oth"), ensure_ascii=False))
