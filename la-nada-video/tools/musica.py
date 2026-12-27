"""Música original sintetizada -> salida.wav. Cuando la nada llena la pantalla, la música se corta en seco.
python tools/musica.py salida.wav [voz.wav]"""
import sys,os,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/src')
PL=json.load(open(R+'/datos/planos.json'));Q=json.load(open(R+'/datos/palabras.json'));DUR=PL[-1][2];SR=48000;N=int(DUR*SR);t=np.arange(N)/SR;g=np.random.default_rng(1)
import re
def T(fr,fin=False):
    q=[re.sub(r'\W','',x.lower()) for x in fr.split()];w=[re.sub(r'\W','',p['p'].lower()) for p in Q];i=next(i for i in range(len(w)) if w[i:i+len(q)]==q);return Q[i+len(q)-1]['b'] if fin else Q[i]['a']
hz=lambda m:440*2**((m-69)/12)
lp=lambda x,f:sosfilt(butter(2,f/(SR/2),output='sos'),x,axis=0)
M=np.zeros((N,2))
# acordes largos en re menor
AC=[(38,57,62,65,69),(34,58,62,65,70),(31,55,58,62,67),(33,57,61,64,69)];L=6.4
for k in range(int(DUR/L)+2):
    a=k*L-.8;ac=AC[k%4];i0=max(int(a*SR),0);i1=min(int((a+L+2.2)*SR),N)
    if i1<=i0: continue
    u=t[i0:i1]-a;env=np.clip(u/1.8,0,1)**1.5*np.clip((L+2.2-u)/2.2,0,1)**1.5
    for j,m in enumerate(ac):
        for d in(-.07,.05):
            f=hz(m+d);w=sum(np.sin(2*np.pi*f*h*u+g.uniform(0,6.28))/h**1.7 for h in range(1,7 if j else 4));pn=.5+.38*np.sin(j*2.1+d*20);A=(.11 if j==0 else .045)*env*(1+.15*np.sin(u*.9+j));M[i0:i1]+=(w*A)[:,None]*[1-pn,pn]
M=lp(M,1500)
# piano de fieltro, muy espaciado
PZ=np.zeros((N,2));mel=[69,None,65,None,None,62,None,74,None,70,None,65,None,None,69,None,67,None,62,None,None,70,None,65,64,None,69,None,None,61,None,64]
for k in range(int(DUR/.8)):
    m=mel[k%len(mel)]
    if m is None: continue
    i0=int((k*.8+.8+g.normal(0,.012))*SR);n=min(int(3.*SR),N-i0)
    if n<=0: continue
    u=np.arange(n)/SR;x=sum(np.sin(2*np.pi*hz(m)*h*(1+.0004*h*h)*u)*np.exp(-u*(1.1+.9*h))/h**1.6 for h in range(1,7))*np.minimum(u/.006,1)*g.uniform(.7,1.);p=.5+.3*np.sin(k);PZ[i0:i0+n]+=(x*.10)[:,None]*[1-p,p]
u=np.arange(int(2.6*SR))/SR;ir=g.normal(size=(len(u),2))*np.exp(-u*2.4)[:,None];ir=lp(ir,3200);ir/=np.sqrt((ir**2).sum(0));PZ=PZ+.55*np.stack([fftconvolve(PZ[:,c],ir[:,c])[:N] for c in(0,1)],1);M+=PZ
# latido grave desde la caja hasta el final
for x in np.arange(T('Pero lo que da miedo'),DUR,1.6):
    i0=int(x*SR);n=min(int(.7*SR),N-i0);u=np.arange(n)/SR;M[i0:i0+n]+=(.20*np.sin(2*np.pi*(44*u+1.2*(1-np.exp(-u*25))))*np.exp(-u*6)*np.minimum(u/.004,1))[:,None]
# tensión que sube hacia la rotura y hacia el final
def sube(a,b,f0,f1,v):
    i0,i1=int(a*SR),min(int(b*SR),N);u=np.linspace(0,1,i1-i0);f=f0*(f1/f0)**u;ph=2*np.pi*np.cumsum(f)/SR;M[i0:i1]+=(v*u**2.2*(np.sin(ph)+.5*np.sin(ph*1.503)+.3*np.sin(ph*2.01)))[:,None]
sube(T('que el universo no nació'),T('se quebró')+.2,73,147,.10);sube(T('Pregúntate cuánto'),DUR-.45,73,165,.12)
# rotura: chasquidos de cristal y golpe grave
b=T('quebró');F=np.zeros((N,2))
for k in range(70):
    i0=int((b+abs(g.normal(0,.10))+(g.exponential(.35) if k>25 else 0))*SR);n=min(int(.35*SR),N-i0);u=np.arange(n)/SR;f=g.uniform(1500,6500);p=g.random();F[i0:i0+n]+=((np.sin(2*np.pi*f*u)+.6*np.sin(2*np.pi*f*1.47*u))*np.exp(-u*g.uniform(18,60))*.018)[:,None]*[1-p,p]
i0=int(b*SR);n=int(1.6*SR);u=np.arange(n)/SR;F[i0:i0+n]+=(.42*np.sin(2*np.pi*(38*u+3*(1-np.exp(-u*14))))*np.exp(-u*2.6)*np.minimum(u/.003,1))[:,None]
# silencios de la nada
S=[(T('no hay nada')+.55,T('Lo primero que')+.1),(T('no está en ninguna')+1.0,T('Hay un truco')-.1),(T('antes de nacer')+1.0,T('Pero lo que da miedo')-.1),(DUR-.42,DUR+1)]
G=np.ones(N)
for a,z in S: G*=1-np.clip((t-a)/.05,0,1)*np.clip((z+.6-t)/.6,0,1)
M=(M+F)*G[:,None];M*=np.minimum(t/.4,1)[:,None]
if len(sys.argv)>2:
    v,sr=sf.read(sys.argv[2]);v=v if v.ndim==1 else v.mean(1);v=np.interp(np.arange(int(len(v)*SR/sr))/SR,np.arange(len(v))/sr,v);v=np.pad(v,(0,max(0,N-len(v))))[:N];r=lambda x:np.sqrt((x**2).mean());M*=10**(-26/20)/r(M);M+=(v*10**(-17/20)/r(v[abs(v)>.02]))[:,None]
M=np.tanh(M/np.abs(M).max()*1.1)*.8;sf.write(sys.argv[1],M,SR);print('silencios',[(round(a,1),round(z,1)) for a,z in S],'rms',20*np.log10(np.sqrt((M**2).mean())))
