"""Traza el Rímac siguiendo el fondo del valle en el relieve real (camino de menor coste) -> datos/rimac.json"""
import sys,os,json,heapq,numpy as np,cv2;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src'));import geo
Z=11;N=256<<Z;P=lambda lo,la:(float(geo.mx(lo))*N,float(geo.my(la))*N)
x0,y0=map(int,P(-77.35,-11.45));x1,y1=map(int,P(-75.95,-12.25));h=geo.mosaic('te',Z,x0,y0,x1,y1);h=np.maximum(h,0)
pts=[(-76.19,-11.62),(-76.386,-11.76),(-76.70,-11.936),(-77.03,-12.043),(-77.142,-12.030)]   # Ticlio, San Mateo-Matucana, Chosica, puente de Lima, desembocadura
b=cv2.GaussianBlur(h,(0,0),12);val=np.clip((h-b)/60,-2,3);cost=np.exp(1.1*val)+.05
def camino(a,c):
    a=tuple(int(v) for v in(a[1]-y0,a[0]-x0));c=tuple(int(v) for v in(c[1]-y0,c[0]-x0));D={a:0};V={};q=[(0,a)]
    while q:
        d,u=heapq.heappop(q)
        if u==c:break
        if d>D[u]:continue
        for i in(-1,0,1):
            for j in(-1,0,1):
                v=(u[0]+i,u[1]+j)
                if(i or j)and 0<=v[0]<h.shape[0]and 0<=v[1]<h.shape[1]:
                    e=d+cost[v]*(i*i+j*j)**.5*(1+max(0,h[v]-h[u])*.06)
                    if e<D.get(v,1e18):D[v]=e;V[v]=u;heapq.heappush(q,(e,v))
    r=[c]
    while r[-1]!=a:r.append(V[r[-1]])
    return r[::-1]
L=[]
for a,c in zip(pts,pts[1:]):L+=camino(P(*a),P(*c))
def limpia(L):
    # quita los desvíos de ida y vuelta en los puntos de paso
    i=0;r=[]
    while i<len(L):
        j=max((j for j in range(i,min(len(L),i+260)) if abs(L[j][0]-L[i][0])+abs(L[j][1]-L[i][1])<=3),default=i);r.append(L[i]);i=max(i+1,j)
    return r
L=np.array(limpia(L),float);k=np.ones(5)/5;S=np.c_[np.convolve(np.pad(L[:,1],2,'edge'),k,'valid'),np.convolve(np.pad(L[:,0],2,'edge'),k,'valid')]
lo,la=geo.inv((S[:,0]+x0+.5)/N,(S[:,1]+y0+.5)/N);os.makedirs('datos',exist_ok=True);json.dump([[round(float(a),5),round(float(b),5)] for a,b in zip(lo[::2],la[::2])],open('datos/rimac.json','w'));print(len(lo),h[L[0].astype(int)[0],L[0].astype(int)[1]])
im=np.clip(h/20,0,255).astype(np.uint8);cv2.polylines(im,[S.astype(np.int32)],False,255,2);cv2.imwrite(geo.CACHE+'/rimac.png',im)
