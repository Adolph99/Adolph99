"""Voz provisional con Kokoro -> build/voz.wav y datos/frases.json ([ini, fin, texto] por frase). Uso: voz.py carpeta_modelo [voz] [velocidad]"""
import sys,re,json,os,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); D=sys.argv[1]; V=sys.argv[2] if len(sys.argv)>2 else 'em_alex'; S=float(sys.argv[3]) if len(sys.argv)>3 else 1.08
K=Kokoro(D+'/kokoro-v1.0.onnx',D+'/voices-v1.0.bin'); O=[]; A=[np.zeros(3600)]; t=.15
for p in open(R+'/guion-tts.txt',encoding='utf8').read().strip().split('\n\n'):
    F=re.findall(r'[^.?!]+[.?!]',p)
    for i,f in enumerate(F):
        a,sr=K.create(f.strip(),voice=V,speed=S,lang='es-419' if V!='x' else 'es'); n=np.where(np.abs(a)>.012)[0]; a=a[max(0,n[0]-360):n[-1]+1200]
        O.append([round(t,3),round(t+len(a)/sr,3),f.strip()]); g=np.zeros(int(sr*(.42 if i==len(F)-1 else .2))); A+=[a,g]; t+=(len(a)+len(g))/sr
x=np.concatenate(A); sf.write(R+'/build/voz.wav',x/np.abs(x).max()*.9,sr); json.dump(O,open(R+'/datos/frases.json','w'),ensure_ascii=False,indent=0)
for o in O: print(*o)
print('total',len(x)/sr)
