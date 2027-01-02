import sqlite3,json,sys,numpy as np,h3,shapely
from multiprocessing import Pool
S=sys.argv[1]
LON0,LAT0=np.radians(-80),np.radians(14); R=6371.007
def laea(lon,lat):
    l=np.radians(lon)-LON0;p=np.radians(lat)
    c=np.sin(LAT0)*np.sin(p)+np.cos(LAT0)*np.cos(p)*np.cos(l)
    k=np.sqrt(2/(1+c))
    return R*k*np.cos(p)*np.sin(l),R*k*(np.cos(LAT0)*np.sin(p)-np.sin(LAT0)*np.cos(p)*np.cos(l))
fs=json.load(open(S+'/data/countries.geojson'))['features']
G=[shapely.make_valid(shapely.geometry.shape(f['geometry'])) for f in fs]
P=[f['properties'] for f in fs]
OK=np.array([p['CONTINENT'] in('North America','South America') or p['NAME']=='France' for p in P])   # Francia: Guayana, Martinica y Guadalupe
def work(rows):
    hs=[r[0] for r in rows]; pop=np.array([r[1] for r in rows])
    ll=np.array([h3.cell_to_latlng(h) for h in hs]); lat,lon=ll.T
    # solo América: fuera Hawái, Azores, Chukotka y el resto del mundo
    box=(lon<-32)&(lon>-179.9)&~((lon<-150)&(lat<40))&~((lon<-168.9)&(lat>61))&~((lon<-105)&(lat<14))&(lat>-57)
    i=np.where(box)[0]
    if not len(i): return None
    pts=shapely.points(lon[i],lat[i])
    k=T.nearest(pts); ok=OK[k]; i=i[ok];k=k[ok]
    if not len(i): return None
    v=np.zeros((len(i),6,2),'f4')
    ar=np.zeros(len(i))
    for n,j in enumerate(i):
        b=np.array(h3.cell_to_boundary(hs[j])); 
        if len(b)!=6: b=b[np.linspace(0,len(b)-1,6).astype(int)]
        v[n]=np.stack(laea(b[:,1],b[:,0]),1); ar[n]=h3.cell_area(hs[j],'km^2')
    return v,pop[i],ar,k,lon[i],lat[i]
def init():
    global T; T=shapely.STRtree(G)
if __name__=='__main__':
    c=sqlite3.connect(S+'/data/r6.gpkg'); rows=c.execute('select h3,population from population where population>0').fetchall()
    ch=[rows[i:i+20000] for i in range(0,len(rows),20000)]
    with Pool(4,init) as p: r=[x for x in p.imap(work,ch) if x]
    v,pop,ar,k,lon,lat=[np.concatenate(a) for a in zip(*r)]
    print(len(pop),'celdas',pop.sum()/1e9,'mil M'); d=pop/ar
    print('extent',v.min((0,1)),v.max((0,1)))
    for t in (1,10,100,1000,5000,10000): print(t,(d>t).sum())
    seen=[]
    for j in np.argsort(-d):
        if all(np.hypot(lon[j]-a,lat[j]-b)>1.5 for a,b in seen):
            seen.append((lon[j],lat[j])); print(P[k[j]]['NAME'],round(lon[j],2),round(lat[j],2),int(d[j]))
        if len(seen)>=30: break
    names=np.array([p['NAME'] for p in P]); s={n:pop[names[k]==n].sum()/1e6 for n in set(names[k])}
    print(sorted(s.items(),key=lambda x:-x[1])[:12]); print(sorted(s))
    np.savez(S+'/data/cells.npz',v=v,d=d.astype('f4'),lon=lon,lat=lat,pop=pop)
