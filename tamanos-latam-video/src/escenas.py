"""Siete comparaciones al ritmo de la música (84 pulsos por minuto, compás de 2,857 s). Cada país del norte cae cada dos compases; la música estalla en los dos últimos."""
import os,pickle,numpy as np
from scipy.interpolate import PchipInterpolator
from geometria import C,giro,v3,area_merc
cl=lambda x:min(max(x,0.),1.)
def ss(t,a,b): x=cl((t-a)/(b-a));return x*x*x*(x*(6*x-15)+10)
def vent(t,a,b,c,d): return ss(t,a,b)*(1-ss(t,c,d))
Y=lambda la:float(np.arctanh(np.sin(np.radians(la))))
LA=lambda y:float(np.degrees(np.arcsin(np.tanh(y))))
CO=240/84;DUR=48.5;G_=pickle.load(open(C+'geo.pkl','rb'))
# norte, sur, instante en que cae, km² norte, km² sur, rótulos, destino, encuadre del mapa (lon,y,z), encuadre final (lon,y,z), polvo
P=[('GRL','ARG',CO*2,2166086,2780400,'Groenlandia','Argentina',(-64.8,-37.),(-52,.90,186),(-64.6,-.70,800),1),
   ('SWE','CHL',CO*4,450295,756102,'Suecia','Chile',(-70.6,-34.),(-29,.33,255),(-70.5,-.73,790),0),
   ('ALA','MEX',CO*6,1723337,1964375,'Alaska','México',(-101.5,24.5),(-127,1.03,470),(-102.,.43,1060),0),
   ('ISL','CUB',CO*8,103000,109884,'Islandia','Cuba',(-79.3,21.9),(-49,.96,530),(-79.5,.37,2500),0),
   ('EUR3','PER',CO*10,1152327,1285216,'Francia + Alemania + Reino Unido','Perú',(-74.6,-8.6),(-34,.46,440),(-74.8,-.16,1750),0),
   ('NOF','COL',CO*12,723662,1141748,'Noruega + Finlandia','Colombia',(-70.3,5.),(-24,1.30,300),(-71.8,.085,1560),1),
   ('RUS','SUR',CO*14,17098246,17840000,'Rusia','Sudamérica','',(56,.80,168),(-59.,-.44,505),1)]
P[6]=P[6][:7]+((-59.,-21.),)+P[6][8:]
LP=[0.]+[p[2] for p in P];VU=[2.35,1.85,1.8,1.8,1.9,1.9,2.5]            # cuánto dura cada bajada
K=[(0.,-52,Y(0)*0+.90,184,.08)]
for i,p in enumerate(P):
    L=p[2];a=LP[i]+2.25;m=p[8];f=p[9]
    if i: K+=[(a,*[P[i-1][9][0],P[i-1][9][1],P[i-1][9][2]*1.03],.05),(a+.95,*m,.07)]
    v=L-VU[i];K+=[(v,m[0],m[1],m[2]*1.02,.08),(v+(L-.12-v)*.5,m[0]+(f[0]-m[0])*.58,m[1]+(f[1]-m[1])*.68,m[2]*(f[2]/m[2])**.42,.07),(L-.12,f[0],f[1],f[2],.05)]
K+=[(P[6][2]+2.9,P[6][9][0],P[6][9][1],P[6][9][2]*1.03,.05),(DUR-.9,-52,.90,183,.08),(DUR,-52,.90,184,.08)]
tt=np.array([k[0] for k in K]);assert (np.diff(tt)>0).all(),tt
CAM_=PchipInterpolator(tt,np.array([[k[1],k[2],np.log(k[3]),k[4]] for k in K]))
def camara(t): a=CAM_(min(t,DUR));return dict(lon=float(a[0]),y=float(a[1]),z=float(np.exp(a[2])),t=float(a[3]),k=0.)
def centro(p,t):
    L=p[2];i=P.index(p);a,b=G_[p[0]]['c'],p[7];x=cl((t-(L-VU[i]))/(VU[i]-.42));x=x*x*(3-2*x);return (a[0]+(b[0]-a[0])*x**1.25,LA(Y(a[1])+(Y(b[1])-Y(a[1]))*x))
