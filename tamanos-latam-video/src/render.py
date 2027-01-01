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
AM,CE,BL,GR=(1.,.73,.26),(.55,.83,1.),(1.,1.,1.),(.80,.85,.90)
def linea(d,y,partes,s,a,maxw=800):
    """una línea centrada en x=502 con trozos de distinto color; se encoge si no cabe"""
    while True:
        f=fu(600,s);w=[f.getlength(x) for x,_ in partes]
        if sum(w)<=maxw*ESC: break
        s-=1
    x=502*ESC-sum(w)/2
    for (q,c),l in zip(partes,w): d.text((x,y*ESC),q,font=f,fill=tuple(int(v*255) for v in c)+(int(255*a),),anchor='lm');x+=l
def capa(M,e,t):
    cap=Image.new('RGBA',(W,H),(0,0,0,0))
    for tipo,a,p,q,n in e['txt']:
        k=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(k)
        if tipo=='frase': linea(d,1190,[(p,BL)],100,a);linea(d,1284,[(q,AM if 'vida' in q else BL)],100,a)
        elif tipo=='mapa':
            linea(d,1180,[(p,AM),(' parecen' if '+' in p else ' parece',BL)],60,a)
            f=fu(700,118);g=fu(600,70);s=' veces ';w=[f.getlength(n),g.getlength(s),g.getlength(q)]
            z=min(1.,800*ESC/sum(w));g=fu(600,70*z);w=[f.getlength(n),g.getlength(s),g.getlength(q)];x=502*ESC-sum(w)/2;y=1312*ESC
            for r,o,c,l in((n,f,BL,w[0]),(s,g,BL,w[1]),(q,g,CE,w[2])): d.text((x,y),r,font=o,fill=tuple(int(v*255) for v in c)+(int(255*a),),anchor='ls');x+=l
        else:
            linea(d,1158,[('Tamaño real, en km²',GR)],46,a);linea(d,1226,[(p[0]+'  ',CE),(p[1],BL)],72,a);linea(d,1302,[(q[0]+'  ',AM),(q[1],BL)],72,a)
        cap=Image.alpha_composite(cap,k)
    return cap
def cuadro(M,t):
    e=E.estado(t,M);a=M.pinta(e);cap=capa(M,e,t);al=np.asarray(cap)[...,3].astype(np.float32)/255;so=lambda r,k:np.clip(cv2.GaussianBlur(al,(0,0),r*ESC)*k,0,.78)
    a=a*(1-np.maximum(so(6,1.6),so(26,1.5))[...,None]);q=np.asarray(cap).astype(np.float32)/255;a=a*(1-q[...,3:])+q[...,:3]*q[...,3:]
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
