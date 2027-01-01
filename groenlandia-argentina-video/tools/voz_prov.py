"""Voz provisional (Piper, sin conexión) + tiempos de cada palabra -> public/voz.wav y palabras.json.
Los tiempos salen de repartir cada trozo entre pausas según la longitud de las palabras; con la voz definitiva se sustituyen los dos archivos."""
import sys,json,numpy as np,soundfile as sf,os,re
from piper_tts import PiperVoice,SynthesisConfig
V=PiperVoice.load(sys.argv[1])
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');out=[];P=[];T=.12
PAUSA={0:.25,1:.22,2:.3,4:.3,5:.35,6:.45,7:.25,10:.3,11:.6,12:.2,13:.45}
def trim(x,sr):
    e=np.where(np.abs(x)>.012)[0];return x[max(e[0]-int(.02*sr),0):e[-1]+int(.05*sr)]
def huecos(x,sr,k):
    """las k pausas interiores más largas"""
    h=int(.01*sr);e=np.array([np.abs(x[i:i+h]).max() for i in range(0,len(x)-h,h)])<.02;r=[];i=0
    while i<len(e):
        if e[i]:
            j=i
            while j<len(e) and e[j]: j+=1
            r.append((j-i,i*.01,j*.01));i=j
        else: i+=1
    return sorted([(a,b) for _,a,b in sorted(r,reverse=True)[:k]])
L=[l.strip() for l in open(f'{R}/guion.txt') if l.strip()]
for i,l in enumerate(L):
    a=list(V.synthesize(l,SynthesisConfig(length_scale=.96)));sr=a[0].sample_rate;x=trim(np.concatenate([q.audio_float_array for q in a]).astype(np.float32),sr);d=len(x)/sr
    tr=[s for s in re.split(r'(?<=[,:?.!…])\s+',l) if s];g=huecos(x,sr,len(tr)-1);b=[0]+[v for q in g for v in q]+[d]
    if len(b)!=2*len(tr): b=[v for q in range(len(tr)) for v in (d*q/len(tr),d*(q+1)/len(tr))]
    for q,s in enumerate(tr):
        w=s.split();k=np.array([len(re.sub(r'\W','',z))+1.6 for z in w],float);c_=np.r_[0,np.cumsum(k)/k.sum()];u,v=b[2*q],b[2*q+1]
        for z in range(len(w)): P.append(dict(f=i,p=w[z],a=round(T+u+(v-u)*c_[z],3),b=round(T+u+(v-u)*c_[z+1],3)))
    out+= [x];pa=PAUSA.get(i,.14);out+=[np.zeros(int(pa*sr),np.float32)];T+=d+pa
y=np.concatenate([np.zeros(int(.12*sr),np.float32)]+out);y=y/np.abs(y).max()*.9;sf.write(f'{R}/public/voz.wav',y,sr);json.dump(P,open(f'{R}/public/palabras.json','w'),ensure_ascii=False)
for i in range(len(L)): q=[p for p in P if p['f']==i];print(i,q[0]['a'],q[-1]['b'],L[i])
print('total',len(y)/sr)
