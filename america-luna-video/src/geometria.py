"""Mallas de los países (tamaño exacto, proyección equivalente) y reparto de la Luna -> cache/geo.pkl"""
import os,json,pickle,numpy as np,shapely
from shapely.geometry import shape,box,Polygon
from shapely.ops import unary_union
from scipy.optimize import linear_sum_assignment
from scipy.spatial import cKDTree
from concurrent.futures import ThreadPoolExecutor
C=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cache','');RT,RL=6.371,1.7374   # miles de km
F={f['properties']['ADM0_A3']:f for f in json.load(open(C+'ne10.json'))['features']}
DIEZ='CAN USA BRA ARG MEX PER COL BOL VEN PRY'.split();CAM='GTM BLZ HND SLV NIC CRI PAN'.split()
AM=[k for k,f in F.items() if f['properties']['CONTINENT'] in('North America','South America')]
# superficie oficial en km² (ONU / institutos nacionales; EE. UU. sin aguas costeras)
KM2=dict(CAN=9984670,USA=9525067,BRA=8515767,ARG=2780400,MEX=1964375,PER=1285216,COL=1141748,BOL=1098581,VEN=916445,PRY=406752);LUNA=37932330
def v3(lo,la): lo,la=np.radians(lo),np.radians(la);return np.stack([np.cos(la)*np.sin(lo),np.sin(la),np.cos(la)*np.cos(lo)],-1)   # lon 0 mira a +z, norte +y
def base(c):
    n=v3(*c);e=np.cross([0,1,0],n);e/=np.linalg.norm(e);return np.stack([e,np.cross(n,e),n])      # este, norte, arriba
def plano(p,c,R=RT):
    q=v3(p[...,0],p[...,1])@base(c).T;k=np.sqrt(2/(1+q[...,2]));return q[...,:2]*k[...,None]*R
def curva(xy,k):
    """plano equivalente -> esfera de curvatura k (0 = plano); conserva el área"""
    r=np.linalg.norm(xy,axis=-1);s=np.clip(r*k/2,-1,1);co=np.sqrt(1-s*s);return np.concatenate([xy*co[...,None],-(r*s)[...,None]],-1)
def polis(g): return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>0]
def pieza(claves,c,h,tol,quita=None,mueve=None,minimo=.0006):
    """malla de un grupo de países en el plano equivalente centrado en c: vértices, triángulos, lon/lat, borde"""
    V=[];LL=[];T=[];K=[];B=[];BL=[];n=0;tot=[]
    for ik,k in enumerate(claves):
        for p in polis(shape(F[k]['geometry'])):
            x,y=p.representative_point().coords[0]
            if quita and quita(k,x,y): continue
            f=lambda a:plano(a,c)
            q=shapely.transform(p,f).buffer(0);q=q.simplify(tol)
            if q.area<minimo: continue
            d=np.array(mueve(k,x,y)) if mueve else np.zeros(2)
            for q in polis(q):
                tot.append(shapely.transform(q,lambda a:a+d));x0,y0,x1,y1=q.bounds;gx=np.arange(np.floor(x0/h),np.ceil(x1/h));gy=np.arange(np.floor(y0/h),np.ceil(y1/h));X,Y=np.meshgrid(gx*h,gy*h)
                cel=shapely.intersection(q,shapely.box(X.ravel(),Y.ravel(),X.ravel()+h,Y.ravel()+h));tr=shapely.get_parts(shapely.constrained_delaunay_triangles(cel[~shapely.is_empty(cel)]))
                a=np.array([np.array(t.exterior.coords)[:3] for t in tr if t.area>1e-9])
                if not len(a): continue
                ar=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,2,0]-a[:,0,0])*(a[:,1,1]-a[:,0,1]);a[ar<0]=a[ar<0][:,::-1]
                u,inv=np.unique(np.round(a.reshape(-1,2),6),axis=0,return_inverse=True);V.append(u+d);LL.append(u);T.append(inv.reshape(-1,3)+n);K.append(np.full(len(u),ik));n+=len(u)
                for r in (q.exterior,*q.interiors):
                    s=np.array(shapely.segmentize(r,h).coords);B.append(np.concatenate([s[:-1],s[1:]],1)+np.r_[d,d]);BL.append(np.concatenate([s[:-1],s[1:]],1))
    V,LL,T,K,B,BL=map(np.concatenate,(V,LL,T,K,B,BL))
    def dirs(xy): return (curva(xy,1/RT)+[0,0,RT])@base(c)/RT      # dirección real en la Tierra
    return dict(claves=list(claves),c=c,xy=V.astype('f4'),ll=dirs(LL).astype('f4'),tri=T.astype('i4'),pais=K.astype('i4'),b=B.astype('f4'),bl=np.concatenate([dirs(BL[:,:2]),dirs(BL[:,2:])],1).astype('f4'),area=sum(p.area for p in tot),forma=unary_union(tot))
def una(a): 
    k,arg=a;return k,pieza(**arg)
def fib(n):
    i=np.arange(n)+.5;y=1-2*i/n;f=i*np.pi*(3-5**.5);r=np.sqrt(1-y*y);return np.stack([r*np.sin(f),y,r*np.cos(f)],-1)
def reparto(sitios,pesos,it=700):
    P=fib(60000);S=sitios.copy();w=np.zeros(len(S))
    for i in range(it):
        d=P@S.T+w;a=d.argmax(1);m=np.bincount(a,minlength=len(S))/len(P);w+=(pesos-m)*(1.2 if i<400 else .35);w-=w.mean()
        if i<330 and i%3==0:
            c=np.stack([P[a==j].mean(0) if (a==j).any() else S[j] for j in range(len(S))]);c/=np.linalg.norm(c,axis=1)[:,None];S=S+.25*(c-S);S/=np.linalg.norm(S,axis=1)[:,None]
    return S,w,P,a,m
