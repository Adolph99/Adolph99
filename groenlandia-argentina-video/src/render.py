"""python3 src/render.py hoja salida.jpg 1 2 3 …   |   python3 src/render.py tramo salida.mp4 parte partes   (ESC=.5 → 540×960, SS=2, FPS=30, CRF=20, GUIA=1 pinta la zona segura)"""
import os,sys,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
os.environ.setdefault('LP_NUM_THREADS','1' if len(sys.argv)>1 and sys.argv[1]=='tramo' else '4')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from motor import Motor
from geometria import v3
import escenas as E
ESC=float(os.environ.get('ESC','.5'));SS=float(os.environ.get('SS','2'));FPS=int(os.environ.get('FPS','30'));CRF=os.environ.get('CRF','20');W,H=round(1080*ESC),round(1920*ESC)
FT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public','fonts','bc%d.ttf');_f={}
def fu(p,s):
    k=(p,round(s*ESC*2)/2)
    if k not in _f:_f[k]=ImageFont.truetype(FT%p,k[1])
    return _f[k]
COLP={**dict.fromkeys(['groenlandia'],(1.,.73,.26)),'argentina':(.55,.83,1.),'espana':(1.,.47,.42),'rusia':(1.,.47,.55),'africa':(1.,.73,.26),'ocho':(1.,.73,.26),'catorce':(1.,.73,.26),'doble':(1.,.73,.26),'redonda':(1.,.73,.26)}
def trozos():
    T=[];L=lambda c:len(' '.join(x['p'] for x in c))
    def parte(c):                                              # el corte más equilibrado que quepa
        if L(c)<=27: return [c]
        k=min(range(1,len(c)),key=lambda i:(max(L(c[:i]),L(c[i:])) if L(c)<=54 else abs(L(c[:i])-L(c)/3))+4*(len(c[i-1]['p'])<4))
        return parte(c[:k])+parte(c[k:])
    for f in sorted({p['f'] for p in E.PW}):
        c=[];q=[p for p in E.PW if p['f']==f]
        for i,p in enumerate(q):
            c.append(p)
            if i==len(q)-1 or p['p'][-1] in '.?:!' or (p['p'][-1] in ',…' and L(c)>9): T+=parte(c);c=[]
    return T
TR=trozos()
def nave(rumbo,t,S=4):
    """carabela pequeña en 3D, iluminada por caras"""
    n=150*S;im=Image.new('RGBA',(n,n));d=ImageDraw.Draw(im);X=np.linspace(-1,1,11);B=lambda x:.27*(1-abs(x)**2.6);F=[]
    def sec(x): b=B(x);z=.20+.20*abs(x)**2.2+(.10 if x<-.5 else 0);return np.array([[x,-b,z],[x*.93,-b*.6,0],[x*.93,b*.6,0],[x,b,z]])
    for a,b in zip(X[:-1],X[1:]):
        p,q=sec(a),sec(b);F+=[(np.array([p[i],q[i],q[i+1],p[i+1]]),(.50,.29,.15)) for i in range(3)];F.append((np.array([p[0],q[0],q[3],p[3]])-[0,0,.05],(.66,.45,.26)))
    for x,w,z0,z1 in((.42,.30,.42,1.02),(-.12,.40,.40,1.32),(-.66,.24,.48,.95)):
        F.append((np.array([[x-.02,0,.1],[x+.02,0,.1],[x+.02,0,z1+.12],[x-.02,0,z1+.12]]),(.35,.2,.1)));v=np.linspace(-1,1,7)
        for a,b in zip(v[:-1],v[1:]): g=lambda y:x+.16*(1-y*y)+.02;F.append((np.array([[g(a),a*w,z0],[g(b),b*w,z0],[x+.04,b*w*.85,z1],[x+.04,a*w*.85,z1]]),(.97,.93,.84)))
    an=rumbo;ro=.07*np.sin(t*2.6);R1=np.array([[1,0,0],[0,np.cos(ro),-np.sin(ro)],[0,np.sin(ro),np.cos(ro)]]);R2=np.array([[np.cos(an),-np.sin(an),0],[np.sin(an),np.cos(an),0],[0,0,1]]);el=.85;R3=np.array([[1,0,0],[0,np.sin(el),np.cos(el)],[0,-np.cos(el),np.sin(el)]]);Q=R3@R2@R1;L=np.array([-.45,.45,.77]);L/=np.linalg.norm(L);o=[]
    for p,c in F:
        q=p@Q.T;m=np.cross(q[1]-q[0],q[2]-q[0]);m/=np.linalg.norm(m)+1e-9;m=m if m[2]>0 else -m;o.append((q[:,2].mean(),q,np.array(c)*(.42+.68*max(m@L,0))))
    for _,q,c in sorted(o,key=lambda a:a[0]): d.polygon([(n/2+x*n*.36,n*.62-y*n*.36) for x,y,_ in q],fill=tuple(int(255*min(v,1)) for v in c)+(255,))
    return im
