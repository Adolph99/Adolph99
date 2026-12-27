# ruta continental: grafo con las carreteras de Natural Earth y camino mínimo por ciudades de paso
import sys; sys.path.insert(0,'.'); import geo,json,math,heapq
from collections import defaultdict
G=defaultdict(list); r=lambda p:(round(p[0],3),round(p[1],3))
km=lambda a,b:math.hypot((a[0]-b[0])*math.cos(math.radians((a[1]+b[1])/2)),a[1]-b[1])*111.2
for f in geo.ne("ne_10m_roads"):
    g=f["geometry"]
    if not g: continue
    for l in ([g["coordinates"]] if g["type"]=="LineString" else g["coordinates"]):
        if l[0][0]>-30: continue
        pen={"Major Highway":1.,"Secondary Highway":1.1,"Beltway":1.1}.get(f["properties"]["type"],1.35)
        for a,b in zip(l,l[1:]):
            a,b=r(a),r(b); d=km(a,b)*pen; G[a].append((b,d)); G[b].append((a,d))
K=list(G); 
# une extremos separados por menos de 12 km
import numpy as np; from scipy.spatial import cKDTree
A=np.array(K); T=cKDTree(A*[.95,1]); 
for i,j in T.query_pairs(.10):
    if len(G[K[i]])==1 or len(G[K[j]])==1: d=km(K[i],K[j])*3; G[K[i]].append((K[j],d)); G[K[j]].append((K[i],d))
near=lambda p:K[T.query([p[0]*.95,p[1]])[1]]
def ruta(P):
    out=[]
    for p,q in zip(P,P[1:]):
        a,b=near(p),near(q); D={a:0}; B={}; h=[(0,a)]
        while h:
            d,u=heapq.heappop(h)
            if u==b: break
            if d>D[u]: continue
            for v,w in G[u]:
                if d+w<D.get(v,1e9): D[v]=d+w; B[v]=u; heapq.heappush(h,(d+w,v))
        else: print("SIN CAMINO",p,q); continue
        c=[b]
        while c[-1]!=a: c.append(B[c[-1]])
        c=c[::-1]; print(p,q,"km",round(sum(km(x,y) for x,y in zip(c,c[1:]))),"recta",round(km(p,q))); out+=c if not out else c[1:]
    return out
N=ruta([(-148.5,70.2),(-147.7,64.84),(-135.05,60.72),(-128.71,60.06),(-122.7,58.8),(-120.24,55.76),(-113.5,53.55),(-114.07,51.05),(-112.0,46.6),(-111.9,40.76),(-106.65,35.08),(-106.49,31.8),(-106.08,28.63),(-104.66,24.02),(-99.13,19.43),(-96.72,17.07),(-93.1,16.75),(-90.52,14.63),(-89.2,13.7),(-87.2,13.3),(-86.27,12.13),(-84.08,9.93),(-82.43,8.43),(-79.52,9.0),(-77.70,8.165)])
Z=ruta([(-76.73,8.09),(-75.57,6.25),(-76.53,3.44),(-77.28,1.21),(-78.5,-.2),(-79.0,-2.9),(-80.63,-5.2),(-79.03,-8.11),(-77.04,-12.05),(-71.54,-16.4),(-70.32,-18.48),(-70.4,-23.65),(-70.67,-33.45),(-68.84,-32.89),(-64.35,-36.6),(-65.0,-40.8),(-67.5,-45.86),(-69.22,-51.62)])+ruta([(-69.0,-52.7),(-67.7,-53.79),(-68.3,-54.8)])
json.dump({"norte":N,"sur":Z},open("../datos/panamericana_ne.json","w")); print(len(N),len(Z),N[0],N[-1],Z[0],Z[-1])

import cv2
im=np.full((1900,1400,3),40,np.uint8); P=lambda a:np.int32(np.c_[(np.array(a)[:,0]+155)*11,(80-np.array(a)[:,1])*13.5])
for c in geo.countries().values():
    for g in getattr(c[3],"geoms",[c[3]]): cv2.polylines(im,[P(np.c_[geo.inv(*np.array(g.exterior.coords).T[:2])])],True,(120,120,120),1,cv2.LINE_AA)
for a in (N,Z): cv2.polylines(im,[P(a)],False,(0,220,255),2,cv2.LINE_AA)
cv2.imwrite(sys.argv[1],im)