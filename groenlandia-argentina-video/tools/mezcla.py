"""Voz + música + golpes -> public/mezcla.wav. Volumen fijo (sin normalizado dinámico): la música queda ~18 dB por debajo de la voz."""
import numpy as np,subprocess,os,sys,soundfile as sf
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','');sys.path.insert(0,R+'src');import escenas as E
SR=48000;N=int(E.DUR*SR);db=lambda d:10**(d/20)
def L(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',R+'public/'+f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
rms=lambda x:np.sqrt((x**2).mean())
def pon(M,x,t):
    i=max(int(t*SR),0);n=min(len(x),N-i)
    if n>0: M[i:i+n]+=x[:n]
voz=np.zeros((N,2));pon(voz,L('voz.wav'),0);voz*=db(-17)/rms(voz[np.abs(voz).max(1)>.02])
T0=float(os.environ.get('MUS','64'));mus=L('musica.mp3')[int(T0*SR):int(T0*SR)+N].copy();mus=np.pad(mus,((0,N-len(mus)),(0,0)));a=int(.25*SR);b=int(.9*SR);mus[:a]*=np.linspace(0,1,a)[:,None];mus[-b:]*=np.linspace(1,0,b)[:,None];mus*=db(-35)/rms(mus)
fx=np.zeros((N,2));G=L('sfx/golpe.ogg');G/=np.abs(G).max();t=np.arange(int(.9*SR))/SR;grave=np.sin(2*np.pi*(46*t+22*(1-np.exp(-t*18))/18))*np.exp(-t*6.5)
def golpe(ti,d): pon(fx,G*db(d),ti);pon(fx,np.repeat(grave[:,None],2,1)*db(d-1),ti)
def pop(ti,f,d,c=30): u=np.arange(int(.16*SR))/SR;x=np.sin(2*np.pi*(f*u+f*.5*(1-np.exp(-u*60))/60))*np.exp(-u*c)*np.minimum(u*900,1);pon(fx,np.repeat(x[:,None],2,1)*db(d),ti)
golpe(E.CAE1,-14);golpe(E.CAE2,-16);golpe(E.CAE3,-14)
for i in range(14): pop(E.AFT-.05+.80*(i+.3)/15,300*2**(i/12),-30)
Y=voz+mus+fx;print('voz %.1f  música %.1f  efectos %.1f dB'%tuple(20*np.log10(rms(x)) for x in(voz,mus,fx)));sf.write(R+'public/_t.wav',Y*.7,SR,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'public/_t.wav','-af','volume=5.5dB,alimiter=limit=0.87:level=false:attack=4:release=60','-ar','48000',R+'public/mezcla.wav']);os.remove(R+'public/_t.wav')
subprocess.run(f"ffmpeg -hide_banner -i {R}public/mezcla.wav -af ebur128=peak=true -f null - 2>&1 | grep -E ' I:| Peak:'",shell=True)