def capa(M,e,t):
    cap=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(cap);p0,p1,x,a=e['barco']
    if a>.01:
        L=lambda u:M.punto(v3(p0[0]+(p1[0]-p0[0])*u,E.LA(E.Y(p0[1])+(E.Y(p1[1])-E.Y(p0[1]))*u)),e)[0]*ESC
        A,B=L(0),L(1);n=int(np.linalg.norm(B-A)/(25*ESC))
        for i in range(n):
            u=i/n
            q,r=L(u),L(u+.55/n);on=u<x;d.line([*q,*r],fill=(255,186,66,int(a*(255 if on else 95))),width=max(round(6*ESC),1))
        for u in(0,1): q=L(u);r=8*ESC;d.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r],fill=(255,255,255,int(255*a)))
        q=L(x);v=B-A;s=round(158*ESC);im=nave(np.arctan2(-v[1],v[0]),t).resize((s,s),Image.LANCZOS);im.putalpha(im.getchannel('A').point(lambda z:int(z*a)));cap.alpha_composite(im,(int(q[0]-s/2),int(q[1]-s*.60)))
    for s,sz,an,(dx,dy),al,c in e['txt']:
        if an is None: x,y=dx,dy
        else:
            x,y=M.punto(v3(*an),e)[0]
            if dy: r=[M.punto(l['M']@q,e)[0] for l in e['pz'] if l['g']=='GRL' for q in M.G['GRL']['b'][::40,:3]];y=max(q[1] for q in r)+52
        f=fu(700 if sz>90 else 600,sz);l=f.getlength(s)/ESC/2;x=np.clip(x,92+l,912-l);y=np.clip(y,346+sz*.45,1215);d.text((x*ESC,y*ESC),s,font=f,fill=tuple(int(v*255) for v in c)+(int(255*al),),anchor='mm')
    for i,c in enumerate(TR):
        a0=c[0]['a']-.10 if i else -1;sg=TR[i+1][0]['a']-.10 if i+1<len(TR) else 99;a1=sg if sg-c[-1]['b']<.9 else c[-1]['b']+.35
        if a0<=t<a1:
            f=fu(600,70);sp=f.getlength(' ');L=[f.getlength(p['p']) for p in c];tot=sum(L)+sp*(len(c)-1);assert tot<826*ESC,(c,tot/ESC);x=502*ESC-tot/2
            for p,l in zip(c,L): on=E.ss(t,p['a']-.09,p['a']+.05);q=COLP.get(E.nz(p['p']),(1,1,1));d.text((x,1290*ESC),p['p'],font=f,fill=tuple(int(v*255) for v in q)+(int(255*((.36 if i else .8)+(.64 if i else .2)*on)),),anchor='lm');x+=l+sp
            break
    return cap
def cuadro(M,t):
    e=E.estado(t,M);a=M.pinta(e);cap=capa(M,e,t);al=np.asarray(cap)[...,3].astype(np.float32)/255;so=lambda r,k:np.clip(cv2.GaussianBlur(al,(0,0),r*ESC)*k,0,.8)
    a=a*(1-np.maximum(so(5,1.3),so(16,.95))[...,None]);q=np.asarray(cap).astype(np.float32)/255;a=a*(1-q[...,3:])+q[...,:3]*q[...,3:]
    if os.environ.get('GUIA'): a=a.copy();cv2.rectangle(a,(int(86*ESC),int(346*ESC)),(int(918*ESC),int(1344*ESC)),(1,0,1),1)
    n=(np.random.default_rng(int(t*1000)).random((H,W,1),np.float32)-.5)/255;return np.clip((a+n)*255+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    M=Motor(W,H,SS)
    if sys.argv[1]=='hoja':
        ts=[float(x) for x in sys.argv[3:]];Q=[cuadro(M,t) for t in ts];n=min(len(Q),6);Q+=[Q[0]*0]*(-len(Q)%n);cv2.imwrite(sys.argv[2],np.vstack([np.hstack(Q[i:i+n]) for i in range(0,len(Q),n)])[...,::-1],[1,92])
    else:
        p,n=int(sys.argv[3]),int(sys.argv[4]);N=round(E.DUR*FPS);a,b=N*p//n,N*(p+1)//n
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf',CRF,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-threads','1',sys.argv[2]],stdin=subprocess.PIPE)
        for i in range(a,b): ff.stdin.write(cuadro(M,i/FPS).tobytes())
        ff.stdin.close();ff.wait()
