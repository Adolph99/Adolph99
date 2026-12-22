import json,urllib.error,urllib.request,urllib.parse,time,re,sys
UA={"User-Agent":"FjordDocBot/1.0 (educational video; generic client)"}
def get(u,bin=False):
    for i in range(8):
        try: r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read();time.sleep(1.5);return r
        except urllib.error.HTTPError as e:
            if e.code not in (429,503): print("HTTP",e.code,u[:90],flush=True);return None
            time.sleep(int(e.headers.get("retry-after") or 30)+2)
        except Exception as e: print("ERR",e,flush=True);time.sleep(8)
def api(**k):
    k.update(format="json",action="query",maxlag=5);r=get("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(k));return json.loads(r) if r else {}
def busca(q,n=40,tipo="bitmap"):
    r=api(generator="search",gsrsearch=f"filetype:{tipo} {q}",gsrnamespace=6,gsrlimit=n,prop="imageinfo",iiprop="url|size|extmetadata|mime",iiurlwidth=1280,iiextmetadatafilter="LicenseShortName|Artist|DateTimeOriginal")
    o=[]
    for p in sorted(r.get("query",{}).get("pages",{}).values(),key=lambda p:p.get("index",0)):
        i=p["imageinfo"][0];m=i.get("extmetadata",{});o.append(dict(t=p["title"],w=i["width"],h=i["height"],d=i.get("duration"),url=i["url"],th=i.get("thumburl"),lic=m.get("LicenseShortName",{}).get("value",""),au=re.sub("<[^>]+>","",m.get("Artist",{}).get("value","")).strip()[:60],mb=round(i.get("size",0)/1e6,1)))
    return o
if __name__=="__main__":
    V={}
    for q in ["Geirangerfjord OR Geiranger","Norway fjord","Sognefjord OR Nærøyfjord OR Aurlandsfjord","Norway waterfall","Norway glacier","Norway drone aerial"]:
        for x in busca(q,40,"video"): V.setdefault(x["t"],x)
        json.dump(V,open("wm/videos.json","w"));print("V",q,len(V),flush=True)
    F={}
    for k,q in dict(paredes="Geirangerfjord cliffs",panorama="Geirangerfjord panorama",hermanas="Seven Sisters waterfall Geirangerfjord",syv="De syv søstre Geiranger",friaren="Friaren waterfall Geiranger",crucero="cruise ship Geirangerfjord",aguilas="Ørnevegen Geiranger",ornesvingen="Ørnesvingen view",dalsnibba="Dalsnibba view Geiranger",skagefla="Skageflå",aknes="Åkerneset OR Åknes Sunnylvsfjord",tafjord="Tafjord 1934",tafjord2="Tafjord village",pueblo="Geiranger village",turquesa="Norway glacier lake turquoise Lovatnet OR Oldevatnet",glaciar="Briksdalsbreen OR Nigardsbreen glacier",sogne="Sognefjord aerial",naeroy="Nærøyfjord",knivsfla="Knivsflå OR Blomberg farm Geiranger").items():
        F[k]=busca(q,30);json.dump(F,open("wm/fotos.json","w"));print("F",k,len(F[k]),flush=True)
