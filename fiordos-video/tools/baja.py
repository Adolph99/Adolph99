import json,urllib.request,os,concurrent.futures as cf
V=json.load(open("px/videos.json"));F=json.load(open("px/fotos.json"));os.makedirs("px/o",exist_ok=True)
vi=[175923,350969,304761,165311,388206,365199,10211,12020,384634,165466,382895,185226,127129,297131]
fo=[8108961,6963913,3700371,3611433,2721391,5240138,2721378,1760598,5838582,6073537,4933256,3811244,3894800,287070,2018125,940524,7229975,2542116,926230,3691645,862137,862139,2130106,483188,483185,4695453,994988,10513275,1612080,5094821,3351522,954930,5107756,5785227]
def d(a):
    u,p=a
    if os.path.exists(p): return
    try:
        b=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=50).read();open(p,"wb").write(b)
    except Exception as e: print(e,p)
J=[(F[str(i)]["url"],f"px/o/f{i}.jpg") for i in fo]+[(V[str(i)]["large" if V[str(i)]["large"][1]<=1920 else "medium"][0],f"px/o/v{i}.mp4") for i in vi]
with cf.ThreadPoolExecutor(5) as ex: list(ex.map(d,J))
json.dump([dict(tipo="vídeo",id=i,autor=V[str(i)]["user"],pagina=V[str(i)]["page"]) for i in vi]+[dict(tipo="foto",id=i,autor=F[str(i)]["user"],pagina=F[str(i)]["page"]) for i in fo],open("px/creditos.json","w"),ensure_ascii=False)
print(len(os.listdir("px/o")),sum(os.path.getsize("px/o/"+f) for f in os.listdir("px/o"))/1e6,"MB")
