"""Casa el texto de los subtítulos con los tiempos de whisper -> datos/subs.json ([ini, fin, texto])."""
import json,os,difflib,unicodedata,re
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); n=lambda x:''.join(c for c in unicodedata.normalize('NFD',x.lower()) if c.isalnum())
W=json.load(open(R+'/datos/whisper.json'))
S=[l.strip() for l in open(R+'/subtitulos.txt') if l.strip()]
A=[(c,i) for i,l in enumerate(S) for c in n(l)]
B=[(c,w[1]+(w[2]-w[1])*k/max(1,len(n(w[0]))),w[1]+(w[2]-w[1])*(k+1)/max(1,len(n(w[0])))) for w in W for k,c in enumerate(n(w[0]))]
T={}
for a,b,l in difflib.SequenceMatcher(None,''.join(x[0] for x in A),''.join(x[0] for x in B),autojunk=False).get_matching_blocks():
    for j in range(l): T.setdefault(A[a+j][1],[]).append((B[b+j][1],B[b+j][2]))
O=[]
for i,l in enumerate(S): O.append([round(min(t[0] for t in T[i]),2),round(max(t[1] for t in T[i]),2),l,len(T[i])/len(n(l))])
for i in range(len(O)-1):
    g=O[i+1][0]-O[i][1]; O[i][1]=O[i+1][0] if g<.45 else round(O[i][1]+.25,2)
for o in O:
    if o[3]<.75 or o[1]-o[0]<.7 or len(o[2])/(o[1]-o[0])>24: print('revisar',o)
json.dump([o[:3] for o in O],open(R+'/datos/subs.json','w'),ensure_ascii=False,indent=0); print(len(O),O[-1])
