"""País y estado de cada celda. Uso: python3 src/paises.py TRABAJO → cache/nombres.npz"""
import numpy as np, json, shapely
from multiprocessing import Pool
import sys; S=sys.argv[1]
z=np.load(S+'/data/cells.npz'); lon,lat=z['lon'],z['lat']
def job(a):
    i,g=a; g=shapely.make_valid(shapely.from_wkb(g)); o=[]
    for p in shapely.get_parts(g):
        x0,y0,x1,y1=p.bounds; q=np.flatnonzero((lon>=x0)&(lon<=x1)&(lat>=y0)&(lat<=y1))
        if len(q): shapely.prepare(p); o.append(q[shapely.contains_xy(p,lon[q],lat[q])])
    return i,(np.concatenate(o) if o else np.zeros(0,int))
def asigna(fs,nom,pool):
    G=[shapely.geometry.shape(f['geometry']) for f in fs]; k=np.full(len(lon),-1)
    for i,q in pool.imap_unordered(job,[(i,shapely.to_wkb(g)) for i,g in enumerate(G)]): k[q]=i
    r=np.flatnonzero(k<0); ok=np.flatnonzero(k>=0)      # costa: la celda asignada más cercana
    from scipy.spatial import cKDTree
    X=lambda j:np.stack([lon[j]*np.cos(np.radians(lat[j])),lat[j]],1); k[r]=k[ok[cKDTree(X(ok)).query(X(r))[1]]]
    return np.array([f['properties'][nom] or '' for f in fs])[k]
if __name__=='__main__':
    c=json.load(open(S+'/data/countries10.geojson'))['features']; a=[f for f in json.load(open(S+'/data/adm1.geojson'))['features'] if f['properties']['admin'] in('United States of America','Canada','Mexico','Brazil','Argentina','Chile','Peru','Colombia')]
    with Pool(4) as p: N=asigna(c,'NAME',p); R=asigna(a,'name',p)
    np.savez(S+'/cache/nombres.npz',N=N,R=R); print(len(N),(N=='Canada').sum())
