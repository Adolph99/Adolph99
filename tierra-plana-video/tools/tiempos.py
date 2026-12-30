"""guion.json + audio/palabras.json (tools/reconocer.py) → src/tiempos.json, casando palabra por palabra."""
import json,re,unicodedata,difflib
n=lambda w:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',w.lower()))
NUM={'15':'quince','24':'veinticuatro','30':'treinta','100':'cien','11':'once'}
R=[(NUM.get(n(w[0]),n(w[0])),w[1],w[2]) for w in json.load(open('audio/palabras.json'))]
G=[(e['id'],w) for e in json.load(open('guion.json'))['escenas'] for w in e['texto'].split()]
T=[None]*len(G)
for a,i,j,k in difflib.SequenceMatcher(None,[n(w) for _,w in G],[r[0] for r in R],autojunk=False).get_matching_blocks() and [(0,b.a,b.b,b.size) for b in difflib.SequenceMatcher(None,[n(w) for _,w in G],[r[0] for r in R],autojunk=False).get_matching_blocks()]:
    for q in range(k): T[i+q]=R[j+q][1:]
f=[i for i,t in enumerate(T) if t is None]; print('sin casar:',[G[i][1] for i in f])
for i in f: T[i]=(T[i-1][1]+.02,T[i+1][0]-.02)
E={}
for (s,w),(a,b) in zip(G,T): E.setdefault(s,[]).append([w,round(a,2),round(max(b,a+.05),2)])
json.dump({'voz':True,'escenas':E},open('src/tiempos.json','w'),ensure_ascii=False)
for s in E: print(s,E[s][0][1],E[s][-1][2])
