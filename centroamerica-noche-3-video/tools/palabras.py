"""Segundo de cada palabra: reconoce la voz con un modelo CTC y casa lo reconocido con el guion -> publicar/palabras.json"""
import sherpa_onnx,wave,numpy as np,json,re,sys,unicodedata,difflib,os,subprocess
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');M=sys.argv[1]
pcm=subprocess.run(['ffmpeg','-v','error','-i',R+'/public/voz.wav','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout;s=np.frombuffer(pcm,np.float32)
r=sherpa_onnx.OfflineRecognizer.from_nemo_ctc(model=M+'/model.onnx',tokens=M+'/tokens.txt',num_threads=4)
# corta en silencios en trozos de ~15 s
e=np.array([np.abs(s[i:i+800]).max() for i in range(0,len(s)-800,800)]);cor=[0];t=0
while len(s)/16000-cor[-1]>18:
    a=int((cor[-1]+9)*20);b=int((cor[-1]+17)*20);w=np.convolve(e,np.ones(5)/5,'same')[a:b];cor.append((a+int(w.argmin()))/20)
cor.append(len(s)/16000);L=[]
for a,b in zip(cor,cor[1:]):
    st=r.create_stream();st.accept_waveform(16000,s[int(a*16000):int(b*16000)]);r.decode_stream(st);q=st.result
    for tk,tt in zip(q.tokens,q.timestamps):
        for j,c in enumerate(tk.replace('▁',' ')): L.append((c,a+tt+.0*j))
n=lambda x:''.join(c for c in unicodedata.normalize('NFD',x.lower()) if c.isalnum())
print(''.join(c for c,_ in L))
rec=[(n(c),t) for c,t in L if n(c)];txt=open(R+'/guion_tts.txt').read();i=txt.index('Mira justo');W=txt[i:].split();car=[(c,k) for k,w in enumerate(W) for c in n(w)]
sm=difflib.SequenceMatcher(None,''.join(c for c,_ in car),''.join(c for c,_ in rec),autojunk=False);T={}
for a,b,l in sm.get_matching_blocks():
    for j in range(l): T.setdefault(car[a+j][1],[]).append(rec[b+j][1])
x=[(k,min(v)) for k,v in T.items()];ini=np.interp(range(len(W)),[k for k,_ in x],[v for _,v in x]);falta=[W[k] for k in range(len(W)) if k not in T]
fin=[min(ini[k+1] if k+1<len(W) else 1e9,max(T.get(k,[ini[k]]))+.28) for k in range(len(W))];fin[-1]=min(fin[-1],len(s)/16000)
json.dump([dict(p={'Kurú,':'Kourou,'}.get(w,w),a=round(float(a),2),b=round(float(b),2)) for w,a,b in zip(W,ini,fin)],open(R+'/publicar/palabras.json','w'),ensure_ascii=False,indent=0)
print('sin casar:',falta);print(' '.join(f'{w}@{a:.1f}' for w,a in zip(W,ini)))
