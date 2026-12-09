import json, sys, os, time
sys.path.insert(0, "tools"); import wishlist as W
os.makedirs("tmp/srch", exist_ok=True); out = {}
t = time.time(); L = W.concepts(); out["concepts"] = [len(L or []), (L or [])[:5], round(time.time() - t)]
NG = json.load(open("pub/newgames.json"))["items"][:3]
out["search"] = {g["n"]: W.search(g["n"])[:3] for g in NG}
for s in ("sales30", "downloads30"):
    g = W.gql("categoryGridRetrieve", W.HS, {"id": W.CAT, "pageArgs": {"size": 24, "offset": 0}, "sortBy": {"name": s, "isAscending": False}, "filterBy": [], "facetOptions": []}, "en-TR")
    out[s] = [c["name"] for c in ((g or {}).get("categoryGridRetrieve") or {}).get("concepts", [])]
# a full run with a fake old file where one newgames title was in the list yesterday
json.dump({"items": [["X1", NG[0]["n"], "", 1]], "pre": [], "gone": {}}, open("pub/wishlist.json", "w"))
W.main(); out["run"] = {k: (v if k != "items" else v[:3]) for k, v in json.load(open("pub/wishlist.json")).items()}
json.dump(out, open("tmp/srch/wl2.json", "w"), indent=1, ensure_ascii=False)
