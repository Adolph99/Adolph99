"""Voz + música + golpes -> public/mezcla.wav (-14 LUFS). Los golpes salen de los mismos tiempos que la imagen."""
import numpy as np,subprocess,os,sys,soundfile as sf
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','');sys.path.insert(0,R+'src');import escenas as E
SR=48000;N=int(E.DUR*SR);db=lambda d:10**(d/20)
def L(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',R+'public/'+f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
rms=lambda x:np.sqrt((x**2).mean())
def pon(M,x,t):
    i=max(int(t*SR),0);n=min(len(x),N-i)
    if n>0: M[i:i+n]+=x[:n]
voz=np.zeros((N,2));pon(voz,L('voz.wav'),0);voz*=db(-17)/rms(voz[np.abs(voz).max(1)>.02])
m=L('musica.mp3');T0=float(os.environ.get('MUS','64'))
if '-m' in sys.argv:
    e=[round(20*np.log10(rms(m[i*4*SR:(i+1)*4*SR])+1e-9)) for i in range(len(m)//SR//4)];print('dB cada 4 s',e);sys.exit()
mus=m[int(T0*SR):int(T0*SR)+N].copy();mus=np.pad(mus,((0,N-len(mus)),(0,0)));a=int(.25*SR);b=int(1.1*SR);mus[:a]*=np.linspace(0,1,a)[:,None];mus[-b:]*=np.linspace(1,0,b)[:,None];mus*=db(-29)/rms(mus)
k=int(.05*SR);e=np.abs(voz).max(1);e=e[:N//k*k].reshape(-1,k).max(1);g=np.where(e>.02,db(-3),1.);s=[g[0]]
for q in g[1:]: s.append(s[-1]+(q-s[-1])*(.35 if q<s[-1] else .08))
mus*=np.interp(np.arange(N)/k,np.arange(len(s)),s)[:,None]
fx=np.zeros((N,2));G=L('sfx/golpe.ogg');G/=np.abs(G).max();t=np.arange(int(.9*SR))/SR
grave=np.sin(2*np.pi*(46*t+22*(1-np.exp(-t*18))/18))*np.exp(-t*6.5)
def golpe(ti,d): pon(fx,G*db(d),ti);pon(fx,np.repeat(grave[:,None],2,1)*db(d-1),ti)
def pop(ti,f,d,c=26):
    u=np.arange(int(.16*SR))/SR;x=np.sin(2*np.pi*(f*u+f*.5*(1-np.exp(-u*60))/60))*np.exp(-u*c)*np.minimum(u*900,1);pon(fx,np.repeat(x[:,None],2,1)*db(d),ti)
golpe(E.CA1,-13);golpe(E.US1,-19);golpe(E.BR1,-13);golpe(E.CHI,-18);golpe(E.CMI,-20);golpe(E.EI,-13);golpe(E.EI2,-18)
for i,(k_,a_,b_) in enumerate(E.SIETE): pop(b_-.06,[262,294,330,392,440,523,587][i],-24)
v=np.linspace(E.H2-.15,E.H3+.1,4000);n=[1+74*E.ei(E.cl((x-E.H2+.15)/(E.H3-E.H2-.45)))**.62 for x in v];u=0
for x,q in zip(v,n):
    if int(q)>u and int(q)%2==0: u=int(q);pop(x,420+u*7,-33,55)
Y=voz+mus+fx;Y=Y/np.abs(Y).max()*.9;print('voz %.1f música %.1f efectos %.1f'%tuple(20*np.log10(rms(x)) for x in(voz,mus,fx)));sf.write(R+'public/_t.wav',Y,SR)
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'public/_t.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=9','-ar','48000',R+'public/mezcla.wav']);os.remove(R+'public/_t.wav')
