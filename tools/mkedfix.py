# /tmp-like list → tools/edfix.json: python3 tools/mkedfix.py < list   (TITLE|line|line…; a line = English, or English~az~ru[~kind]; @ = a game of the pack)
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edwords as W
from edslug import slug
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "edfix.json"); O = json.load(open(F)) if os.path.exists(F) else {}
for l in sys.stdin:
    v = l.rstrip("\n").split("|")
    if len(v) < 2: continue
    if v[1][0] == "=": O[slug(v[0])] = v[1]; continue   # =NAME: this post is that edition of the store
    L = []
    for x in v[1:]:
        if x[0] == "@": L.append(["n", x[1:], x[1:], x[1:]]); continue
        p = x.split("~"); L.append([p[3] if len(p) > 3 else "", p[1], p[2], p[0]] if len(p) > 2 else W.say(p[0]))
    O[slug(v[0])] = L
json.dump(O, open(F, "w"), ensure_ascii=False, indent=0); print(len(O))
