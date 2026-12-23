import os,json,urllib.request,urllib.parse,io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
K=open(".pxk").read().strip();H={"User-Agent":"Mozilla/5.0"}
V=json.load(open("px/videos.json"));V={int(k):v for k,v in V.items()};old=set(V)
def g(q):
    u="https://pixabay.com/api/videos/?"+urllib.parse.urlencode(dict(key=K,q=q,per_page=60,safesearch="true"))
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=25))
    except Exception as e: print(q,type(e).__name__);return {"hits":[]}
for q in ["geiranger","seven sisters waterfall","norway","norway aerial","norway drone","fjord","fjord cruise","fjord ferry","fjord village","waterfall cliff","waterfall mountain","waterfall aerial","lofoten","briksdal","glacier ice","glacier river","glacier lake","turquoise river","mountain road serpentine","hairpin road mountain","trollstigen","flam norway","sognefjord","lysefjord","preikestolen","norwegian house","scandinavia landscape","mountain fog lake","norway sunset","river norway"]:
    r=g(q);n=0
    for h in r["hits"]:
        if h["id"] not in V: n+=1;V[h["id"]]=dict(id=h["id"],q=q,tags=h["tags"],dur=h["duration"],user=h["user"],page=h["pageURL"],**{k:(v["url"],v["width"],v["height"],v["size"],v.get("thumbnail")) for k,v in h["videos"].items()})
    print(q,r.get("total"),"+",n,end=" · ")
json.dump(V,open("px/videos2.json","w"))
kw=("norw","fjord","geirang","glaci","briksd","trollst","lofoten","scandin","flam","waterfall","serpent","hairpin")
C=[v for v in V.values() if any(k in (v["tags"]+v["q"]).lower() for k in kw) and v["large"][1]>=v["large"][2] or v["id"] in ()]
nor=[v for v in C if any(k in v["tags"].lower() for k in ("norw","fjord","geirang","briksd","trollst","flam","lofoten"))]
oth=[v for v in C if v not in nor and any(k in v["tags"].lower() for k in ("glaci","waterfall","serpent","hairpin"))]
print("\n",len(V),len(nor),len(oth))
def th(v):
    f=f"px/t2/{v['id']}.jpg"
    if not os.path.exists(f):
        u=v["medium"][4] or v["large"][4]
        try: open(f,"wb").write(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=25).read())
        except Exception as e: return None
    return f
def hoja(L,n):
    with ThreadPoolExecutor(8) as ex: F=list(ex.map(th,L))
    for s in range(0,len(L),48):
        im=Image.new("RGB",(8*250,6*156));d=ImageDraw.Draw(im)
        for j,(v,f) in enumerate(zip(L[s:s+48],F[s:s+48])):
            x,y=j%8*250,j//8*156
            if f:
                try: im.paste(Image.open(f).convert("RGB").resize((246,138)),(x,y))
                except: pass
            d.text((x+2,y+140),f"{v['id']} {v['dur']}s {v['large'][1] or v['medium'][1]} {v['q'][:18]}",fill="white")
        im.save(f"t2_{n}{s//48}.jpg",quality=85);print(f"t2_{n}{s//48}.jpg")
hoja(nor,"n");hoja(oth[:96],"o")
