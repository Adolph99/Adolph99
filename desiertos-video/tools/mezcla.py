"""Mezcla voz + música + efectos -> public/mezcla.wav (169 s, -14 LUFS)."""
import numpy as np,subprocess,os,wave
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public','');SR=48000;D=169;N=SR*D
def L(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',R+f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;return np.frombuffer(b,np.float32).reshape(-1,2).astype(np.float64)
def rms(x):return np.sqrt((x**2).mean())
db=lambda d:10**(d/20)
def fade(x,a,b):
    x=x.copy();a=int(a*SR);b=int(b*SR);x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None];x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None];return x
def pon(M,x,t):
    i=int(t*SR);n=min(len(x),N-i);M[i:i+n]+=x[:n]
voz=np.zeros((N,2));v=L('voz.wav');pon(voz,v,0)
m=L('musica.mp3');mus=np.zeros((N,2));A=85;X=4;d=len(m)/SR
pon(mus,fade(m[:A*SR],.8,X),0);pon(mus,fade(m[int((d-(D-A+X))*SR):],X,1.5),A-X)
mus*=db(-19)/rms(mus)*db(-9)
# la música se agacha cuando hay voz
e=np.abs(voz).max(1);k=int(.05*SR);e=e[:N//k*k].reshape(-1,k).max(1);g=np.where(e>.02,db(-3.5),db(1.5));s=[g[0]]
for q in g[1:]: s.append(s[-1]+(q-s[-1])*(.35 if q<s[-1] else .07))
mus*=np.interp(np.arange(N)/k,np.arange(len(s)),s)[:,None]
fx=np.zeros((N,2));C={f:L('sfx/'+f+'.ogg') for f in['aire','aire_largo','golpe','rumor','trueno','viento','ola1','gaviota1']}
def ef(f,t,dbv,dur=None,a=.05,b=.4):
    x=C[f];x=x/ (np.abs(x).max()+1e-9)
    if dur:
        n=int(dur*SR);r=x
        while len(r)<n:
            c=min(int(.5*SR),len(x)//3);w=np.linspace(0,1,c)[:,None];r=np.concatenate([r[:-c],r[-c:]*(1-w)+x[:c]*w,x[c:]])
        x=r[:n]
    b=min(b,len(x)/SR/2);pon(fx,fade(x,a,b)*db(dbv),t)
for t in[25.9,43.2,48.4,64.2,90.1,92.9,104.0,112.1,125.9,134.2,144.2,150.6,160.9]: ef('aire_largo' if t in(25.9,48.4,92.9,134.2,160.9) else 'aire',t,-23,a=.1)
for t in[17.6,68.3,86.2,100.35,104.1,112.25]: ef('golpe',t,-19)
ef('viento',68.4,-25,14,1.5,2);ef('viento',126,-22,8.2,1.2,1.5);ef('viento',146.8,-20,10,1.2,2.5);ef('viento',163.8,-26,5,1,2)
ef('trueno',41.6,-23);ef('ola1',113.2,-24,8,1,2);ef('gaviota1',114.6,-31)
rng=np.random.default_rng(1);r=rng.standard_normal((N,2));f=np.fft.rfft(r,axis=0);h=np.fft.rfftfreq(N,1/SR);f*=((h/900)**1/(1+(h/900)**2)/(1+(h/7000)**2))[:,None];r=np.fft.irfft(f,N,axis=0);r/=rms(r);T=np.arange(N)/SR
env=np.interp(T,[40.2,41.6,45.2,47.2],[0,1,1,0],0,0)+.6*np.interp(T,[109,110,111.6,112.4],[0,1,1,0],0,0);fx+=r*env[:,None]*db(-39)
Y=voz*db(1)+mus+fx;Y=Y/np.abs(Y).max()*.9
for n,x in(('voz',voz),('música',mus),('efectos',fx)): print(n,round(20*np.log10(rms(x)),1))
w=wave.open(R+'_t.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((Y*32767).astype(np.int16).tobytes());w.close()
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'_t.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=9','-ar','48000',R+'mezcla.wav']);os.remove(R+'_t.wav')
