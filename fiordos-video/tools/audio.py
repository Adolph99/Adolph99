"""banda sonora: musica por capitulos + ambiente y efectos (todo CC0) -> mezcla.wav"""
import subprocess,sys,numpy as np
from montaje import G,dur,FPS
P="/home/user/Adolph99/granjero-omaha-video/public/";SR=44100
def lee(f):
    b=subprocess.run(["ffmpeg","-v","error","-i",P+f,"-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True,check=True).stdout;a=np.frombuffer(b,np.float32).reshape(-1,2).copy();r=np.sqrt((a**2).mean());return a/r*.1
T=[0.]
for tx,_,_ in G: T.append(T[-1]+round(dur(tx)*FPS)/FPS)
N=int(T[-1]*SR);M=np.zeros((N,2),np.float32)
def busca(s): return next(T[i] for i,g in enumerate(G) if g[0].startswith(s))
def lecho(f,a,b,db,fi=2.5,fo=2.5):
    x=lee(f);n=int((min(b,T[-1])-a)*SR);c=int(1.5*SR);y=np.zeros((n+len(x),2),np.float32);p=0
    r=np.linspace(0,1,c)[:,None]
    while p<n:   # bucle con fundido cruzado
        z=x.copy();z[-c:]*=np.sqrt(1-r)
        if p: z[:c]*=np.sqrt(r)
        y[p:p+len(z)]+=z[:len(y)-p];p+=len(x)-c
    y=y[:n];t=np.arange(n)/SR;y*=np.clip(np.minimum(t/fi,(n/SR-t)/fo),0,1)[:,None];i=int(a*SR);M[i:i+n]+=y[:N-i]*10**(db/20)
def golpe(f,a,db):
    x=lee(f);k=int(.02*SR);x[:k]*=np.linspace(0,1,k)[:,None];x[-k:]*=np.linspace(1,0,k)[:,None];i=int(a*SR);x=x[:N-i];M[i:i+len(x)]+=x*10**(db/20)
hi=busca("Durante la");ra=busca("Ahora, lo raro");ge=busca("Pero el más");co=busca("¿Y ese color");pe=busca("Pero toda esta");ol=busca("Si un gran");ta=busca("No es ciencia");vi=busca("Por eso hoy");fi=busca("Y aun así")
lecho("memorias.ogg",0,hi+3,-4,1.2);lecho("piano_cuerdas_cc0.ogg",hi,ge+2,-6);lecho("memorias.ogg",ge,pe+1,-6);lecho("lamento.ogg",pe,fi+2,-5);lecho("memorias.ogg",fi,T[-1],-4,2.5,4)
lecho("sfx/viento.ogg",0,ra,-14);lecho("sfx/viento.ogg",ra,T[-1],-19);lecho("sfx/pajaros.ogg",co,pe,-20)
golpe("sfx/gaviota1.ogg",1.2,-15);golpe("sfx/gaviota2.ogg",busca("Desde arriba")+3.2,-17);golpe("sfx/ola1.ogg",busca("Sin playa")+.3,-12)
lecho("sfx/rumor.ogg",hi,ra,-10);lecho("sfx/rumor.ogg",ol,vi,-7)
golpe("sfx/trueno.ogg",ol+1.6,-7);golpe("sfx/ola1.ogg",ol+3,-7);golpe("sfx/trueno.ogg",ta+4.5,-6);golpe("sfx/ola1.ogg",ta+6,-6);golpe("sfx/ola2.ogg",busca("Hace unos")+3.4,-9)
M*=10**(-1/20)/max(1e-6,np.abs(M).max()) if np.abs(M).max()>.89 else 1
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ac","2","-ar",str(SR),"-i","-","-af","loudnorm=I=-20:TP=-2:LRA=9","-ar","44100","mezcla.wav"],input=M.tobytes(),check=True);print("mezcla",round(T[-1],1),"s; capítulos:",[round(x) for x in (hi,ra,ge,co,pe,ol,ta,vi,fi)])
