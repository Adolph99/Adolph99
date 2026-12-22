import os,json,urllib.request,urllib.parse,time
K=os.environ["PXK"]
def g(ep,q,**k):
    u=f"https://pixabay.com/api/{ep}?"+urllib.parse.urlencode(dict(key=K,q=q,per_page=40,safesearch="true",**k))
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=25))
    except urllib.error.HTTPError as e: print("HTTP",e.code,e.read()[:120].decode().replace(K,"***"));return {"hits":[]}
V={};F={}
for q in ["geiranger","geirangerfjord","norway fjord","fjord drone","norway waterfall","norway mountains","trollstigen","glacier","norway glacier","cruise ship fjord","norway village","turquoise lake mountains","avalanche rocks"]:
    r=g("videos/",q);print("V",q,r.get("total"),end=" · ")
    for h in r["hits"]: V.setdefault(h["id"],dict(id=h["id"],q=q,tags=h["tags"],dur=h["duration"],user=h["user"],page=h["pageURL"],**{k:(v["url"],v["width"],v["height"],v["size"],v.get("thumbnail")) for k,v in h["videos"].items()}))
for q in ["geiranger","geirangerfjord","skagefla","seven sisters waterfall norway","norway fjord","dalsnibba","trollstigen","sognefjord","naeroyfjord","briksdal glacier","norway cruise ship"]:
    r=g("",q,image_type="photo",min_width=1200);print("F",q,r.get("total"),end=" · ")
    for h in r["hits"]: F.setdefault(h["id"],dict(id=h["id"],q=q,tags=h["tags"],w=h["imageWidth"],h=h["imageHeight"],user=h["user"],page=h["pageURL"],url=h["largeImageURL"],prev=h["previewURL"]))
json.dump(V,open("px/videos.json","w"));json.dump(F,open("px/fotos.json","w"));print("\n",len(V),len(F))
for v in list(V.values())[:45]: print(v["id"],v["q"],"|",v["tags"][:70],"|",v["dur"],"s",v["large"][1:3],v["medium"][1:3])