def transporte(p,P,cel,sitio,rng):
    """lleva cada vértice del país a su sitio dentro de la celda sin cambiar superficies (transporte óptimo)"""
    n=min(1800,len(cel));x0,y0,x1,y1=p['forma'].bounds;q=np.zeros((0,2))
    while len(q)<n: a=rng.uniform([x0,y0],[x1,y1],(n*6,2));q=np.concatenate([q,a[shapely.contains_xy(p['forma'],a)]])
    q=q[:n];D=(curva(q,1/RL)+[0,0,RL])/RL@base_v(sitio);Z=cel[rng.choice(len(cel),n,False)];i,j=linear_sum_assignment(-(D@Z.T));Y=Z[j]
    t=cKDTree(D);dd,ii=t.query(D,14);Y=Y[ii].mean(1)*.6+Y*.4                    # suaviza
    def lleva(xy):
        d=(curva(xy,1/RL)+[0,0,RL])/RL@base_v(sitio);e,k=t.query(d,10);w=1/(e+.012)**2;w/=w.sum(1)[:,None];y=(Y[k]*w[...,None]).sum(1)+.5*(d-(D[k]*w[...,None]).sum(1));return y/np.linalg.norm(y,axis=1)[:,None]
    return lleva
def base_v(n):
    e=np.cross([0,1,0],n);e/=np.linalg.norm(e);return np.stack([e,np.cross(n,e),n])
if __name__=='__main__':
    usa=lambda k,x,y:y<24 or (x<-172 or x>0);ala=lambda k,x,y:(2.35,-1.15) if x<-129 else (0,0)
    J=dict(CAN=dict(claves=['CAN'],c=(-95,60),h=.13,tol=.004),USA=dict(claves=['USA'],c=(-98.5,39.5),h=.13,tol=.004,quita=usa,mueve=ala),BRA=dict(claves=['BRA'],c=(-53,-11),h=.13,tol=.004),
      ARG=dict(claves=['ARG'],c=(-65,-36),h=.12,tol=.003),MEX=dict(claves=['MEX'],c=(-102,24),h=.12,tol=.003),PER=dict(claves=['PER'],c=(-75,-9.5),h=.1,tol=.003),COL=dict(claves=['COL'],c=(-73,4),h=.1,tol=.003),BOL=dict(claves=['BOL'],c=(-64.7,-16.7),h=.1,tol=.003),VEN=dict(claves=['VEN'],c=(-66,7),h=.1,tol=.003),PRY=dict(claves=['PRY'],c=(-58.4,-23.3),h=.08,tol=.002),
      CHL=dict(claves=['CHL'],c=(-71.5,-37),h=.12,tol=.003,quita=lambda k,x,y:x<-77),CAM=dict(claves=CAM,c=(-85.5,13),h=.08,tol=.0015,minimo=.0001),ESP=dict(claves=['ESP'],c=(-3.6,40.2),h=.06,tol=.001,quita=lambda k,x,y:y<35.9,minimo=.0001),
      AME=dict(claves=[k for k in AM],c=(-82,12),h=.2,tol=.008,minimo=.0008,quita=lambda k,x,y:x>0 or x<-172 or (k=='USA' and x<-150 and y<30)))
    with ThreadPoolExecutor(4) as ex: G=dict(ex.map(una,J.items()))
    # sitios: los tres grandes a la vista desde el frente; el hueco final queda en el centro de los pequeños
    pes=np.array([KM2[k] for k in DIEZ]);hueco=LUNA-pes.sum();pes=np.r_[pes,hueco]/LUNA
    ini=np.array([[-.15,.95,.35],[-.9,-.25,.35],[.55,-.35,.75],[.6,.2,-.75],[-.35,.05,-.95],[.95,.25,.05],[.6,-.8,-.1],[.25,-.45,-.85],[-.3,-.75,-.55],[.3,-.1,-.95],[.45,-.2,-.9]],float);ini/=np.linalg.norm(ini,axis=1)[:,None]
    S,w,P,a,m=reparto(ini,pes);print('error de superficie, puntos %:',np.round((m-pes)*100,3));rng=np.random.default_rng(3)
    for j,k in enumerate(DIEZ):
        p=G[k];cel=P[a==j];ce=cel.mean(0);ce/=np.linalg.norm(ce);f=transporte(p,P,cel,ce,rng);p['sitio']=ce;p['luna']=f(p['xy']).astype('f4');p['bluna']=np.concatenate([f(p['b'][:,:2]),f(p['b'][:,2:])],1).astype('f4')
    # España: distancia al borde para las 75 copias
    import cv2;n=512;L=.75;e=max(polis(G['ESP']['forma']),key=lambda q:q.area);u=(np.arange(n)+.5)/n*2*L-L;X,Y=np.meshgrid(u,u);i=shapely.contains_xy(e,X,Y).astype(np.uint8);d=(cv2.distanceTransform(1-i,cv2.DIST_L2,5)-cv2.distanceTransform(i,cv2.DIST_L2,5))*2*L/n
    pickle.dump(dict(G=G,S=S,w=w,pes=pes,esp=d.astype('f4'),AM=AM),open(C+'geo.pkl','wb'))
    for k,p in G.items(): print(k,len(p['xy']),len(p['tri']),'área',round(p['area']*1e6),'radio',round(float(np.linalg.norm(p['xy'],axis=1).max()),2))
    print('hueco km²',hueco,'sitios',np.round(S,2).tolist())
