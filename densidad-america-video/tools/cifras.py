"""Cifras del guion. Uso: python3 tools/cifras.py TRABAJO (también escribe data/india.json)"""
import numpy as np, json, shapely, sqlite3, h3
import sys; S=sys.argv[1]
z=np.load(S+'/data/cells.npz'); lon,lat,pop,d=z['lon'],z['lat'],z['pop'],z['d']; ar=pop/d
fs=json.load(open(S+'/data/countries10.geojson'))['features']
q=np.load(S+'/cache/nombres.npz'); N,R=q['N'],q['R']
tot=pop.sum()/1e6; print('América',tot)
c0=c=N=='Canada'; print('Canadá',pop[c].sum()/1e6)
for q in (49,48,47,46,45,44): print('  Canadá al sur de',q,pop[c&(lat<q)].sum()/pop[c].sum())
us=N=='United States of America'; print('EEUU',pop[us].sum()/1e6)
for L in (-90,-95,-98,-100): print('  EEUU al este de',L,pop[us&(lon>L)].sum()/pop[us].sum())
bos=us&(lat>38.6)&(lat<43)&(lon>-77.8)&(lat>np.interp(lon,[-77.8,-75,-73,-70.5],[38.5,38.9,40.4,41.2]))&(lat<np.interp(lon,[-77.8,-75.5,-73.5,-70.5],[39.6,40.7,41.8,43])); print('  Boston-Washington',pop[bos].sum()/1e6)
br=N=='Brazil'; print('Brasil',pop[br].sum()/1e6)
am=br&np.isin(R,['Amazonas','Pará','Acre','Rondônia','Roraima','Amapá']); print('  Amazonia (6 est.)',pop[am].sum()/1e6); 
print('  Manaus',pop[(abs(lon+60)<.35)&(abs(lat+3.05)<.3)].sum()/1e6,' estado Amazonas',pop[br&(R=='Amazonas')].sum()/1e6)
for n in ('Argentina','Chile','Peru','Colombia','Ecuador','Bolivia','Mexico','Haiti','Dominican Rep.','Cuba','Puerto Rico','Jamaica','El Salvador','Uruguay','Paraguay'): print(n,round(pop[N==n].sum()/1e6,2))
ba=(N=='Argentina')&(lon>-59.1)&(lon<-57.7)&(lat>-35.2)&(lat<-34.2); print('GBA',pop[ba].sum()/1e6, pop[ba].sum()/pop[N=='Argentina'].sum())
pat=(N=='Argentina')&(lat<-39); print('Patagonia arg',pop[pat].sum()/1e6)
print('Hispaniola',pop[np.isin(N,['Haiti','Dominican Rep.'])].sum()/1e6)
mx=N=='Mexico'; eje=mx&(lat>18.3)&(lat<21.5)&(lon>-104)&(lon<-96.5); print('Eje central MX',pop[eje].sum()/1e6,pop[eje].sum()/pop[mx].sum()); vm=mx&(lat>19)&(lat<20)&(lon>-99.4)&(lon<-98.7); print('Valle México',pop[vm].sum()/1e6)
ca=np.isin(N,['Guatemala','Belize','Honduras','El Salvador','Nicaragua','Costa Rica','Panama']); print('Centroamérica',pop[ca].sum()/1e6)
an=pop[(lat<0)]; print('hemisferio sur',an.sum()/1e6)
sa=np.isin(N,['Argentina','Chile','Peru','Colombia','Ecuador','Bolivia','Brazil','Venezuela','Guyana','Suriname','Paraguay','Uruguay'])|((N=='France')&(lat<8)); print('Sudamérica',pop[sa].sum()/1e6)
# concentracion
o=np.argsort(-d); cp=np.cumsum(pop[o])/pop.sum(); ca_=np.cumsum(ar[o]); 
for f in (.5,.9): print('mitad' if f==.5 else '90%','de América en',ca_[np.searchsorted(cp,f)],'km2')
top=[]
for j in o:
    if all(np.hypot(lon[j]-a,lat[j]-b)>.8 for a,b in top): top.append((lon[j],lat[j])); print(N[j],R[j],round(lon[j],2),round(lat[j],2),int(d[j]))
    if len(top)>=14: break
c=sqlite3.connect(S+'/data/r6.gpkg'); rows=c.execute('select h3,population from population where population>0').fetchall()
ll=np.array([h3.cell_to_latlng(r[0]) for r in rows]); P=np.array([r[1] for r in rows]); print('mundo',P.sum()/1e6, tot/P.sum()*1e6)
g=[shapely.make_valid(shapely.geometry.shape(f['geometry'])) for f in fs if f['properties']['NAME']=='India'][0]; i=np.flatnonzero((ll[:,1]>66)&(ll[:,1]<98)&(ll[:,0]>5)&(ll[:,0]<38)); g=max(shapely.get_parts(g),key=lambda p:p.area).buffer(.03); shapely.prepare(g); nn=shapely.contains_xy(g,ll[i,1],ll[i,0]); print('India continental',P[i][nn].sum()/1e6)
json.dump([[rows[j][0],rows[j][1]] for j in i[nn]],open(S+'/data/india.json','w'))
# distancia de la población de Canadá a la frontera con los 48 estados y Alaska
from scipy.spatial import cKDTree
xyz=lambda lo,la:6371*np.stack([np.cos(np.radians(la))*np.cos(np.radians(lo)),np.cos(np.radians(la))*np.sin(np.radians(lo)),np.sin(np.radians(la))],1)
ca=[shapely.geometry.shape(f['geometry']) for f in fs if f['properties']['NAME']=='Canada'][0]; ue=[shapely.geometry.shape(f['geometry']) for f in fs if f['properties']['NAME']=='United States of America'][0]
fr=shapely.intersection(shapely.boundary(shapely.make_valid(ue)),shapely.boundary(shapely.make_valid(ca)).buffer(.02)); pt=shapely.get_coordinates(shapely.segmentize(fr,.05)); pt=pt[pt[:,1]<52]
D=cKDTree(xyz(pt[:,0],pt[:,1])).query(xyz(lon[c0],lat[c0]))[0]
for r in (100,160,200,300): print('  Canadá a <',r,'km',pop[c0][D<r].sum()/pop[c0].sum())
