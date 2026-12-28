"""Motor: luz lineal en coma flotante, recortes reales del Hubble, estrellas y acabado. Coordenadas en 1080x1920."""
import os,json,re,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=json.load(open(R+'/datos/palabras.json'));nz=lambda s:re.sub(r'\W','',s.lower())
def T(frase,fin=False,n=0):
    q=[nz(x) for x in frase.split()];w=[nz(p['p']) for p in P];r=[i for i in range(len(w)-len(q)+1) if w[i:i+len(q)]==q];assert r,frase;i=r[n];return P[i+len(q)-1]['b'] if fin else P[i]['a']
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def ss(t,a,b): x=np.clip((t-a)/(b-a),0,1);return x*x*x*(x*(6*x-15)+10)
def sal(t,a,b): x=np.clip((t-a)/(b-a),0,1);return 1-(1-x)**3
mix=lambda a,b,k:a+(b-a)*k
class L:                       # tamaño del lienzo
    W=540;H=960;K=.5
def lienzo(c=0.): return np.full((L.H,L.W,3),c,np.float32)
class Img:
    """imagen con copias reducidas, para que no parpadee al encoger"""
    def __init__(s,a):
        s.n=[np.ascontiguousarray(a.astype(np.float32))]
        while min(s.n[-1].shape[:2])>5: h,w=s.n[-1].shape[:2];s.n.append(cv2.resize(s.n[-1],(max(w//2,1),max(h//2,1)),interpolation=cv2.INTER_AREA))
        s.h,s.w=a.shape[:2]
def pon(C,im,x,y,ancho,giro=0.,g=1.,aplasta=1.,modo='suma',color=None):
    """suma una imagen centrada en (x,y) con «ancho» píxeles (de 1080)"""
    x*=L.K;y*=L.K;e=ancho*L.K/im.w
    if e<=0 or np.max(g)<=0: return
    q=0
    while e*2**q<.6 and q<len(im.n)-1: q+=1
    a=im.n[q];h,w=a.shape[:2];ex=ancho*L.K/w;ey=ex*(im.h/h)/(im.w/w)*aplasta;c,s=math.cos(giro),math.sin(giro);bx=abs(c)*w*ex/2+abs(s)*h*ey/2+2;by=abs(s)*w*ex/2+abs(c)*h*ey/2+2
    x0,x1,y0,y1=int(max(math.floor(x-bx),0)),int(min(math.ceil(x+bx),L.W)),int(max(math.floor(y-by),0)),int(min(math.ceil(y+by),L.H))
    if x1<=x0 or y1<=y0: return
    M=np.array([[c*ex,-s*ey,0],[s*ex,c*ey,0]],np.float64);M[:,2]=np.array([x-x0-.5,y-y0-.5])-M[:,:2]@np.array([(w-1)/2,(h-1)/2]);b=cv2.warpAffine(a,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
    if b.ndim==2: b=b[...,None]
    b=b*(g if color is None else np.asarray(color,np.float32)*g)
    if modo=='suma': C[y0:y1,x0:x1]+=b
    else: return b,(x0,y0,x1,y1)
_n=lambda s,r:np.exp(-(np.hypot(*np.mgrid[-r:r+1,-r:r+1]))**2/(2*s*s)).astype(np.float32)
def estrellas(C,xy,rgb,tam):
    """puntos con brillo repartido entre píxeles; tam en px de 1080"""
    x=xy[:,0]*L.K-.5;y=xy[:,1]*L.K-.5;ok=(x>1)&(x<L.W-3)&(y>1)&(y<L.H-3)&(rgb.max(-1)>1e-4);x,y,rgb=x[ok],y[ok],rgb[ok];tam=np.broadcast_to(tam,ok.shape)[ok]
    for a,b in((0,2.2),(2.2,3.6),(3.6,99)):
        k=(tam>=a)&(tam<b)
        if not k.any(): continue
        B=np.zeros((L.H,L.W,3),np.float32);X,Y,G=x[k],y[k],rgb[k];i,j=X.astype(int),Y.astype(int);u,v=(X-i)[:,None],(Y-j)[:,None]
        for dx,dy,w in((0,0,(1-u)*(1-v)),(1,0,u*(1-v)),(0,1,(1-u)*v),(1,1,u*v)): np.add.at(B,(j+dy,i+dx),(G*w).astype(np.float32))
        s=tam[k].mean()*L.K*.42;C+=cv2.GaussianBlur(B,(0,0),max(s,.45))*max(2*math.pi*s*s,1.27)
def halo(C,x,y,r,col,g=1.,pot=2.):
    """resplandor redondo"""
    x*=L.K;y*=L.K;r*=L.K;x0,x1,y0,y1=int(max(x-r,0)),int(min(x+r+1,L.W)),int(max(y-r,0)),int(min(y+r+1,L.H))
    if x1<=x0 or y1<=y0: return
    Y,X=np.mgrid[y0:y1,x0:x1];q=np.hypot(X-x,Y-y)/r;d=(np.exp(-q*q*5.*pot/2)*np.clip((1-q)*3,0,1))**1.;C[y0:y1,x0:x1]+=(d[...,None]*np.asarray(col)*g).astype(np.float32)
def aro(C,x,y,r,gr,col,g=1.):
    x*=L.K;y*=L.K;r*=L.K;gr=max(gr*L.K,.7);Y,X=np.mgrid[:L.H,:L.W];d=np.hypot(X-x,Y-y)-r;C+=(np.exp(-(d/gr)**2)[...,None]*np.asarray(col)*g).astype(np.float32)
def trazo(C,pts,gr,col,g=1.):
    """línea suave; pts en 1080, brillo por punto opcional"""
    if len(pts)<2: return
    B=np.zeros((L.H,L.W),np.uint8);q=(np.asarray(pts)*L.K*16).astype(np.int32);cv2.polylines(B,[q],False,255,max(1,round(gr*L.K)),cv2.LINE_AA,4);C+=B[...,None].astype(np.float32)/255*np.asarray(col,np.float32)*g
def rayas(C,A,B,col,gr=1.6,g=1.):
    """trazos rectos con color propio"""
    D=np.zeros_like(C);a=(A*L.K*16).astype(np.int32);b=(B*L.K*16).astype(np.int32);e=max(1,round(gr*L.K))
    for p,q,c in zip(a,b,col):
        if c.max()>.004 and -4e4<p[0]<4e4 and -4e4<p[1]<4e4 and abs(q).max()<4e4: cv2.line(D,p.tolist(),q.tolist(),[float(v) for v in c],e,cv2.LINE_AA,4)
    C+=D*g
def tex(s,tam,fuente='bc500'):
    f=ImageFont.truetype(f'{R}/public/fonts/{fuente}.ttf',int(tam*2));b=f.getbbox(s);m=Image.new('L',(b[2]-b[0]+24,b[3]-b[1]+24));ImageDraw.Draw(m).text((12-b[0],12-b[1]),s,font=f,fill=255);return Img(np.asarray(m,np.float32)[...,None].repeat(3,2)/255)
def ruido(h,w,oct,sem):
    g=np.random.default_rng(sem);o=np.zeros((h,w),np.float32);k=1.
    for e in oct: o+=k*cv2.resize(g.normal(size=(max(int(e*h/max(h,w))+2,2),max(int(e*w/max(h,w))+2,2))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);k*=.55
    return o
_z=None
def recursos():
    global _z
    if _z: return _z
    z=np.load(R+'/recursos/xdf.npz');d=z['datos'].astype(np.float32);o=0;S=[]
    for (h,w) in z['tam']: S.append(d[o:o+h*w*3].reshape(h,w,3));o+=h*w*3
    ar=z['area'];gr=[i for i in range(len(S)) if ar[i]>150][:260];gr=[i for k,i in enumerate(gr) if k not in(9,25,96)]          # 9 y 25 son estrellas de la Vía Láctea; 96 está cortada
    def norma(a): return a/max(np.percentile(a.max(-1),99.3),.03)*.9
    _z=dict(resto=z['resto'].astype(np.float32),pos=z['pos'],S=S,area=ar,gal=[Img(norma(S[i])) for i in gr],garea=ar[gr],m83=Img(np.load(R+'/recursos/m83.npz')['a'].astype(np.float32)));return _z
def paleta(n,g):
    t=g.random(n)[:,None];return np.where(t<.3,[1,.70,.45],np.where(t<.65,[1,.94,.88],[.62,.78,1])).astype(np.float32)
# --- acabado y subtítulos --------------------------------------------------------------------------------
def acaba(C,f,brillo=.5,vin=.32,grano=.014):
    d=cv2.resize(C,(L.W//4,L.H//4),interpolation=cv2.INTER_AREA);d=np.clip(d-.35,0,6);b=cv2.GaussianBlur(d,(0,0),7*L.K/2*1.3)*.6+cv2.GaussianBlur(d,(0,0),24*L.K/2*1.3)*.5;C=C+cv2.resize(b,(L.W,L.H),interpolation=cv2.INTER_LINEAR)*brillo
    C=1-np.exp(-np.clip(C,0,None)*1.25);o=np.clip(np.clip(C,0,1)**(1/2.2)-.022,0,1)*1.022;Y,X=np.mgrid[-1:1:L.H*1j,-1:1:L.W*1j];o=o*(1-vin*np.clip(np.hypot(X*.75,Y)-.5,0,1)**1.5)[...,None]
    if grano: o=o+np.random.default_rng(f).normal(0,grano,(L.H,L.W,1))*(1.15-o.mean(-1,keepdims=True))
    return o.astype(np.float32)
def fondo(C,cx,cy,r,col):
    """resplandor de color muy ancho, para que el espacio no sea un negro plano"""
    Y,X=np.mgrid[:L.H,:L.W].astype(np.float32);C+=np.exp(-(((X/L.K-cx)/r)**2+((Y/L.K-cy)/(r*1.35))**2))[...,None]*np.asarray(col,np.float32);return C
# color por escena: (viveza, contraste, luz)
COL=dict(apaga=(.55,.30,1.08),luz=(.50,.28,1.08),camino=(.50,.25,1.10),malla=(.60,.25,1.12),cien=(.65,.25,1.12),foto=(.60,.34,1.06),sol=(.30,.30,1.04),otro1=(.50,.28,1.12),otro2=(.50,.28,1.12),ocular=(.45,.20,1.12),pizarra=(.55,.22,1.16),placa=(.40,.26,1.12),pruebas=(.60,.34,1.06),otro3=(.50,.28,1.12),noche=(.55,.26,1.16))
def gradua(o,n):
    """viveza (sube más lo apagado), curva suave, sombras azuladas y luces cálidas"""
    v,c,g=COL[n];o=np.clip(o*g,0,1.2);o=np.where(o>.8,.8+.2*np.tanh((o-.8)/.2),o);y=(o@np.array([.25,.62,.13],np.float32))[...,None];s=o.max(-1,keepdims=True)-o.min(-1,keepdims=True);o=y+(o-y)*(1+v*(1-np.clip(s,0,1))*np.clip(y*9,.25,1))
    o=np.clip(o,0,1);o=o+c*o*(1-o)*(o-.36);y=np.clip(y,0,1);o=o+np.array([-.006,.000,.016],np.float32)*(1-y)**4*np.clip(y*14,0,1)+np.array([.016,.005,-.012],np.float32)*y*y;return np.clip(o,0,1)
S_=[]
FL={'el','la','los','las','un','una','de','del','al','a','en','y','que','no','se','tu','ni','por','es','para','con','su','esa','esta','lo','ha','más','le','te','qué'}
def _sub():
    g=[]
    def cierra():
        nonlocal g
        if g: S_.append([g[0]['a']-.05,g[-1]['b'],' '.join(x['p'] for x in g)]);g=[]
    for i,w in enumerate(P):
        g.append(w);n=len(' '.join(x['p'] for x in g));q=P[i+1] if i+1<len(P) else None
        if re.search(r'[.,:?!…]$',w['p']) or q is None or q['f']!=w['f']: cierra()
        elif n+1+len(q['p'])>23 or (n>=13 and nz(w['p']) not in FL):
            k=[]
            while len(g)>1 and nz(g[-1]['p']) in FL: k.insert(0,g.pop())
            cierra();g=k
    i=0
    while i<len(S_)-1:
        if len(S_[i+1][2])<=9 and len(S_[i][2])+len(S_[i+1][2])<24 and S_[i][2][-1] not in '.?…:': S_[i][1]=S_[i+1][1];S_[i][2]+=' '+S_.pop(i+1)[2]
        else: i+=1
    i=0
    while i<len(S_)-1:                                         # una palabra suelta se une a lo que sigue
        a,b=S_[i],S_[i+1]
        if len(a[2])<=9 and a[2][-1] not in '.,?!…:' and len(a[2])+len(b[2])<25: b[0]=a[0];b[2]=a[2]+' '+b[2];S_.pop(i)
        else: i+=1
    k=0                                                        # un subtítulo de menos de 0,35 s se reparte con el siguiente
    for i in range(len(S_)-1):
        a,b=S_[i],S_[i+1];na,nb=len(a[2].split()),len(b[2].split())
        if b[0]-a[0]<.35 and a[2][-1] not in '.,?!…:':
            w=(a[2]+' '+b[2]).split();c=min(range(1,len(w)),key=lambda c:abs(len(' '.join(w[:c]))-len(' '.join(w[c:]))));a[2]=' '.join(w[:c]);b[2]=' '.join(w[c:]);a[1]=P[k+c-1]['b'];b[0]=P[k+c]['a']-.05;na=c
        k+=na
    for i,s in enumerate(S_): s[1]=min(s[1]+.45,S_[i+1][0]) if i+1<len(S_) else s[1]+.35
_sub();_c={}
def subtitula(o,t):
    for a,b,x in S_:
        if a<=t<b:
            if x not in _c:
                z=int(92*L.K);F=lambda z:ImageFont.truetype(R+'/public/fonts/bc600.ttf',z)
                while F(z).getlength(x)>L.W*.70: z-=1
                m=Image.new('L',(L.W,L.H));ImageDraw.Draw(m).text((L.W*.485,L.H*.645),x,font=F(z),fill=255,anchor='mm');m=np.asarray(m,np.float32)/255;_c.clear();_c[x]=(m[...,None],np.clip(cv2.GaussianBlur(m,(0,0),13*L.K)*1.9,0,1)[...,None])
            m,s=_c[x];k=min(1,(t-a)/.10+.25);return o*(1-s*.74*k)*(1-m*k)+m*k*np.array([1,.985,.95],np.float32)
    return o
