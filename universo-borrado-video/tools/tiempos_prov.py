"""Tiempos provisionales de cada palabra (espeak-ng solo como cronómetro) -> datos/palabras.json. Con la voz definitiva se sustituye ese archivo."""
import subprocess,re,json,os,io,wave
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T=.25;P=[]
for i,l in enumerate(x.strip() for x in open(R+'/guion_tts.txt') if x.strip()):
    for s in re.split(r'(?<=[,:?.!…])\s+',l):
        b=subprocess.run(['espeak-ng','-v','es-419','-s','188','--stdout',s],capture_output=True).stdout
        w=wave.open(io.BytesIO(b));d=(len(b)-44)/2/w.getframerate()-.2
        q=s.split();k=[len(re.sub(r'\W','',z))+1.6 for z in q];S=sum(k);c=0
        for z,n in zip(q,k): P.append(dict(f=i,p=z,a=round(T+d*c/S,3),b=round(T+d*(c+n)/S,3)));c+=n
        T+=d+{',':.13,':':.2,'.':.32,'?':.5,'…':.45}.get(s[-1],.08)
    T+=.3
json.dump(P,open(R+'/datos/palabras.json','w'),ensure_ascii=False)
for f in sorted({p['f'] for p in P}): q=[p for p in P if p['f']==f];print(f,' '.join(f"{p['p']}@{p['a']:.1f}" for p in q),'->',q[-1]['b'])
