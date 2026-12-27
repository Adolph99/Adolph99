"""solape real (siluetas alfa) entre platos visibles a lo largo del vídeo"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../src'); import escenas as e, numpy as np, cv2
from PIL import Image
A={n:np.asarray(Image.open(e.HERE+f'/../public/platos/{n}.png').convert('RGBA').resize((120,int(120*Image.open(e.HERE+f'/../public/platos/{n}.png').size[1]/Image.open(e.HERE+f'/../public/platos/{n}.png').size[0]))))[...,3]>128 for n in [m[0] for *_,M in e.P for m in M]}
seq=[(n,x,y,an,e.T[n]-.10,(e.T[e.P[i+1][0]]+.3 if c in("PAN","CRI","NIC","HND","SLV","GTM") else e.T['PAN']+.3 if c=='COL' else 99),e.CHICO) for i,(c,*_,M) in enumerate(e.P) for n,_,x,y,an in M]
def masc(items,t,S=14):
    B=[]
    for n,x,y,an,b,fin,ch in items:
        if not b+.05<t<fin: continue
        w=an*1.12*e.clamp((A[n].shape[1]/A[n].shape[0])**.5,.95,1.22)*e.talla(t,b,ch); m=A[n]; W=max(int(w*S),2); H=int(W*m.shape[0]/m.shape[1]); cv=np.zeros((1500,1500),bool)
        X=int((x+125)*S)-W//2; Y=int((-float(e.geo.my(y))*360+float(e.geo.my(35))*360)*S)*(1 if e.geo.my(-10)<e.geo.my(10) else -1)-H//2+100
        k=cv2.resize(m.astype(np.uint8),(W,H))>0; x0,y0=max(X,0),max(Y,0); q=k[y0-Y:1500-Y,x0-X:1500-X]; cv[y0:y0+q.shape[0],x0:x0+q.shape[1]]=q; B.append((n,cv,k.sum()))
    return B
def mira(items,ts,titulo):
    P={}
    for t in ts:
        B=masc(items,t)
        for i in range(len(B)):
            for j in range(i):
                o=(B[i][1]&B[j][1]).sum()/min(B[i][2],B[j][2])
                if o>.002: k=(B[j][0],B[i][0]); P.setdefault(k,[]).append((round(t,1),round(100*o,1)))
    print(titulo, {k:(v[0][0],v[-1][0],max(q[1] for q in v)) for k,v in P.items()} or 'sin choques')
mira(seq,np.arange(e.T1,e.T_FIN,.15),'recorrido'); C=[(n,x,y,an,0,99,e.CHICO_CORO) for n,x,y,an in e.CORO]; mira(C,[.4],'vista general, entrada'); mira(C,[2.],'vista general, asentados')
print('segundos hasta el siguiente:',{a[0]:round(b[4]-a[4],2) for a,b in zip(seq,seq[1:])})
