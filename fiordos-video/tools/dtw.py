"""alineado palabra a palabra: guion -> espeak (tiempos conocidos) -> DTW de MFCC con la voz"""
import subprocess,re,json,wave,os,numpy as np
from scipy.fft import dct
from montaje import G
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
@njit
def D(C):
    N,M=C.shape;d=np.full((N+1,M+1),1e9,np.float32);b=np.zeros((N+1,M+1),np.int8);d[0,0]=0
    for i in range(1,N+1):
        r=int(i/N*M)
        for j in range(max(1,r-900),min(M,r+900)+1):
            x,y,z=d[i-1,j-1],d[i-1,j]+.6,d[i,j-1]+.6;k=0;m=x
            if y<m: m=y;k=1
            if z<m: m=z;k=2
            d[i,j]=m+C[i-1,j-1];b[i,j]=k
    i,j=N,M;P=[]
    while i>0 and j>0:
        P.append((i-1,j-1));k=b[i,j]
        if k!=2: i-=1
        if k!=1: j-=1
    return P[::-1],d[N,M]
P,c=D(C);P=np.array(P);print("coste medio",round(float(c)/len(P),2),"frames",C.shape)
ma=np.zeros(len(A))
for i in range(len(A)): ma[i]=P[P[:,0]==i,1].mean() if 0 else 0
ord_=np.searchsorted(P[:,0],np.arange(len(A)));f=lambda s:P[min(ord_[min(int(s*50),len(A)-1)],len(P)-1),1]/50
for q in W: q[3],q[4]=f(q[3]),f(q[4])
json.dump(W,open("palabras.json","w"),ensure_ascii=False)
T=json.load(open("tiempos.json"))
for g in range(len(G)):
    w=[q for q in W if q[0]==g];print(g,round(w[0][3],2),round(w[-1][4],2),"| antes",round(T["gi"][g],2),round(T["ge"][g],2),G[g][0][:30])
