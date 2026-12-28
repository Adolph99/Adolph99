"""Tiempos reales de cada palabra: alinea la voz grabada con una de espeak-ng del mismo texto (DTW sobre MFCC) -> datos/palabras.json. python alinea.py voz.wav"""
import sys,os,re,json,ctypes as c,numpy as np,soundfile as sf
from scipy.fft import dct
from scipy.signal import resample_poly
from math import gcd
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SR=16000;HOP=160
LN=[l.strip() for l in open(R+'/guion_tts.txt') if l.strip()];FR=[(i,s) for i,l in enumerate(LN) for s in re.split(r'(?<=[,:?.!…])\s+',l)]
E=c.CDLL('libespeak-ng.so.1')
class Ev(c.Structure): _fields_=[('type',c.c_int),('uid',c.c_uint),('tp',c.c_int),('len',c.c_int),('ap',c.c_int),('sample',c.c_int),('user',c.c_void_p),('id',c.c_int*2)]
sr0=E.espeak_Initialize(2,0,None,0);E.espeak_SetVoiceByName(b'es-419');E.espeak_SetParameter(1,175,0);B=[];W=[]
@c.CFUNCTYPE(c.c_int,c.POINTER(c.c_short),c.c_int,c.POINTER(Ev))
def cb(w,n,e):
    if w and n>0: B.append(np.ctypeslib.as_array(w,(n,)).copy())
    k=0
    while e[k].type!=0:
        if e[k].type==1: W.append((e[k].tp,e[k].ap/1000))
        k+=1
    return 0
E.espeak_SetSynthCallback(cb)
def sint(s):
    B.clear();W.clear();b=s.encode();E.espeak_Synth(b,len(b)+1,0,1,0,1,None,None);E.espeak_Synchronize();a=np.concatenate(B)/32768.;q=s.split();ini=[];p=1
    for x in q: ini.append(p);p+=len(x)+1
    t=[]
    for i,x in zip(ini,q): h=[a_ for tp,a_ in W if i<=tp<i+len(x)+1];t.append(h[0] if h else None)
    return resample_poly(a,SR//gcd(SR,sr0),sr0//gcd(SR,sr0)),t
def mfcc(x):
    x=np.append(x[0],x[1:]-.97*x[:-1]);n=1+(len(x)-400)//HOP;f=np.abs(np.fft.rfft(x[np.arange(400)[None]+HOP*np.arange(n)[:,None]]*np.hamming(400),512))**2;m=lambda h:2595*np.log10(1+h/700);k=700*(10**(np.linspace(m(80),m(7600),32)/2595)-1);b=np.floor(513*k/SR).astype(int);F=np.zeros((30,257))
    for i in range(30):
        for j in range(b[i],b[i+1]): F[i,j]=(j-b[i])/max(b[i+1]-b[i],1)
        for j in range(b[i+1],b[i+2]): F[i,j]=(b[i+2]-j)/max(b[i+2]-b[i+1],1)
    l=np.log(f@F.T+1e-7);return dct(l,axis=1,norm='ortho')[:,:13],l.mean(1)
v,sr=sf.read(sys.argv[1]);v=v if v.ndim==1 else v.mean(1);v=resample_poly(v,SR//gcd(SR,sr),sr//gcd(SR,sr));v=v/np.abs(v).max()*.9
ref=[];pal=[];T0=0
for i,s in FR:
    a,t=sint(s);a=a[:np.nonzero(np.abs(a)>.004)[0][-1]+400];pal+= [[i,x,None if u is None else T0+u] for x,u in zip(s.split(),t)];pal[-1].append(T0+len(a)/SR);ref+=[a,np.zeros(int(.22*SR))];T0+=len(a)/SR+int(.22*SR)/SR
ref=np.concatenate(ref);ref=ref/np.abs(ref).max()*.9;g=np.random.default_rng(0);X,ex=mfcc(ref+g.normal(0,3e-4,len(ref)));Y,ey=mfcc(v+g.normal(0,3e-4,len(v)))
nr=lambda M:(M-M.mean(0))/M.std(0);de=lambda M:np.gradient(M,axis=0);X=np.c_[nr(X),.6*nr(de(X))];Y=np.c_[nr(Y),.6*nr(de(Y))];X[:,0]*=2;Y[:,0]*=2
D=np.sqrt(np.maximum((X**2).sum(1)[:,None]+(Y**2).sum(1)[None]-2*X@Y.T,0)).astype(np.float32);n,m=D.shape;bd=int(4.5/.01);A=np.full((n+1,m+1),np.inf,np.float32);A[0,0]=0;K=np.zeros((n+1,m+1),np.uint8)
import itertools
for i in range(1,n+1):                                       # pasos (1,1), (1,0), (0,1)
    c0=int(i*m/n);j0,j1=max(1,c0-bd),min(m,c0+bd);d=D[i-1,j0-1:j1];di=A[i-1,j0-1:j1]+d*1.6;up=A[i-1,j0:j1+1]+d;b=np.where(di<=up,di,up);k=np.where(di<=up,0,1).astype(np.uint8);cu=np.cumsum(d);z=b-cu;r=np.minimum.accumulate(z);A[i,j0:j1+1]=r+cu;K[i,j0:j1+1]=np.where(z<=r+1e-3,k,2)
i,j=n,m;C=np.zeros(n);N=np.zeros(n);costo=[]
while i>0 and j>0:
    C[i-1]+=j-1;N[i-1]+=1;costo.append((j-1,D[i-1,j-1]));k=K[i,j]
    if k==0: i-=1;j-=1
    elif k==1: i-=1
    else: j-=1
M=np.interp(np.arange(n),np.nonzero(N)[0],(C/np.maximum(N,1))[N>0])*.01;mp=lambda t:float(np.interp(t/.01,np.arange(n),M))
# pausas reales, para clavar inicios y finales de frase
u=ey>np.percentile(ey,4)+.30*(np.percentile(ey,85)-np.percentile(ey,4));u=np.convolve(u,np.ones(5),'same')>=3;ch=np.diff(np.r_[0,u.astype(int),0]);on=np.nonzero(ch==1)[0]*.01;of=np.nonzero(ch==-1)[0]*.01;P=[]
for q,w in enumerate(pal):
    if w[2] is None: w[2]=(pal[q-1][2]+pal[q+1][2])/2
for q,w in enumerate(pal):
    a=mp(w[2]);fin=len(w)>3;b=mp(w[3]) if fin else mp(pal[q+1][2])
    if q==0 or len(pal[q-1])>3: h=on[np.abs(on-a).argmin()];a=h if abs(h-a)<.35 else a
    if fin: h=of[np.abs(of-b).argmin()];b=h if abs(h-b)<.35 else b
    P.append(dict(f=w[0],p=w[1],a=round(a,3),b=round(max(b,a+.05),3)))
json.dump(P,open(R+'/datos/palabras.json','w'),ensure_ascii=False)
co=np.array(costo);q=0
for i,s in FR: k=len(s.split());a,b=P[q]['a'],P[q+k-1]['b'];z=co[(co[:,0]>=a*100)&(co[:,0]<b*100),1];print(f'{a:6.2f}-{b:6.2f} {len(re.sub(chr(92)+"W","",s))/(b-a):5.1f} l/s  coste {z.mean():.2f}  {s}');q+=k
print('ref',len(ref)/SR,'voz',len(v)/SR,'min dur',min((p['b']-p['a'],p['p']) for p in P))
