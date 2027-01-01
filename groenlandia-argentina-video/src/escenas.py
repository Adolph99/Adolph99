"""Tiempos (salen de public/palabras.json), cámara, vuelos y rótulos."""
import json,os,re,unicodedata,numpy as np
from scipy.interpolate import PchipInterpolator
from geometria import C,giro,v3,area_merc
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
nz=lambda s:re.sub(r'\W','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
PW=json.load(open(R+'public/palabras.json'))
def w(p,f,n=0,fin=False): q=[x for x in PW if x['f']==f and nz(x['p'])==nz(p)][n];return q['b' if fin else 'a']
def I(f): return [x for x in PW if x['f']==f][0]['a']
def Z(f): return [x for x in PW if x['f']==f][-1]['b']
DUR=Z(14)+.75
cl=lambda x:min(max(x,0.),1.)
def ss(t,a,b): x=cl((t-a)/(b-a));return x*x*x*(x*(6*x-15)+10)
def vent(t,a,b,c,d): return ss(t,a,b)*(1-ss(t,c,d))
Y=lambda la:float(np.arctanh(np.sin(np.radians(la))))
LA=lambda y:float(np.degrees(np.arcsin(np.tanh(y))))
H0=(-52.,.98,207.,.10,0.)                                  # encuadre del gancho (y del final, para que enlace)
# --- momentos
CAE1=w('tamaño',5)+.10;CAE2=w('España',6)+.42;CAE3=w('casi',13)+.05;VU=w('bajo',3)-.05;E1,E2,E3=[w('encoge',4,i) for i in range(3)]
AFT=w('catorce',11);VA=w('África.',11,0,True)+.0;VR=w('justo',13)-.15;RED=w('redonda.',8);APL=w('aplastarla',8)
K=[(0,)+H0,(I(1),-51,.97,209,.10,0),(Z(1),-47,.95,212,.10,0),(Z(2),-46,.95,214,.11,0),(E1,-50,.80,245,.14,0),(E2,-55,.42,300,.15,0),(E3+.25,-61,-.30,410,.13,0),(CAE1,-64.6,-.72,880,.06,0),(Z(5)+.1,-64,-.73,880,.06,0),
   (w('grande.',6),-51.5,-.685,800,.05,0),(CAE2-.2,-52.5,-.685,815,.05,0),(Z(6)+.25,-53,-.685,825,.05,0),(I(8)-.1,-50,.55,235,.06,0),(RED+.35,-38,Y(18),330,.0,1),(APL-.15,-30,Y(20),336,.0,1),(w('estirarla.',8)+.45,-28,.80,205,.05,0),
   (I(9)+.5,-32,.95,212,.07,0),(Z(9)-.1,-36,1.75,300,.16,0),(w('mapa',10),-34,1.0,360,.14,0),(w('mil',10)+.3,-34,Y(25),545,.16,0),(w('no',10,1)-.15,-36,Y(24),575,.14,0),(w('países.',10)-.1,-30,.94,207,.09,0),(I(11)+.3,-22,.94,207,.08,0),(VA-.1,-16,.92,214,.08,0),(AFT-.1,17,.12,470,.05,0),(Z(11)+.25,18,.11,480,.05,0),
   (w('Rusia?',12)+.3,72,.93,186,.06,0),(Z(12),72,.95,190,.06,0),(CAE3-.25,21,.15,440,.05,0),(Z(13)+.15,20,.14,452,.05,0),(I(14)+2.1,-48,.96,212,.08,0),(DUR-.02,)+H0]
K=[k for i,k in enumerate(K)];tt=np.array([k[0] for k in K]);assert (np.diff(tt)>0).all(),[(i,round(a,2)) for i,a in enumerate(tt)]
CAM_=PchipInterpolator(tt,np.array([[k[1],k[2],np.log(k[3]),k[4]] for k in K]))
def camara(t):
    a=CAM_(min(t,tt[-1]));return dict(lon=float(a[0]),y=float(a[1]),z=float(np.exp(a[2])),t=float(a[3]),k=ss(t,I(8)+.1,RED+.35)*(1-ss(t,APL-.1,w('estirarla.',8)+.45)))
HG,HA,HAF,HR,HE=(-41.5,72.),(-64.8,-37.),(18.,2.),(96.,62.),(-3.6,40.)
def ruta(P): p=PchipInterpolator([q[0] for q in P],[[q[1],Y(q[2])] for q in P]);a,b=P[0][0],P[-1][0];return lambda t:(lambda v:(float(v[0]),LA(float(v[1]))))(p(min(max(t,a),b)))
GR=ruta([(VU,*HG),(E1+.25,-46,61),(E2+.2,-54,33),(E3+.3,-60,-3),(CAE1-.5,-64.6,-37.5),(Z(5)+.05,-64.6,-37.5),(w('grande.',6),-36.5,-38.5),(Z(6)+.2,-36.5,-38.5),(I(8)-.15,*HG),(VA-.05,*HG),(AFT-.05,17,6)])
RU=ruta([(VR,*HR),(CAE3-.25,19.5,3),(Z(13)+.25,19.5,3),(I(14)+1.6,*HR)])
_G=None
def prop(t):
    """cuántas Argentinas mide Groenlandia en el mapa, a esa altura"""
    global _G
    if _G is None: import pickle;_G=pickle.load(open(C+'geo.pkl','rb'));_G['a']=area_merc(_G['ARG'])
    return area_merc(_G['GRL'],giro(HG,GR(t)))/_G['a']
def caida(t,c,h,dur=.30): x=cl((t-(c-dur))/dur);return h*(1-x*x*x)
def polvo(M,e,g,Mg,t,c,n=420,tam=1.):
    d=t-c
    if not 0<=d<.95: return []
    r=np.random.default_rng(int(c*97));b=M.G[g]['b'];i=r.integers(0,len(b),n);o=[]
    cen=M.punto(Mg@v3(*M.G[g]['c']),e)[0]
    for j in i:
        p,_=M.punto(Mg@b[j,:3],e);v=p-cen;v/=np.linalg.norm(v)+1e-6;a=r.uniform(-.9,.9);v=np.array([v[0]*np.cos(a)-v[1]*np.sin(a),v[0]*np.sin(a)+v[1]*np.cos(a)]);s=r.uniform(20,105)*tam;u=1-(1-d/.95)**3
        q=p+v*s*u+[0,-14*u*r.random()];al=.34*(1-d/.95)**1.5*min(d/.04,1)*r.uniform(.4,1);o.append((q[0],q[1],r.uniform(9,30)*(.5+.9*u)*tam**.5,al))
    return o
def estado(t,M=None):
    e=camara(t);e['osc']=.46-.14*vent(t,I(2),Z(2),E3,CAE1)+.10*vent(t,I(8),RED,I(9),Z(9))+.10*vent(t,w('para',10)-.5,w('para',10),Z(10)-1.4,Z(10));e['tis']=vent(t,RED-.1,RED+.6,Z(9)+.05,I(10)+.35)
    s=np.zeros(2)
    for c,A in((CAE1,13),(CAE2,10),(CAE3,13)):
        d=t-c
        if 0<=d<.6: s+=A*np.exp(-d*7.5)*np.array([np.sin(d*71),np.cos(d*83)])
    e['tem']=(float(s[0]),float(s[1]));fin=ss(t,I(14)+.7,I(14)+2.4);pz=[]
    # África
    a=vent(t,w('África.',11)-.45,w('África.',11)+.05,Z(11)+.35,Z(11)+.6)+vent(t,I(12)+.25,w('Parece',12)+.2,Z(13)+.2,I(14)+.7);cel=15*cl((t-AFT+.05)/.80) if t<Z(11)+.5 else 0.
    pz.append(dict(g='AFR',M=np.eye(3),h=0. if t<I(12) else 9*ss(t,w('África.',12)-.2,w('África.',12)+.2),a=a,cel=cel,br=.25*vent(t,w('África',13)-.1,w('África',13)+.1,w('África',13)+.3,w('África',13)+.8)))
    # Argentina
    g=w('Argentina?',0);a=.8+.2*ss(t,g-.2,g+.1);a*=1-ss(t,I(9)-.3,I(9)+.4);a=max(a,vent(t,w('comparar',10)-.2,w('comparar',10)+.2,I(11),I(11)+.5),.8*fin)
    pz.append(dict(g='ARG',M=np.eye(3),h=13*ss(t,g-.15,g+.15)*(1-ss(t,Z(1),I(2)))+10*ss(t,CAE1-.9,CAE1-.5)*(1-ss(t,Z(6),I(7))),a=a,br=.28*vent(t,g-.1,g+.1,g+.25,g+.9)+.35*vent(t,w('Argentina',6)-.1,w('Argentina',6)+.1,w('Argentina',6)+.3,w('Argentina',6)+.9)))
    # Groenlandia
    g=w('Groenlandia…',0);a=.8+.2*ss(t,g-.2,g+.1);a*=1-vent(t,Z(9)-.1,I(10)+.2,w('comparar',10)-.3,w('comparar',10)+.1);a*=1-ss(t,AFT+.25,AFT+.7);a=max(a,fin*.8 if t>I(14) else 0.)
    h=14*ss(t,g-.15,g+.15);h+=46*vent(t,VU-.3,VU+.3,CAE1-.3,CAE1-.29) if t<CAE1-.3 else 0
    if CAE1-.3<=t<CAE1+.05: h=24+caida(t,CAE1,36)
    elif t>=CAE1+.05: h=24+14*vent(t,Z(5),Z(5)+.3,w('grande.',6)-.4,w('grande.',6))-10*ss(t,w('grande.',6)-.4,w('grande.',6))
    if t>Z(6): h=14+30*vent(t,Z(6),Z(6)+.4,I(8)-.6,I(8)-.1)
    if t>I(8): h=10+26*vent(t,VA-.2,VA+.2,AFT-.5,AFT-.05)
    h*=1-e['k'];M1=giro(HG,GR(t)) if t<I(14) else np.eye(3);hu=vent(t,VU,VU+.4,Z(6)+.1,I(8)-.3)+vent(t,VA,VA+.3,Z(11),Z(11)+.3)
    if t>I(14): h*=1-ss(t,DUR-.6,DUR-.1)
    pz.append(dict(g='GRL',M=M1,h=h,gr=13,a=a,hueco=hu,br=.28*vent(t,g-.1,g+.1,g+.25,g+.9)+.4*vent(t,w('Groenlandia',1)-.1,w('Groenlandia',1)+.1,w('más',1),Z(1))))
    # España
    ME=giro(HE,(-65.2,-34.5));a=vent(t,CAE2-.42,CAE2-.3,Z(6)+.1,Z(6)+.5);pz.append(dict(g='ESP',M=ME,h=22+caida(t,CAE2,620,.42),gr=11,a=a))
    # Rusia
    g=w('Rusia?',12);a=vent(t,g-.25,g+.1,I(14)+1.3,I(14)+1.9);h=12*ss(t,g-.1,g+.2)+44*vent(t,VR-.1,VR+.3,CAE3-.31,CAE3-.30)
    if CAE3-.3<=t<CAE3+.05: h=14+caida(t,CAE3,42)
    elif t>=CAE3: h=14+20*vent(t,Z(13)+.1,Z(13)+.4,I(14)+.9,I(14)+1.4)
    MR=giro(HR,RU(t));pz.append(dict(g='RUS',M=MR,h=h,a=a,hueco=vent(t,VR,VR+.4,Z(13),I(14)+1.)))
    e['pz']=pz;e['granos']=[]
    if M: e['granos']=polvo(M,e,'GRL',giro(HG,GR(CAE1)),t,CAE1)+polvo(M,e,'ESP',ME,t,CAE2,260,.8)+polvo(M,e,'RUS',giro(HR,RU(CAE3)),t,CAE3)
    # rótulos: (texto, tamaño, x, y, alfa, color) con ancla en píxel o en (lon,lat)
    T=[];am,ce,bl,ro=(1.,.73,.26),(.55,.83,1.),(1,1,1),(1.,.47,.55)
    a=vent(t,w('ocho',1)-.1,w('ocho',1)+.15,I(3)+.1,I(3)+.4);n=1+7*ss(t,w('ocho',1)-.1,w('ocho',1)+.75);T.append((f'×{n:.0f}',120,(-41.5,73.5),(0,0),a,bl))
    a=vent(t,VU+.3,VU+.7,E2-.05,E2+.25);T.append((f"{prop(t):.1f}".replace('.',',')+' × Argentina' if a>0 else '',58,GR(t),(0,-1),a,am))
    a=vent(t,w('grande.',6)-.1,w('grande.',6)+.3,Z(6)+.1,Z(6)+.4)
    T+=[('Argentina',50,(-64.8,-56.4),(0,0),a,ce),('2.780.400 km²',46,(-64.8,-58.1),(0,0),a,bl),('Groenlandia',50,(-36.5,-56.4),(0,0),a,am),('2.166.086 km²',46,(-36.5,-58.1),(0,0),a,bl)]
    b=vent(t,w('sobra…',6)-.15,w('sobra…',6)+.2,Z(6)+.1,Z(6)+.4);T+=[('Le sobran 614.314 km²',54,None,(502,390),b,ce)]
    b=vent(t,CAE2-.05,CAE2+.2,Z(6)+.1,Z(6)+.4);T+=[('España: 505.990 km²',54,None,(502,450),b,ro)]
    a=vent(t,AFT-.1,AFT+.1,Z(11)+.3,Z(11)+.5);T.append((f'×{int(cl((t-AFT+.05)/.80)*14):d}',120,None,(502,405),a,bl))
    a=vent(t,w('doble',12)-.5,w('doble',12),VR,VR+.3);T.append(('×2,5',104,(92.,65.),(0,0),a,bl))
    a=vent(t,CAE3+.05,CAE3+.35,Z(13)+.1,Z(13)+.4);T+=[('África: 30,4 millones de km²',52,None,(502,395),a,am),('Rusia: 17,1 millones de km²',52,None,(502,455),a,ro)]
    a=vent(t,w('mil',10)-.1,w('mil',10)+.3,w('barcos',10),w('barcos',10)+.4);T+=[('1569',112,None,(502,420),a,am)]
    e['txt']=[x for x in T if x[4]>.01 and x[0]]
    # barco
    p0,p1=(-7.5,36.2),(-60.,16.5);a0,a1=w('sesenta',10)-.1,w('no',10,1)-.15;e['barco']=(p0,p1,ss(t,a0,a1)*.94+.03*cl((t-a0)/(a1-a0)),vent(t,a0-.9,a0-.4,w('no',10,1)-.1,w('no',10,1)+.25))
    return e
if __name__=='__main__':
    for k in 'CAE1 CAE2 CAE3 VU E1 E2 E3 AFT VA VR RED APL DUR'.split(): print(k,round(globals()[k],2))
