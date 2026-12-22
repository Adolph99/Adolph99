"""alineado palabra a palabra: guion -> espeak (tiempos conocidos) -> DTW de MFCC con la voz"""
import subprocess,re,json,wave,os,numpy as np
from scipy.fft import dct
from montaje import G
G[2]=("Desde arriba saltan cascadas de cientos de metros.",)+tuple(G[2][1:])   # la voz omite la frase del crucero
os.makedirs("esp",exist_ok=True);SR=16000;HOP=320
def lee(f): w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
def mfcc(x):
    x=np.append(x[0],x[1:]-.97*x[:-1]);n=1+(len(x)-512)//HOP;f=np.lib.stride_tricks.sliding_window_view(x,512)[::HOP][:n]*np.hanning(512);p=np.abs(np.fft.rfft(f,512))**2
    mel=lambda h:2595*np.log10(1+h/700);b=700*(10**(np.linspace(mel(80),mel(7600),34)/2595)-1);k=np.floor(513*b/SR).astype(int);F=np.zeros((32,257))
    for i in range(32): F[i,k[i]:k[i+1]]=np.linspace(0,1,max(1,k[i+1]-k[i]),endpoint=False);F[i,k[i+1]:k[i+2]]=np.linspace(1,0,max(1,k[i+2]-k[i+1]),endpoint=False)
    m=np.log(p@F.T+1e-7);m=np.maximum(m,m.max()-14);c=dct(m,axis=1,norm='ortho')[:,:14];return c
W=[];a=[]   # palabras (grupo,texto,ini,fin) en espeak
cl=[(g,f.strip()) for g,(tx,_,_) in enumerate(G) for f in re.findall(r"[^,.:?!…]+[,.:?!…]*",tx) if f.strip()];t=0
for i,(g,f) in enumerate(cl):
    p=f"esp/{i}.wav";subprocess.run(["espeak-ng","-v","es-419","-s","185","-w",p+"_",f],check=True);subprocess.run(["ffmpeg","-v","error","-y","-i",p+"_","-ar","16000","-ac","1",p],check=True)
    x=lee(p);e=np.nonzero(np.abs(x)>.01)[0];x=x[e[0]:e[-1]];w=f.split();l=np.array([len(re.sub(r"\W","",q))+1.2 for q in w]);c=np.concatenate([[0],np.cumsum(l)/l.sum()])*len(x)/SR
    for q,u,v in zip(w,c,c[1:]): W.append([g,i,q,t+u,t+v])
    pa=int(SR*(.12 if f[-1]=="," else .3));a+=[x,np.zeros(pa,np.float32)+1e-5*np.random.randn(pa)];t+=(len(x)+pa)/SR
A=mfcc(np.concatenate(a));V=mfcc(lee("voz16.wav"));n=lambda m:(m-m.mean(0))/m.std(0);A,V=n(A),n(V);w=np.r_[1.6,np.ones(13)];A*=w;V*=w
C=np.sqrt(np.maximum((A**2).sum(1)[:,None]+(V**2).sum(1)[None]-2*A@V.T,0)).astype(np.float32)
from numba import njit
# marcas de silencio: en espeak (relleno entre clausulas) y en la voz (pausas medidas)
eA=np.zeros(len(A),bool);t_=0
import itertools
pos=0
for b in a:
    n1=pos+len(b)
    if np.abs(b).max()<1e-3: eA[int(pos/HOP):int(n1/HOP)]=True
    pos=n1
eV=np.zeros(len(V),bool)
for p,q in np.load("pausas.npy"): eV[int(p*50):int(q*50)]=True
C=C+np.where(eA[:,None]!=eV[None,:],3.0,0).astype(np.float32);C=np.where(eA[:,None]&eV[None,:],np.minimum(C,1.0),C).astype(np.float32)
@njit
def D(C,eA,eV):
    N,M=C.shape;I=np.float32(1e9);d=np.full((N+1,M+1),I,np.float32);b=np.zeros((N+1,M+1),np.int8);d[0,0]=0
    for i in range(1,N+1):
        r=int(i/N*M)
        for j in range(max(1,r-1100),min(M,r+1100)+1):
            c=C[i-1,j-1];m=d[i-1,j-1]+2*c;k=0
            if i>1:
                x=d[i-2,j-1]+C[i-2,j-1]+2*c+.3
                if x<m: m=x;k=1
            if j>1:
                x=d[i-1,j-2]+C[i-1,j-2]+2*c+.3
                if x<m: m=x;k=2
            if eA[i-1]:            # silencio de espeak: se puede saltar
                x=d[i-1,j]+.4
                if x<m: m=x;k=3
            if eV[j-1]:            # silencio de la voz: se puede alargar
                x=d[i,j-1]+(.25 if eA[i-1] else 1.6)
                if x<m: m=x;k=4
            d[i,j]=m;b[i,j]=k
    i,j=N,M;P=[]
    while i>0 and j>0:
        P.append((i-1,j-1));k=b[i,j]
        if k==0: i-=1;j-=1
        elif k==1: P.append((i-2,j-1));i-=2;j-=1
        elif k==2: P.append((i-1,j-2));i-=1;j-=2
        elif k==3: i-=1
        else: j-=1
    return P[::-1],d[N,M]
P,c=D(C,eA,eV);P=np.array(P);print("coste medio",round(float(c)/len(P),2),C.shape)
mi=np.full(len(A),-1);ma=mi.copy()
for i,j in P:
    if mi[i]<0: mi[i]=j
    ma[i]=j
ok=mi>=0;ix=np.arange(len(A));mi=np.interp(ix,ix[ok],mi[ok]);ma=np.interp(ix,ix[ok],ma[ok])
for q in W: u,v=q[3],q[4];q[3]=float(mi[min(int(np.ceil(u*50)),len(A)-1)]/50);q[4]=float(ma[min(max(int(v*50)-1,0),len(A)-1)]/50)
json.dump(W,open("palabras2.json","w"),ensure_ascii=False)
B=json.load(open("palabras.json"));T=json.load(open("tiempos.json"))["gi"]
for g in range(len(G)):
    w=[q for q in W if q[0]==g];z=[q for q in B if q[0]==g];d=w[-1][4]-w[0][3];print(g,"nuevo",round(w[0][3],2),"viejo",round(z[0][3],2),"pausas",round(T[g],2),"| letras/s",round(len(G[g][0])/d,1))
