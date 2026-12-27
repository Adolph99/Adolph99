"""Tiempos (salen de public/palabras.json), cámara y qué hace cada país en cada momento."""
import json,os,re,unicodedata,numpy as np
from scipy.spatial.transform import Rotation as R,Slerp
from geometria import RT,RL,base,base_v,v3,DIEZ,KM2,LUNA
from motor import D
PW=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public','palabras.json')))
nz=lambda s:re.sub(r'\W','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
def w(f,p,b=False): q=[x for x in PW if x['f']==f and nz(x['p'])==nz(p)][0];return q['b' if b else 'a']
def ini(f): return [x for x in PW if x['f']==f][0]['a']
def fin(f): return [x for x in PW if x['f']==f][-1]['b']
DUR=fin(max(x['f'] for x in PW))+.55
cl=lambda x,a=0.,b=1.:float(min(max(x,a),b))
def ss(t,a,b): x=cl((t-a)/(b-a));return x*x*(3-2*x)
def es(x): x=cl(x);return x*x*x*(x*(6*x-15)+10)
def eo(x): x=cl(x);return 1-(1-x)**3
def ei(x): x=cl(x);return x*x*x
def keys(t,K):
    """K: [(t, valor)], con parada suave en cada clave"""
    if t<=K[0][0]: return K[0][1]
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<b: return u+(v-u)*es((t-a)/(b-a))
    return K[-1][1]
import pickle
from geometria import C,fib
_d=pickle.load(open(C+'geo.pkl','rb'));G,S=_d['G'],_d['S'];SI={k:G[k]['sitio'] for k in DIEZ};_p=fib(60000);HU=_p[(_p@S.T+_d['w']).argmax(1)==10].mean(0);HU/=np.linalg.norm(HU)
# ---- momentos
CA0,CA1=w(2,'Canadá')-.12,w(3,'envuelve')+.35
US0,US1=w(4,'Estados')-.15,w(4,'va')+.12
BR0,BR1=w(5,'Brasil')-.25,w(5,'setenta')+.02
SIETE=[(k,w(7,n)-.22,w(7,n)+.62) for k,n in zip(DIEZ[3:],['Argentina','México','Perú','Colombia','Bolivia','Venezuela','Paraguay'])]
CH0,CHI=w(9,'Chile')-.2,w(9,'cabe')+.02
CM0,CMI=w(10,'Centroamérica')-.25,w(10,'Tampoco')+.08
E0=ini(11);H0=ini(12);H1=w(12,'llegado')+.15;H2=w(12,'cabría');H3=w(12,'veces',True);T0=ini(13);EI=w(13,'no')+.12;EI2=w(13,'una')+.1
L0=ini(14);A0=ini(15);Z0=ini(16)
ATERRIZA={'CAN':CA1,'USA':US1,'BRA':BR1,**{k:b for k,a,b in SIETE}}
FB0=fib(75)[37]
# ---- giros de la Tierra y de la Luna
ET=[(0,(-84,10)),(1.3,(-86,20)),(CA0-.1,(-95,38)),(CA1+.6,(-95,38)),(US0-.3,(-98,30)),(US1,(-98,30)),(BR0-.15,(-58,-2)),(BR1+.5,(-58,-2)),(SIETE[0][1]-.1,(-66,-34)),(SIETE[1][1]+.1,(-104,-20)),(SIETE[2][1],(-74,-34)),(SIETE[-1][1],(-64,-42)),(fin(7)+.6,(-64,-42)),(CH0-.1,(-70,-34)),(CHI,(-70,-34)),(CM0+.0,(-84,2)),(CMI,(-84,2)),(E0+.12,(-4,34)),(L0+.2,(-4,30)),(A0-.25,(-82,12)),(Z0,(-82,12)),(Z0+1.2,(-60,5)),(DUR,(-40,8))]
ET=[(a,np.array(b,float)) for a,b in ET]
def frente(n,gx=0,gy=0): n=np.asarray(n,float);return R.from_euler('yx',[gy,gx],degrees=True)*R.from_matrix(base_v(n/np.linalg.norm(n)))
mz=lambda *k:sum(SI[q]*p for q,p in k)
LU=[(0,frente((.1,.15,1))),(CA0,frente(mz(('CAN',1),('BRA',.45)))),(CA1+.55,frente(mz(('CAN',1),('BRA',.55)))),(w(3,'cuarta')-.1,frente(mz(('CAN',.15),('BRA',-.9),('USA',.25)))),(fin(3)+.1,frente(mz(('USA',1),('CAN',.55)))),(US1+.15,frente(mz(('USA',1),('CAN',.50)))),(BR0+.1,frente(mz(('BRA',1),('CAN',.45),('USA',.35)))),(BR1+.3,frente(mz(('BRA',1),('CAN',.55),('USA',.35)))),(ini(6)+.1,frente(mz(('BRA',1),('CAN',.75),('USA',.7)))),(fin(6)-.05,frente(mz(('ARG',1),('CAN',.5))))]
for k,a,b in SIETE: LU.append((b-.12,frente(SI[k]+.35*HU+np.array([0,.12,0]))))
LU+=[(fin(8),frente(HU+.1*SI['PER'])),(H0,frente(HU+.1*SI['PER'])),(H0+.4,frente(FB0+[0,.1,0])),(H2,frente(FB0+[0,.1,0])),(H3-.1,frente(FB0+[0,.1,0],0,80)),(T0+.45,frente(HU,4,0)),(L0-.02,frente(HU,4,-4)),(L0+.65,R.from_euler('z',90,degrees=True)),(Z0+.05,R.from_euler('z',90,degrees=True)),(Z0+.75,frente(mz(('CAN',.8),('USA',.9),('BRA',.9)))),(DUR,frente(mz(('CAN',.6),('USA',.5),('BRA',1.)),0,-3))]
def luna(t):
    for (a,u),(b,v) in zip(LU,LU[1:]):
        if t<b: return Slerp([0,1],R.concatenate([u,v]))(es((t-a)/(b-a))).as_matrix() if t>a else u.as_matrix()
    return LU[-1][1].as_matrix()
# ---- cámara: zoom y sitio de la Luna en la pantalla
def enT(x,y,z,Mp=(4.5,10.)): return np.array([np.log(z),x+Mp[0]*z,y-Mp[1]*z])
OV=np.array([np.log(50),706,508]);CU=np.array([np.log(190),502,772]);ME=np.array([np.log(92),640,560]);CP=np.array([np.log(48.5),786,700])
CK=[(0,enT(520,960,185)),(.30,enT(520,962,176)),(1.85,OV),(CA0+.3,OV),(CA1+.35,CU),(fin(3)-.35,CU+[.03,0,0]),(US0+.05,OV),(US0+.45,OV),(US1+.45,CU+[-.12,0,0]),(BR0-.25,CU+[-.12,0,0]),(BR0+.2,ME),(BR0+.35,ME),(BR1+.5,CU),(fin(6)-.1,CU),(SIETE[0][1]+.15,ME),(SIETE[-1][2]-.1,ME+[.06,0,0]),(ini(8)+.35,CU),(fin(8)-.1,CU),(CH0+.1,ME),(CMI+.45,ME+[.04,0,0]),(E0+.10,enT(502,790,300)),(H0-.12,enT(502,800,312)),(H0+.75,CU),(T0+.1,CU+[.03,0,0]),(EI-.15,CU+[.12,0,0]),(EI2+.25,CU+[.14,0,0]),(L0+.85,CP-[0,CP[1]-502,0]),(A0-.45,CP-[0,CP[1]-502,0]),(A0+.25,CP),(Z0-.05,CP),(Z0+.75,CU),(DUR,CU+[.05,0,0])]
def camara(t):
    # entre un sitio de la Tierra y la Luna se interpola el punto de la Luna con el mismo ritmo que el zoom
    for (a,u),(b,v) in zip(CK,CK[1:]):
        if t<b:
            if t<=a: return u
            s=es((t-a)/(b-a));z=u[0]+(v[0]-u[0])*s;q=s
            if abs(v[0]-u[0])>.3: q=(np.exp(z)-np.exp(u[0]))/(np.exp(v[0])-np.exp(u[0]));q=.5*q+.5*s
            return np.r_[z,u[1:]+(v[1:]-u[1:])*q]
    return CK[-1][1]
IMP=[(CA1,1.,.42),(BR1,.9,.40),(EI,1.,.34)]                     # solo tres golpes con polvo y temblor
def mira(ax=0,ay=0,az=0): return R.from_euler('xyz',[ax,ay,az],degrees=True).as_matrix()
def mezc(A,B,s): return Slerp([0,1],R.from_matrix(np.stack([A,B])))(cl(s)).as_matrix()
def bez(a,b,c,s): return a*(1-s)**2+2*b*s*(1-s)+c*s*s
def en_tierra(g,Qe): return Qe@base(G[g]['c']).T,Qe@v3(*G[g]['c'])*RT
def estado(t):
    Qe=base(tuple(keys(t,ET)));Qm=luna(t);z,mx,my=camara(t);z=float(np.exp(z));sub=30*(ss(t,L0+.05,L0+.95)-ss(t,Z0,Z0+.7));Mp=np.array([4.5,10+sub,0.])
    e=dict(Qe=Qe,Qm=Qm,Mp=Mp,z=z,cx=Mp[0]-(mx-502)/z,cy=Mp[1]-(960-my)/z,lleno=[0.]*11,rojo=0.,esp=0.,espm=0.,verL=1.,polvo=0.,tinte={},huella=[],abre=0.,lam=[],granos=[],rot=[],cont=None)
    for ti,f,am in IMP:
        a=t-ti
        if 0<=a<.62: k=np.exp(-a*7)*f*11/z;e['cx']+=k*np.sin(a*71);e['cy']+=k*np.cos(a*57)*.8
        if 0<=a<1.25: e['polvo']=max(a/1.25,.001);e['polvoS']=am
    # colores del arranque y del continente
    a=1-ss(t,2.0,2.7);e['tinte']['*']=a*.95
    e['tinte']['ESP']=0.;ult=[]
    limpio=ss(t,H0-.05,H0+.4)-ss(t,T0-.05,T0+.35);seco=ss(t,L0-.02,L0+.4)-ss(t,Z0+.35,Z0+.75);dis=max(limpio,seco)
    def hueco(k,t0,cuanto=1.): 
        s=ss(t,t0+.03,t0+.2);
        if s>0: e['tinte'][k]=-s if t>t0+.05 else e['tinte'].get(k,a*.95)
    def huella(g,t0): e['huella'].append((g,ss(t,t0,t0+.15)*(1-ss(t,t0+.7,t0+1.5))))
    def granos(g,t0,n=130):
        u=t-t0
        if not 0<u<1.3: return
        r=np.random.default_rng(len(g)*7+ord(g[0]));b=G[g]['bl'];p=b[r.integers(0,len(b),n),:3]@Qe.T*(RT+.05);v=p/RT*r.uniform(.3,1.7,(n,1))+r.normal(0,.55,(n,3));q=p+v*eo(u/1.3)*1.3;ta=r.uniform(1.5,5,n)*(z/60)**.4;e['granos']+=np.c_[q,ta,np.full(n,.95*(1-u/1.3))].tolist()
    N=len(DIEZ)
    for j,k in enumerate(DIEZ):
        t0,t1=(CA0,CA1) if j==0 else (US0,US1) if j==1 else (BR0,BR1) if j==2 else SIETE[j-3][1:]
        if t<t0-.35: continue
        FE,PE=en_tierra(k,Qe)
        if t<t0:                                          # se enciende sobre el globo antes de despegar
            e['tinte'][k]=ss(t,t0-.35,t0-.05)*.95;continue
        hueco(k,t0);huella(k,t0);granos(k,t0)
        if dis>=1: continue
        u=(t-t0)/(t1-t0);FM=Qm@base_v(SI[k]).T;PM=Mp+FM[:,2]*RL;l=dict(g=k)
        if u<1:
            Fm=mira(-16,(-12 if j%2 else 10),4 if j%2 else -4);s=es(u);F_=mezc(FE,Fm,es(u/.5)) if u<.5 else mezc(Fm,FM,es((u-.5)/.5));ct=PE*.42+PM*.58+np.array([-1.6 if j<3 else -.9,1.2,7.5])
            l.update(F=F_,P=bez(PE,ct,PM,.25*u+.75*s),k0=float(np.interp(u,[0,.4,1],[1/RT,.05,.05])),k1=1/RL,frente=cl((u-.5)/.5),se=cl(u/.32),alt=.03+.15*cl(u/.15)*(1-u),gro=.13*cl(u/.1)*(1-.65*ei(u)),ond=.7*np.sin(np.pi*cl((u-.25)/.75)))
        else: l.update(F=FM,P=PM,k1=1/RL,k0=1/RL,frente=1.,alt=.022+.002*j,gro=.035)
        sig=[US1-.12,BR1-.12,BR1+.22][j] if j<3 else t1-.20
        mc=es((t-sig)/(.62 if j<3 else .5));l['mc']=mc
        if mc>0: l['alt']=(1-mc)*l['alt']+mc*(.016);l['gro']=l['gro']*(1-mc)+.02*mc;l['ba']=.75*(1-ss(mc,.5,1.))
        e['lleno'][j]=ss(mc,.72,1.)*(1-dis);l['dis']=dis
        if mc>.55: l['brillo']=.25*(1-ss(t,sig+.4,sig+1.))*(j<3)
        e['lam'].append(l)
        q=Qm@SI[k]+[0,.05,.55*(j<3)];q/=np.linalg.norm(q);n=q[2] if u>=1 else 1.;c=l['P'] if u<1 else Mp+q*1.02*RL+np.array([.06,.42,0])*(k=='USA' and t>Z0)
        e['rot'].append((k,c,ss(n,.30,.42)*ss(t,t0,t0+.15)*(1-ss(dis,0,.4))*(1. if u<1.1 else ss(z,130,175)*(1-ss(t,T0-.1,T0)+ss(t,Z0,Z0+.1))),u<1))
    # ---- los que rebotan
    def rebota(g,t0,ti,desde=None,lado=-1,esc=1.):
        FE,PE=en_tierra(g,Qe);tf=ti+.95
        if t<t0-.3 or t>tf+.5: return
        for k in G[g]['claves']:
            if t<t0: e['tinte'][k]=ss(t,t0-.3,t0-.04)*.95
            else: hueco(k,t0)
        if t<t0: return
        huella(g,t0);granos(g,t0)
        Hm=Mp+Qm@HU*RL;PI=Hm+np.array([lado*.25,-.15,.62]);u=(t-t0)/(ti-t0);Fm=mira(-14,14*lado,-5*lado)
        if u<1: s=es(u)**1.15;ct=PE*.45+PI*.55+np.array([lado*2.,.3,6.5]);l=dict(g=g,F=mezc(FE,Fm,es(u/.6)),P=bez(PE,ct,PI,s),k0=float(np.interp(u,[0,.45,1],[1/RT,.04,.02])),se=cl(u/.32),alt=.03,gro=.13*cl(u/.1))
        else:
            v=t-ti;q=eo(v/.9);l=dict(g=g,F=mira(-14-60*v,14*lado+45*v*lado,-5*lado-lado*70*v),P=PI+np.array([lado*6.8*q*(.35+v),.9*np.sin(q*2.6)-7.5*v*v,2.6*q]),k0=.02+.10*np.exp(-v*9)*np.cos(v*30),alt=.03,gro=.13)
        e['lam'].append(l);e['rot'].append((g,l['P']+[0,.95*(g=='CAM'),0],ss(t,t0,t0+.15)*(1-ss(t,ti+.25,ti+.6)),True))
    rebota('CHL',CH0,CHI);rebota('CAM',CM0,CMI)
    ro=0.
    for ti in(CHI,CMI,EI,EI2): ro=max(ro,ss(t,ti-.06,ti+.03)*(1-ss(t,ti+.3,ti+.75)))
    # ---- España
    FE,PE=en_tierra('ESP',Qe);HP=Mp+Qm@HU*RL
    if E0-.1<t<Z0+99:
        if t<E0+.28: e['tinte']['ESP']=0.
        else: e['tinte']['ESP']=-ss(t,E0+.28,E0+.4)*(1-ss(t,L0,L0+.3))
        huella('ESP',E0+.28);granos('ESP',E0+.28,90)
    if E0-.05<t<H1:
        u=cl((t-(E0+.05))/.6);A=PE+np.array([0,.05,1.5]);F1=mezc(FE,mira(-10,-14,0),es(u));P1=PE+(A-PE)*eo(u)
        l=dict(g='ESP',F=F1,P=P1,k0=1/RT*(1-u)+.03*u,se=u,alt=.012,gro=.07*eo(u))
        if t>H0-.05:
            v=cl((t-(H0-.05))/(H1-H0+.05));f0=Qm@FB0;FM=Qm@base_v(FB0).T;PM=Mp+f0*RL;s=es(v);l.update(F=mezc(F1,FM,es(v*1.1)),P=bez(A,(A+PM)/2+[-1.,0,3.],PM,s),k1=1/RL,frente=cl((v-.5)/.5))
        e['lam'].append(l);e['rot'].append(('ESP',l['P'],ss(t,E0+.1,E0+.3)*(1-ss(t,H1-.3,H1)),True))
    if H1<=t<T0+.35:
        n=1+74*ei(cl((t-H2+.15)/(H3-H2-.45)))**.62 if t>H2-.15 else 1;e['esp']=n/75*(1-ss(t,T0-.05,T0+.3));e['espm']=es((t-H3+.62)/.6);e['cont']=('×%d'%round(n),(1.,.86,.12),ss(t,H1,H1+.15)*(1-ss(t,T0-.1,T0+.05)),1+.25*np.exp(-max(t-H3+.1,0)*8)*(t>H3-.1))
    if T0-.02<t<L0+.6:
        # llega tarde, busca el hueco, topa dos veces y se queda fuera
        q0=HP+np.array([-4.4,-.9,3.]);q1=HP+np.array([-.62,-.42,.75]);q2=HP+np.array([-.10,-.02,.16]);q3=HP+np.array([-.66,-.36,.9]);q4=HP+np.array([.06,.03,.14]);q5=HP+np.array([-.95,-.62,1.3]);q6=HP+np.array([-9,-9,3.])
        K=[(T0,q0),(T0+.85,q1),(EI,q2),(EI+.24,q3),(EI2,q4),(EI2+.35,q5),(L0,q5+[.0,.05,0]),(L0+.6,q6)];P=K[-1][1]
        for (a_,u_),(b_,v_) in zip(K,K[1:]):
            if t<b_:
                x=cl((t-a_)/(b_-a_));s=ei(x) if b_ in(EI,EI2) else eo(x);P=u_+(v_-u_)*s;break
        gi=9*np.sin(t*2.6);k=0.
        for ti in(EI,EI2):
            if t>ti: k+=.5*np.exp(-(t-ti)*8)*np.cos((t-ti)*32)
        e['lam'].append(dict(g='ESP',F=mira(-8+6*np.sin(t*3),gi-6,-6+4*np.sin(t*2)),P=P,k0=.05+k*.4,alt=.012,gro=.08));e['rot'].append(('ESP',P,ss(t,T0,T0+.2)*(1-ss(t,EI-.35,EI-.15)),True))
    e['rojo']=ro
    # ---- comparación
    ab=ss(t,L0+.22,L0+1.0)-ss(t,Z0+.0,Z0+.55);e['abre']=ab if ab>.002 else 0.
    if e['abre']>0: e['verL']=0.
    if A0-.45<t<Z0+.6:
        u=cl((t-(A0-.45))/1.0);v=es((t-Z0+.02)/.55);FE,PE=en_tierra('AME',Qe);x0,y0,x1,y1=G['AME']['forma'].bounds;P1=np.array([Mp[0]+(334-786)/z-(x0+x1)/2,Mp[1]+(my-738)/z-(y0+y1)/2,1.]);P0=P1+[-1,-26,0.];s=eo(u)
        l=dict(g='AME',F=mezc(mira(-35,0,0),np.eye(3),s),P=P0+(P1-P0)*s+np.array([-14,-10,3.])*v,k0=.11*(1-s),alt=.02,gro=.16,borde=1.6);e['lam'].append(l)
    # ---- final: la Luna llena y España esperando fuera
    if t>Z0+.45:
        u=eo((t-Z0-.45)/.7);x,y=(212,1010);p=np.array([Mp[0]+(x-mx)/z,Mp[1]+(my-y)/z,2.6]);P=p+np.array([-3.5,-2.5,0])*(1-u)+np.array([.10*np.sin(t*2.1),.09*np.sin(t*3.),0]);e['lam'].append(dict(g='ESP',F=mira(-10+6*np.sin(t*2.2),12*np.sin(t*1.7),-5+4*np.sin(t*2.)),P=P,k0=.04,alt=.012,gro=.08));e['rot'].append(('ESP',P,u,True))
    # ---- marcador
    if e['cont'] is None and t>=CA1:
        ac=0.;pop=0.
        for j,k in enumerate(DIEZ):
            ti=ATERRIZA[k];b=(w(3,'tapa'),US1+.05,BR1)[j] if j<3 else ti-.1;x=eo((t-b)/(.8 if j<3 else .35));ac+=KM2[k]/LUNA*100*x
            if 0<x<1: pop=max(pop,np.sin(np.pi*x))
        al=ss(t,w(3,'tapa')-.15,w(3,'tapa')+.1)*(1-ss(t,E0-.40,E0-.18))+ss(t,T0+.1,T0+.35)*(1-ss(t,L0-.05,L0+.15))+ss(t,Z0+.6,Z0+.85)
        tin=(1.,.86,.12);r=max(ss(t,CHI-.06,CHI)*(1-ss(t,E0-.1,E0)),ss(t,EI-.05,EI)*(1-ss(t,L0,L0+.2)));tin=tuple(np.array(tin)*(1-r)+np.array([1.,.27,.2])*r)
        e['cont']=('%d %% llena'%int(ac+.5),tin,al,1+.10*pop+.14*ro)
    e['dato']=[(ss(t,w(14,'treinta')-.1,w(14,'treinta')+.2)*(1-ss(t,Z0-.1,Z0+.1)),'LUNA','38 millones|de km²',('L',)),(ss(t,w(15,'cuarenta')-.1,w(15,'cuarenta')+.2)*(1-ss(t,Z0-.1,Z0+.1)),'AMÉRICA','42 millones|de km²',('A',))];e['mxy']=(mx,my)
    return e
