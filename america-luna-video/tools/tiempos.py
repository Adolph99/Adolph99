"""public/voz.wav + public/asr.json (palabra, segundo; de Parakeet con sherpa-onnx) + guion.txt -> public/palabras.json"""
import json,os,re,unicodedata,numpy as np,soundfile as sf
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
nz=lambda s:re.sub(r'[^\w%]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
CIF={'74%':'setenta y cuatro por ciento','99%':'noventa y nueve por ciento','75':'setenta y cinco','38':'treinta y ocho','42':'cuarenta y dos'}
x,sr=sf.read(R+'public/voz.wav');h=int(.01*sr);e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]);son=e>.012;D=len(x)/sr
A=json.load(open(R+'public/asr.json'));W=[]
for i,(p,t) in enumerate(A):
    s=A[i+1][1] if i+1<len(A) else D;c=CIF.get(nz(p));q=c.split() if c else [nz(p)]
    # fin sonoro del tramo, para no repartir el silencio
    f=np.where(son[int(t*100):int(s*100)])[0];s2=t+(f[-1]+1)/100 if len(f) else s;k=np.array([len(z)+1.2 for z in q]);a=np.r_[0,np.cumsum(k)/k.sum()]
    W+=[[z,t+(s2-t)*a[j],t+(s2-t)*a[j+1]] for j,z in enumerate(q)]
G=[(f,p) for f,l in enumerate(l.strip() for l in open(R+'guion.txt') if l.strip()) for p in l.split()];P=[];i=0
for f,p in G:
    while W[i][0]!=nz(p):
        assert len(W[i][0])<=2,(p,W[i]);i+=1          # muletilla suelta del reconocedor
    P.append(dict(f=f,p=p,a=W[i][1],b=W[i][2]));i+=1
for i,p in enumerate(P):                              # tras una pausa, el arranque es el del sonido
    j=int(p['a']*100);v=son[max(j-25,0):j+25];o=[max(j-25,0)+k for k in range(1,len(v)) if v[k] and not v[max(k-7,0):k].any()]
    if o and (i==0 or P[i-1]['f']!=p['f'] or P[i-1]['p'][-1] in ',:.?!'): p['a']=min(o,key=lambda z:abs(z-j))/100
    if i: p['a']=max(p['a'],P[i-1]['a']+.05);P[i-1]['b']=min(P[i-1]['b'],p['a'])
for p in P:p['a']=round(p['a'],3);p['b']=round(max(p['b'],p['a']+.08),3)
json.dump(P,open(R+'public/palabras.json','w'),ensure_ascii=False)
for f in sorted({p['f'] for p in P}): print(f,' '.join(f"{p['p']}@{p['a']:.2f}" for p in P if p['f']==f),'→',[p for p in P if p['f']==f][-1]['b'])
