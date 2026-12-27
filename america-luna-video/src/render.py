"""python3 src/render.py hoja salida.jpg 1 2 3 …   |   python3 src/render.py tramo salida.mp4 parte partes   (ESC=.5 → 540×960, SS=2, FPS=30, CRF=20)"""
import os,sys,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
os.environ.setdefault('LP_NUM_THREADS','1' if len(sys.argv)>1 and sys.argv[1]=='tramo' else '4')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from motor import Motor
import escenas as E
ESC=float(os.environ.get('ESC','.5'));SS=float(os.environ.get('SS','2'));FPS=int(os.environ.get('FPS','30'));CRF=os.environ.get('CRF','20');W,H=round(1080*ESC),round(1920*ESC)
FT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public','fonts','bc%d.ttf');_f={}
def fu(p,s):
    k=(p,round(s*ESC*2)/2)
    if k not in _f:_f[k]=ImageFont.truetype(FT%p,k[1])
    return _f[k]
NOM=dict(CAN='Canadá',USA='Estados Unidos',BRA='Brasil',ARG='Argentina',MEX='México',PER='Perú',COL='Colombia',BOL='Bolivia',VEN='Venezuela',PRY='Paraguay',CHL='Chile',CAM='Centroamérica',ESP='España')
AMA={E.nz(x) for x in 'Canadá Estados Unidos Brasil Argentina México Perú Colombia Bolivia Venezuela Paraguay Chile Centroamérica España América Luna setenta cuatro Noventa nueve cuarta mitad cinco treinta ocho cuarenta dos tres'.split()}
CORTE={0:['no'],14:['treinta','de'],4:['y']}
def trozos():
    T=[]
    for f in sorted({p['f'] for p in E.PW}):
        c=[];q=[p for p in E.PW if p['f']==f]
        for i,p in enumerate(q):
            if c and (len(' '.join(x['p'] for x in c+[p]))>30 or (c and E.nz(p['p']) in CORTE.get(f,[]) and not (f==14 and E.nz(p['p'])=='de' and c[-1]['p']!='millones'))): T.append(c);c=[]
            c.append(p)
            if p['p'][-1] in '.:?!,' and (len(' '.join(x['p'] for x in c))>9 or p['p'][-1]!=',') : T.append(c);c=[]
        if c:T.append(c)
    return T
TR=trozos()
def texto(d,x,y,s,f,c,a=1.,som=True,anc='mm'):
    if a<=.01: return
    q=tuple(int(v*255) for v in c)
    d.text((x*ESC,y*ESC),s,font=f,fill=q+(int(255*a),),anchor=anc,stroke_width=0)
def sombra(cap,r,k):
    a=np.asarray(cap)[...,3].astype(np.float32)/255;return np.clip(cv2.GaussianBlur(a,(0,0),r*ESC)*k,0,.85)
def cuadro(M,t):
    e=E.estado(t);a=M.pinta(e);cap=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(cap)
    for k,p,al,vu in e['rot']:
        x,y=M.proy(p,e)
        if not (40<x<1040 and 100<y<1300): continue
        y=min(y,1150) if abs(y-1215)<70 else y;texto(d,x,y,NOM[k],fu(600,42 if e['z']<120 else 48),(1,1,1),al)
    if e['cont']:
        s,c,al,g=e['cont'];mx,my=e['mxy'];r=1.7374*e['z'];y=max(my-r-40,372);texto(d,mx,y,s,fu(700,62*g),c,al)
    for al,n,v,(q,) in e['dato']:
        x=192 if q=='A' else e['mxy'][0];y=850 if q=='A' else 990;v=v.split('|');texto(d,x,y,n,fu(700,50),(1,1,1),al);texto(d,x,y+50,v[0],fu(700,50),(1.,.86,.12),al);texto(d,x,y+94,v[1],fu(600,40),(1.,.86,.12),al)
    for i,c in enumerate(TR):
        a0=c[0]['a']-.10;sg=TR[i+1][0]['a']-.10 if i+1<len(TR) else 99;a1=sg if sg-c[-1]['b']<.9 else c[-1]['b']+.35
        if a0<=t<a1:
            f=fu(600,66);sp=f.getlength(' ');L=[f.getlength(p['p']) for p in c];x=502*ESC-(sum(L)+sp*(len(c)-1))/2
            for p,l in zip(c,L):
                on=E.ss(t,p['a']-.09,p['a']+.05);col=(1.,.86,.12) if E.nz(p['p']) in AMA else (1,1,1);d.text((x,1222*ESC),p['p'],font=f,fill=tuple(int(v*255) for v in col)+(int(255*(.34+.66*on)),),anchor='lm');x+=l+sp
            break
    s=np.maximum(sombra(cap,5,1.3),sombra(cap,16,.95))[...,None];a=a*(1-s);q=np.asarray(cap).astype(np.float32)/255;a=a*(1-q[...,3:])+q[...,:3]*q[...,3:]
    n=(np.random.default_rng(int(t*1000)).random((H,W,1),np.float32)-.5)/255;return np.clip((a+n)*255+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    M=Motor(W,H,SS)
    if sys.argv[1]=='hoja':
        ts=[float(x) for x in sys.argv[3:]];I=[cuadro(M,t) for t in ts];n=min(len(I),8);I+=[I[0]*0]*(-len(I)%n);cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)])[...,::-1],[1,92])
    else:
        p,n=int(sys.argv[3]),int(sys.argv[4]);N=round(E.DUR*FPS);a,b=N*p//n,N*(p+1)//n
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf',CRF,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-threads','1',sys.argv[2]],stdin=subprocess.PIPE)
        for i in range(a,b): ff.stdin.write(cuadro(M,i/FPS).tobytes())
        ff.stdin.close();ff.wait()
