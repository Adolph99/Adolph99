"""Música + golpes al caer cada país -> public/mezcla.wav (-14 LUFS, sin voz)"""
import numpy as np,subprocess,os,sys,soundfile as sf
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','');sys.path.insert(0,R+'src');import escenas as E
SR=48000;N=int(E.DUR*SR);db=lambda d:10**(d/20)
def L(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',R+'public/'+f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
Y=L('musica.mp3')[:N].copy();Y=np.pad(Y,((0,N-len(Y)),(0,0)));T=np.arange(N)/SR;Y*=10**(np.interp(T,[0,20,32,34.2],[5.,4.,2.,0.])/20)[:,None]   # el principio, más suave en el original, sube un poco
a=int(.03*SR);b=int(1.6*SR);Y[:a]*=np.linspace(0,1,a)[:,None];Y[-b:]*=np.linspace(1,0,b)[:,None]**1.5;Y*=db(-15)/np.sqrt((Y**2).mean())
G=L('sfx/golpe.ogg');G/=np.abs(G).max();t=np.arange(int(.9*SR))/SR;grave=np.sin(2*np.pi*(46*t+22*(1-np.exp(-t*18))/18))*np.exp(-t*6.5)
def pon(x,ti): i=int(ti*SR);n=min(len(x),N-i);Y[i:i+n]+=x[:n]
for p in E.P: d=-7 if p[10] else -15;pon(G*db(d),p[2]);pon(np.repeat(grave[:,None],2,1)*db(d-1),p[2])
sf.write(R+'public/_t.wav',Y*.7,SR,subtype='FLOAT');g=float(os.environ.get('GAN','1.3'))
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'public/_t.wav','-af',f'volume={g}dB,alimiter=limit=0.87:level=false:attack=4:release=60','-ar','48000',R+'public/mezcla.wav']);os.remove(R+'public/_t.wav')
o=subprocess.run(['ffmpeg','-hide_banner','-i',R+'public/mezcla.wav','-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr;print([l.strip() for l in o.split('\n') if ' I: ' in l or 'Peak:' in l])
