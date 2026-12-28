"""Música original sintetizada -> salida.wav. python tools/musica.py salida.wav [voz.wav]"""
import sys,os,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/src')
import escenas as E;from motor import T
DUR=E.planos()[-1][2];SR=48000;N=int(DUR*SR);t=np.arange(N)/SR;g=np.random.default_rng(4);hz=lambda m:440*2**((m-69)/12);M=np.zeros((N,2))
filt=lambda x,f,k='low':sosfilt(butter(2,f/(SR/2),k,output='sos'),x,axis=0)
# cuerdas suaves: la menor, fa, do, sol con tensiones; siete segundos por acorde
AC=[(33,57,64,67,71),(29,57,60,64,72),(36,55,64,67,74),(31,55,62,66,71)];Lc=7.
for k in range(int(DUR/Lc)+2):
    a=k*Lc-1.;i0=max(int(a*SR),0);i1=min(int((a+Lc+3)*SR),N)
    if i1<=i0: continue
    u=t[i0:i1]-a;env=np.clip(u/2.6,0,1)**1.4*np.clip((Lc+3-u)/3.,0,1)**1.4
    for j,m in enumerate(AC[k%4]):
        for d in(-.08,.0,.07):
            f=hz(m+d);vb=.0016*np.sin(2*np.pi*(4.6+.3*j)*u+j)*np.clip(u-1.5,0,1);w=sum(np.sin(2*np.pi*f*h*u+h*vb*f*.2+g.uniform(0,6.28))/h**1.55 for h in range(1,3 if j==0 else 8));pn=.5+.34*np.sin(j*1.9+d*30);M[i0:i1]+=(w*env*(.10 if j==0 else .027))[:,None]*[1-pn,pn]
M=filt(M,1900)
# campana de cristal en arpegio lento
Z=np.zeros((N,2));AR=[(76,71,79,83),(76,72,81,84),(79,74,76,86),(74,78,83,79)]
for k in range(int(DUR/.875)):
    if g.random()<.32: continue
    x=k*.875+.4;m=AR[int(x/Lc)%4][k%4]-(12 if k%3==0 else 0);i0=int(x*SR);n=min(int(3.4*SR),N-i0)
    if n<=0: continue
    u=np.arange(n)/SR;w=(np.sin(2*np.pi*hz(m)*u)*np.exp(-u*1.5)+.35*np.sin(2*np.pi*hz(m)*2.76*u)*np.exp(-u*4.5)+.16*np.sin(2*np.pi*hz(m)*5.4*u)*np.exp(-u*9))*np.minimum(u/.004,1)*g.uniform(.5,1.);p=g.uniform(.2,.8);Z[i0:i0+n]+=(w*.05)[:,None]*[1-p,p]
u=np.arange(int(3.6*SR))/SR;ir=filt(g.normal(size=(len(u),2))*np.exp(-u*1.7)[:,None],4200);ir/=np.sqrt((ir**2).sum(0));rev=lambda x:np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1);M+=Z+.7*rev(Z)
# graves en los giros
def grave(x,v,f=41):
    i0=int(x*SR);n=min(int(2.6*SR),N-i0);u=np.arange(n)/SR;M[i0:i0+n]+=(v*np.sin(2*np.pi*(f*u+2.4*(1-np.exp(-u*12))))*np.exp(-u*1.7)*np.minimum(u/.006,1))[:,None]
for f,v in(('Porque el espacio',.22),('Y ahora viene',.30),('muera el Sol',.34),('Hará bien todas',.18),('Te parece absurdo',.20),('O no',.32),('Piensa en lo',.22)): grave(T(f),v)
# aire que crece hacia los momentos clave
def aire(a,b,v):
    i0,i1=int(max(a,0)*SR),min(int(b*SR),N);x=filt(g.normal(size=(i1-i0,2)),900);k=np.linspace(0,1,i1-i0);M[i0:i1]+=x*(v*k**2.4)[:,None]
aire(T('mirará más allá')-.2,T('y no verá nada')+.5,.16);aire(T('Mucho después'),T('muera el Sol')+.3,.10);aire(T('Piensa en lo'),DUR-.3,.05)
# la nada en el ocular: todo calla y vuelve despacio
G=np.ones(N)
for a,z,q in((T('y no verá nada')+.55,T('Ni rastro',True)+.25,1.4),): G*=1-(1-.035)*np.clip((t-a)/.10,0,1)*np.clip((z+q-t)/q,0,1)
M*=(G*np.clip(t/.25,0,1)*np.clip((DUR-t)/1.1,0,1)**1.3)[:,None]
if len(sys.argv)>2:                                          # voz delante; la música baja un poco más mientras habla
    from scipy.signal import resample_poly
    v,sr=sf.read(sys.argv[2]);v=v if v.ndim==1 else v.mean(1);v=resample_poly(v,SR//np.gcd(SR,sr),sr//np.gcd(SR,sr));v=sosfilt(butter(2,70/(SR/2),'high',output='sos'),v);v=np.pad(v,(0,max(0,N-len(v))))[:N];r=lambda x:np.sqrt((x**2).mean())
    e=np.sqrt(np.maximum(sosfilt(butter(1,3/(SR/2),output='sos'),v**2),0));e=np.clip(e/np.percentile(e,80),0,1);M*=10**(-29/20)/r(M);M*=(1.35-.45*e)[:,None];M+=(v*10**(-17/20)/r(v[abs(v)>.02]))[:,None]
    sf.write(sys.argv[1],M/max(1,np.abs(M).max()/.97),SR)
else: M=np.tanh(M/np.abs(M).max()*1.15)*.8;sf.write(sys.argv[1],M,SR)
print('dur',DUR,'rms',20*np.log10(np.sqrt((M**2).mean())))
