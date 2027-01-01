"""Mallas de los países (o grupos) como direcciones sobre la esfera -> cache/geo.pkl"""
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
# clave: (países, filtro lon/lat de las piezas que cuentan, celda, tolerancia, área mínima)
si=lambda x,y:True
GRUPOS=dict(
 GRL=(['GRL'],si,.12),ARG=(['ARG'],si,.12),
 SWE=(['SWE'],si,.08),CHL=(['CHL'],lambda x,y:x>-77,.10),
 ALA=(['USA'],lambda x,y:y>50 and (x<-129 or x>170),.10),MEX=(['MEX'],lambda x,y:x>-118.5,.10),
 ISL=(['ISL'],si,.04),CUB=(['CUB'],si,.04),
 NOF=(['NOR','FIN','ALD'],lambda x,y:y>50,.08),COL=(['COL'],lambda x,y:x>-79.5,.08),
 EUR3=(['FRA','DEU','GBR'],lambda x,y:-9<x<16 and 41<y<61.5,.06),PER=(['PER'],si,.08),
 RUS=(['RUS'],si,.22),SUR=(None,si,.18))
if __name__=='__main__':
    F=json.load(open(C+'ne10.json'))['features'];P={f['properties']['ADM0_A3']:shape(f['geometry']) for f in F};G={}
    guy=[p for p in polis(P['FRA']) if -55<p.centroid.x<-51 and 0<p.centroid.y<7]
    for k,(pa,fi,h) in GRUPOS.items():
        if pa: gs=[p for q in pa for p in polis(P[q]) if fi(p.centroid.x,p.centroid.y)]
        else: gs=polis(unary_union([P[f['properties']['ADM0_A3']].buffer(.003) for f in F if f['properties']['CONTINENT']=='South America']+[g.buffer(.003) for g in guy]));gs=[p for p in gs if p.centroid.x>-82]
        # centro: el de la masa principal, sin que moleste el antimeridiano
        m=max(gs,key=lambda p:p.area) if k in('RUS','ALA','NOF') else unary_union(gs);c=(m.centroid.x,m.centroid.y);G[k]=malla(shapely.MultiPolygon(gs),c,h,min(.0015,h/60),.00003)
        print(k,tuple(round(v,1) for v in c),f"{G[k]['area']:,.0f} km²  inflado ×{area_merc(G[k])*RT**2*1e6/G[k]['area']:.2f}",len(G[k]['tri']))
    for a,b in(('GRL','ARG'),('SWE','CHL'),('ALA','MEX'),('ISL','CUB'),('NOF','COL'),('EUR3','PER'),('RUS','SUR')): print(a,b,'en el mapa ×%.2f   real ×%.2f'%(area_merc(G[a])/area_merc(G[b]),G[a]['area']/G[b]['area']))
    pickle.dump(G,open(C+'geo.pkl','wb'))
