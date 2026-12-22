import json,re
V=json.load(open("px/videos.json")).values();F=json.load(open("px/fotos.json")).values()
mal=r"dog|oslo|airport|winter|snowy|lofoten|troms|iceland|greenland|night|aurora|barents|nordkapp|ai generated|cartoon|animation|switzerland|himalaya|patagonia"
G=dict(apertura=r"(fjord|fiord)",cascada=r"waterfall",crucero=r"cruise|ferry",glaciar=r"glacier",turquesa=r"turquoise|emerald",rocas=r"avalanche|landslide|rockfall|cliff",pueblo=r"village|farm")
S={}
for g,r in G.items():
    c=[]
    for v in V:
        t=v["tags"].lower()
        if not re.search(r,t) or re.search(mal,t): continue
        p=3*("norway" in t or "norwegian" in t)+2*("drone" in t or "aerial" in t)+2*(v["large"][2]>v["large"][1])+("mountain" in t)+(v["large"][1]>=2560);c.append((p,v["id"]))
    c.sort(reverse=True);S[g]=[i for _,i in c[:12]];print(g,len(c),S[g])
f=[x for x in F if re.search("geiranger|trollstigen|dalsnibba|sognefjord|naeroy|nærøy|skagefl|briksdal|seven sisters",(x["tags"]+x["page"]).lower())];print("fotos de lugares exactos:",len(f))
for x in f: print(x["id"],x["w"],x["h"],x["tags"][:80])
json.dump(dict(videos=S,fotos=[x["id"] for x in f]),open("px/sel.json","w"))