AM=[area_merc(G_[p[1]]) for p in P]
def veces(i,t):
    """cuántas veces el país del sur ocupa en el mapa; nunca baja de la proporción real"""
    p=P[i];return max(area_merc(G_[p[0]],giro(G_[p[0]]['c'],centro(p,t)))/AM[i],p[3]/p[4])
def polvo(M,e,g,Mg,t,c,n=420):
    d=t-c
    if not 0<=d<.9: return []
    r=np.random.default_rng(int(c*97));b=M.G[g]['b'];o=[];cen=M.punto(Mg@v3(*M.G[g]['c']),e)[0]
    for j in r.integers(0,len(b),n):
        p,_=M.punto(Mg@b[j,:3],e);v=p-cen;v/=np.linalg.norm(v)+1e-6;a=r.uniform(-.9,.9);v=np.array([v[0]*np.cos(a)-v[1]*np.sin(a),v[0]*np.sin(a)+v[1]*np.cos(a)]);u=1-(1-d/.9)**3;q=p+v*r.uniform(20,105)*u+[0,-14*u*r.random()];o.append((q[0],q[1],r.uniform(9,30)*(.5+.9*u),.34*(1-d/.9)**1.5*min(d/.04,1)*r.uniform(.4,1)))
    return o
def num(n): return f'{n:,}'.replace(',','.')
def estado(t,M=None):
    e=camara(t);e.update(osc=.98,st=1.38,sm=1.,om=1.,tis=0.,granos=[]);s=np.zeros(2);pz=[];T=[]
    for i,p in enumerate(P):
        L=p[2];d=t-L
        if p[10] and 0<=d<.55: s+=13*np.exp(-d*7.5)*np.array([np.sin(d*71),np.cos(d*83)])
        ent=LP[i]+2.55 if i else -1.;sal=L+2.35 if i<6 else L+3.;a=(vent(t,ent,ent+.5,sal,sal+.5) if i else 1-ss(t,sal,sal+.5));v=L-VU[i]
        if i==0: a=max(a,ss(t,DUR-1.8,DUR-.9))                              # el final enlaza con el principio
        if a<.005: continue
        g=p[0];fin=i==0 and t>20;M1=np.eye(3) if fin else giro(G_[g]['c'],centro(p,t));x=cl((t-(L-.28))/.28)
        h=0. if fin else 14*ss(t,v-.5,v-.1)+44*ss(t,v-.1,v+.5) if t<L-.28 else 24+34*(1-x**3)
        pz.append(dict(g=p[1],M=np.eye(3),h=0. if fin else 10*ss(t,L-1.1,L-.7),a=a,br=.22*vent(t,L,L+.12,L+.3,L+.9)))
        pz.append(dict(g=g,M=M1,h=h,gr=13,a=a,hueco=0. if fin else a*ss(t,v,v+.4),br=0.))
        if M and p[10] and not fin: e['granos']+=polvo(M,e,g,M1,t,L)
        # rótulos: primero lo que parece, con el número bajando; al caer, lo real
        b=vent(t,(ent+.25 if i else 2.25),(ent+.55 if i else 2.55),L-.16,L-.02)
        if b>.01: T.append(('mapa',b,p[5],p[6],f'{veces(i,t):.1f}'.replace('.',',')))
        b=vent(t,L+.02,L+.22,sal-.1,sal+.25)
        if b>.01 and not fin: T.append(('real',b,(('Toda ' if i==6 else '')+p[6],num(p[4])),(p[5],num(p[3])),None))
    T+=[x for x in [('frase',1-ss(t,1.95,2.25),'El mapa te mintió','toda la vida',None),('frase',ss(t,DUR-3.,DUR-2.6)*(1-ss(t,DUR-.25,DUR)),'¿Qué país bajamos','en el próximo?',None)] if x[1]>.01]
    e['tem']=(float(s[0]),float(s[1]));e['pz']=pz;e['txt']=T;return e
