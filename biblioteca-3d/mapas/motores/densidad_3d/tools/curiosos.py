import numpy as np,json
import sys; S=sys.argv[1]; z=np.load(S+'/data/cells.npz'); lon,lat,pop,d=z['lon'],z['lat'],z['pop']/1e6,z['d']; ar=z['pop']/d; q=np.load(S+'/cache/nombres.npz'); N,R=q['N'],q['R']; T=pop.sum()
p=lambda m:round(pop[m].sum(),3)
def r(lo,la,km):
    a,b,c,e=map(np.radians,(lon,lat,lo,la)); return 6371*2*np.arcsin(np.sqrt(np.sin((b-e)/2)**2+np.cos(b)*np.cos(e)*np.sin((a-c)/2)**2))<km
ca,us=N=='Canada',N=='United States of America'
for n in ('Nunavut','Yukon','Northwest Territories'): print(n,p(ca&(R==n)))
print('Alaska',p(us&(R=='Alaska')),'California',p(us&(R=='California')),'Groenlandia',p(N=='Greenland'))
print('Canadá sur de Seattle 47.6',p(ca&(lat<47.6))/p(ca),'| Canadá total',p(ca))
print('Boston-Washington',p(us&(lat>38.6)&(lat<43)&(lon>-77.8)&(lat>np.interp(lon,[-77.8,-75,-73,-70.5],[38.5,38.9,40.4,41.2]))&(lat<np.interp(lon,[-77.8,-75.5,-73.5,-70.5],[39.6,40.7,41.8,43]))))
pa=N=='Paraguay'; print('Paraguay oeste del río',p(pa&(lon<np.interp(lat,[-27.5,-25.3,-23.4,-22,-19],[-58.6,-57.7,-57.45,-57.95,-58.1])))/p(pa))
pe=N=='Peru'; print('Lima 60km',p(pe&r(-77.03,-12.05,60)),p(pe&r(-77.03,-12.05,60))/p(pe)); print('Montevideo 40km',p((N=='Uruguay')&r(-56.17,-34.87,40))/p(N=='Uruguay'))
print('Santiago 60km',p((N=='Chile')&r(-70.65,-33.45,60))/p(N=='Chile'),'Ciudad de México 60km',p(r(-99.1,19.4,60)),'São Paulo 60km',p(r(-46.63,-23.55,60)),'NY 60',p(r(-73.95,40.75,60)))
print('hemisferio sur %',pop[lat<0].sum()/T); o=np.argsort(lat); print('latitud mediana',lat[o][np.searchsorted(np.cumsum(pop[o]),T/2)])
print('El Alto-La Paz 25km',p(r(-68.17,-16.5,25))); print('Haití',p(N=='Haiti'),'RD',p(N=='Dominican Rep.'))
sf=np.isin(R,['Amazonas'])&(N=='Brazil'); print('estado Amazonas, Manaus',p(r(-60,-3.05,40))/p(sf))
# el círculo pequeño con más gente; mitad de América en qué % del suelo
for n,lo,la in (('Bogotá',-74.1,4.65),('N. York',-73.95,40.75),('CDMX',-99.1,19.4),('São Paulo',-46.63,-23.55),('Lima',-77.03,-12.05),('B. Aires',-58.45,-34.63)): print(n,[p(r(lo,la,k)) for k in (10,15,20,30)])
o=np.argsort(-d); c=np.cumsum(pop[o])/T; a=np.cumsum(ar[o]); print('mitad en km2',a[np.searchsorted(c,.5)], 'de 42,5 M km2:',a[np.searchsorted(c,.5)]/42.5e6)
