"""voz + musica por capitulos con atenuacion bajo la voz + ambiente -> mezcla16.wav"""
import subprocess,numpy as np
import m16
P="/home/user/Adolph99/granjero-omaha-video/public/";SR=44100;I=m16.INI;FIN=round(I[-1]*24)/24;N=int(FIN*SR);M=np.zeros((N,2),np.float32)
def lee(f,ruta=P):
    b=subprocess.run(["ffmpeg","-v","error","-i",ruta+f,"-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True,check=True).stdout;return np.frombuffer(b,np.float32).reshape(-1,2).copy()
def nor(f): a=lee(f);return a/np.sqrt((a**2).mean())*.1
def lecho(f,a,b,db,fi=2.5,fo=2.5):
    x=nor(f);n=int((min(b,FIN)-a)*SR);c=int(1.5*SR);y=np.zeros((n+len(x),2),np.float32);p=0;r=np.linspace(0,1,c)[:,None]
    while p<n:
        z=x.copy();z[-c:]*=np.sqrt(1-r)
        if p: z[:c]*=np.sqrt(r)
        y[p:p+len(z)]+=z[:len(y)-p];p+=len(x)-c
    y=y[:n];t=np.arange(n)/SR;y*=np.clip(np.minimum(t/fi,(n/SR-t)/fo),0,1)[:,None];i=int(a*SR);M[i:i+n]+=y[:N-i]*10**(db/20)
def golpe(f,a,db):
    x=nor(f);k=int(.02*SR);x[:k]*=np.linspace(0,1,k)[:,None];x[-k:]*=np.linspace(1,0,k)[:,None];i=int(a*SR);x=x[:N-i];M[i:i+len(x)]+=x*10**(db/20)
t=m16.tp
lecho("memorias.ogg",0,I[4]+3,-3,.6);lecho("piano_cuerdas_cc0.ogg",I[4],I[12]+2,-5);lecho("memorias.ogg",I[12],I[24]+1,-5);lecho("lamento.ogg",I[24],I[29]+2,-4);lecho("memorias.ogg",I[29],FIN,-3,2.5,3)
lecho("sfx/viento.ogg",0,I[8],-15);lecho("sfx/viento.ogg",I[8],FIN,-20);lecho("sfx/pajaros.ogg",I[17],I[24],-21)
golpe("sfx/gaviota1.ogg",.6,-15);golpe("sfx/gaviota2.ogg",t(3,"Son"),-17)
lecho("sfx/rumor.ogg",I[4],I[8],-10);lecho("sfx/rumor.ogg",I[26],I[28],-7)
golpe("sfx/trueno.ogg",t(26,"cae"),-6);golpe("sfx/trueno.ogg",t(27,"ladera"),-5)
v=lee("voz/voz_orig.wav","")
def corte(a,b):   # punto mas silencioso entre dos frases
    x=(v[int(a*SR):int(b*SR),0]**2);w=int(.03*SR);return int(a*SR)+int(np.argmin(np.convolve(x,np.ones(w)/w,"valid")))+w//2
Q=m16.PAL;R=m16.RET;tr=[];p=0
for g in (1,2,3): tr.append((p,c:=corte([q for q in Q if q[0]==g-1][-1][4]-R[g-1],[q for q in Q if q[0]==g][0][3]-R[g]),R[g-1]));p=c
tr.append((p,len(v),R[3]));w=np.zeros((N,2),np.float32);f=np.linspace(0,1,int(.012*SR))[:,None]
for a,b,r in tr: x=v[a:b].copy();x[:len(f)]*=f;x[-len(f):]*=f[::-1];i=a+int(r*SR);x=x[:N-i];w[i:i+len(x)]=x
v=w;v=np.pad(v,((0,N-len(v)),(0,0)));v*=10**((-16.5+19.9)/20)
from scipy.ndimage import uniform_filter1d,maximum_filter1d
e=np.sqrt(np.maximum(uniform_filter1d(v[:,0]**2,int(.05*SR)),0));act=uniform_filter1d((maximum_filter1d(e[::100],int(.5*SR/100))>.012).astype(np.float32),int(.45*SR/100));act=np.interp(np.arange(N),np.arange(len(act))*100,act)
M*=(10**((-4-9*act)/20))[:,None]
X=v+M;print("voz rms",round(20*np.log10(np.sqrt((v[v[:,0]!=0]**2).mean())),1),"fondo bajo voz",round(20*np.log10(np.sqrt((M[act>.9]**2).mean())),1),"pico",np.abs(X).max())
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ac","2","-ar",str(SR),"-i","-","-af","alimiter=limit=0.84:level=false","-ar","48000","mezcla16.wav"],input=X.astype(np.float32).tobytes(),check=True);print("dur",FIN)
