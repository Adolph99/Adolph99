"""Mallas de los países como direcciones sobre la esfera, y Africa repartida en 14 trozos iguales -> cache/geo.pkl"""
import os,json,pickle,numpy as np,shapely
from shapely.geometry import shape
from shapely.ops import unary_union
C=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cache','');RT=6.371008   # miles de km
def v3(lo,la): lo,la=np.radians(lo),np.radians(la);return np.stack([np.cos(la)*np.sin(lo),np.sin(la),np.cos(la)*np.cos(lo)],-1)   # lon 0 mira a +z, norte +y
def base(c):
    n=v3(*c);e=np.cross([0,1,0],n);e/=np.linalg.norm(e);return np.stack([e,np.cross(n,e),n])      # este, norte, arriba
def giro(a,b): return base(b).T@base(a)                                                            # lleva el punto a al punto b con el norte arriba
def plano(p,c): q=v3(p[...,0],p[...,1])@base(c).T;k=np.sqrt(2/(1+q[...,2]));return q[...,:2]*k[...,None]*RT
def dirs(xy,c):
    r=np.linalg.norm(xy,axis=-1)/RT;s=np.clip(r/2,-1,1);q=np.concatenate([xy/RT*np.sqrt(1-s*s)[...,None],(1-2*s*s)[...,None]],-1);return q@base(c)
def polis(g): return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>0]
def malla(geo,c,h,tol,minimo):
    V=[];T=[];B=[];n=0;tot=[]
    for p in polis(geo):
        q=shapely.transform(p,lambda a:plano(a,c)).buffer(0).simplify(tol)
        for q in polis(q):
            if q.area<minimo: continue
            tot.append(q);x0,y0,x1,y1=q.bounds;X,Y=np.meshgrid(np.arange(np.floor(x0/h),np.ceil(x1/h))*h,np.arange(np.floor(y0/h),np.ceil(y1/h))*h)
            cel=shapely.intersection(q,shapely.box(X.ravel(),Y.ravel(),X.ravel()+h,Y.ravel()+h));tr=shapely.get_parts(shapely.constrained_delaunay_triangles(cel[~shapely.is_empty(cel)]))
            a=np.array([np.array(t.exterior.coords)[:3] for t in tr if t.area>1e-9])
            if not len(a): continue
            u,inv=np.unique(np.round(a.reshape(-1,2),6),axis=0,return_inverse=True);V.append(u);T.append(inv.reshape(-1,3)+n);n+=len(u)
            for r in (q.exterior,*q.interiors): s=np.array(shapely.segmentize(r,h).coords);B.append(np.concatenate([s[:-1],s[1:]],1))
    V,T,B=map(np.concatenate,(V,T,B));f=unary_union(tot)
    return dict(c=c,v=dirs(V,c).astype('f4'),tri=T.astype('i4'),b=np.concatenate([dirs(B[:,:2],c),dirs(B[:,2:],c)],1).astype('f4'),forma=f,area=f.area*1e6)
def merc(v): return np.stack([np.arctan2(v[...,0],v[...,2]),np.arctanh(np.clip(v[...,1],-.99999,.99999))],-1)
def area_merc(g,M=np.eye(3)):
    """superficie que ocupa dibujado en Mercator (radianes²)"""
    w=g['v']@M.T;p=merc(w);m=M@v3(*g['c']);l0=np.arctan2(m[0],m[2]);p[:,0]=(p[:,0]-l0+np.pi)%(2*np.pi)-np.pi;a=p[g['tri']];return float(np.abs((a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,2,0]-a[:,0,0])*(a[:,1,1]-a[:,0,1])).sum()/2)
if __name__=='__main__':
    F=json.load(open(C+'ne10.json'))['features'];P={f['properties']['ADM0_A3']:shape(f['geometry']) for f in F}
    G=dict(GRL=malla(P['GRL'],(-41.5,72.),.12,.0015,.0002),ARG=malla(P['ARG'],(-64.8,-37.),.12,.0015,.0002),
           ESP=malla(unary_union([p for p in polis(P['ESP']) if p.centroid.y>34]),(-3.6,40.),.08,.001,.0002),
           RUS=malla(P['RUS'],(96.,62.),.22,.003,.001),AFR=malla(unary_union([P[f['properties']['ADM0_A3']].buffer(.003) for f in F if f['properties']['CONTINENT']=='Africa']),(18.,2.),.22,.003,.001))
    for k,g in G.items(): print(k,round(g['area']),'km²  inflado ×%.2f'%(area_merc(g)*RT**2*1e6/g['area']),'triángulos',len(g['tri']))
    a=area_merc(G['ARG']);print('en el mapa: Groenlandia/Argentina %.2f  Groenlandia/África %.2f  Rusia/África %.2f'%(area_merc(G['GRL'])/a,area_merc(G['GRL'])/area_merc(G['AFR']),area_merc(G['RUS'])/area_merc(G['AFR'])))
    # 14 trozos de la misma superficie (diagrama de potencia en el plano equivalente)
    g=G['AFR'];r=np.random.default_rng(3);x0,y0,x1,y1=g['forma'].bounds;q=r.uniform([x0,y0],[x1,y1],(90000,2));q=q[shapely.contains_xy(g['forma'],q)];S=q[r.choice(len(q),14,False)].copy();w=np.zeros(14)
    for i in range(900):
        d=-((q[:,None]-S)**2).sum(2)+w;j=d.argmax(1);m=np.bincount(j,minlength=14)/len(q);w+=(1/14-m)*(6 if i<500 else 2)
        if i<450: S+=.3*(np.stack([q[j==k].mean(0) if (j==k).any() else S[k] for k in range(14)])-S)
    print('trozos de África, mín y máx:',(m*14).min().round(3),(m*14).max().round(3));o=np.argsort(-S[:,1]-.25*S[:,0]);g['S']=np.c_[S,w][o].astype('f4')
    pickle.dump(G,open(C+'geo.pkl','wb'))
