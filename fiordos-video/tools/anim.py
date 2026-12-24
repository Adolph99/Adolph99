"""foto con agua en movimiento (camara fija): el agua cae siguiendo la direccion de sus propias vetas; la niebla deriva y el lago ondula"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"pylib"))
import numpy as np,cv2
from PIL import Image
# poligonos normalizados (x,y): cascada, niebla; orilla = altura del lago
R={1760598:dict(cas=[(.36,.03),(.66,.02),(.72,.38),(.62,.68),(.40,.845),(.02,.80),(.12,.45),(.32,.35)],nie=[(0,0),(.36,0),(.33,.35),(.10,.45),(0,.55)],lago=.835,base=16),
   2721378:dict(cas=[(.63,.10),(.69,.10),(.75,.42),(.775,.855),(.55,.855),(.64,.48)],lago=.86,base=26),
   3700371:dict(cas=[(.325,.445),(.375,.445),(.44,.60),(.60,.858),(.31,.86),(.38,.62)],lago=.862,base=26)}
_=lambda L,w,h:[(x/w,y/h) for x,y in L]
R[4933256]=dict(cielo=_([(-20,-20),(-20,50),(75,80),(180,140),(210,128),(290,164),(380,188),(450,158),(540,118),(670,118),(752,172),(825,96),(864,42),(884,-20)],1000,666),agua=_([(357,346),(425,338),(407,302),(470,309),(560,326),(598,346),(588,392),(520,406),(372,410),(330,395),(362,378)],1000,666),lago=9,base=26,
   fijo=[[(964,452),(1004,452),(1006,504),(964,504)],[(974,526),(1032,526),(1034,612),(974,612)],[(1026,588),(1140,578),(1140,612),(1026,612)]])   # barcos y muelle no ondulan (px de 1920x1080)
R[3691645]=dict(cielo=_([(-20,-20),(-20,120),(60,115),(150,101),(240,120),(270,105),(365,78),(470,73),(530,88),(600,68),(690,70),(690,-20)],666,1000),agua=_([(20,268),(110,281),(153,301),(148,322),(80,308),(20,284)],666,1000),lago=9,base=26,sombra=.26,cresta=[(0,98),(70,92),(130,72),(235,62),(300,92),(385,84),(450,74),(525,80),(560,48),(640,34),(700,42),(765,58),(830,30),(960,26)])
def recorte(im,x,y,z,W,H):
    w,h=im.size;cw=min(w,h*W/H)/z;ch=cw*H/W;X=min(max(x*w-cw/2,0),w-cw);Y=min(max(y*h-ch/2,0),h-ch);return X,Y,cw,ch
def anima(d,a,W,H,n,FPS=24):
    im=Image.open(f"px/o2x/f{d}.png" if W>960 and os.path.exists(f"px/o2x/f{d}.png") else f"px/o/f{d}.jpg").convert("RGB");w,h=im.size;X,Y,cw,ch=recorte(im,*a,W,H);r=R[d];e=W/960
    I=np.asarray(im.transform((W,H),Image.Transform.EXTENT,(X,Y,X+cw,Y+ch),Image.Resampling.BICUBIC)).astype(np.float32)
    P=lambda q:np.array([[(x*w-X)/cw*W,(y*h-Y)/ch*H] for x,y in q],np.int32)
    G=lambda x,s:cv2.GaussianBlur(x,(0,0),s*e)
    pol=np.zeros((H,W),np.float32);("cas" in r) and cv2.fillPoly(pol,[P(r["cas"])],1.);pol=G(pol,5)
    L=I.mean(2);sat=(I.max(2)-I.min(2))/(I.max(2)+1);loc=G(L,30)
    m=np.clip((L-loc-r["base"]*.4)/r["base"],0,1)*np.clip((.42-sat)/.14,0,1)*pol;m=np.clip(G(m,1.6)*1.9,0,1)
    # direccion de las vetas
    gx,gy=cv2.Sobel(L,5,1,0,ksize=5),cv2.Sobel(L,5,0,1,ksize=5);q=m+1e-4;Jx,Jy,Jz=[G(k*q,11) for k in (gx*gx,gy*gy,gx*gy)]
    th=.5*np.arctan2(2*Jz,Jx-Jy)+np.pi/2;vx,vy=np.cos(th),np.sin(th);s=np.where(vy<0,-1,1);vx,vy=vx*s,np.maximum(vy*s,.55);vx=G(vx*q,14)/G(q,14);vy=G(vy*q,14)/G(q,14)
    N=np.hypot(vx,vy);vx/=N;vy/=N
    # la forma y la luz de la cascada las pone la foto, quieta; encima solo bajan vetas suaves tomadas del centro del agua (sin borde de roca)
    mm=m[...,None];nu=cv2.erode(m,np.ones((int(3*e)*2+1,)*2,np.uint8));w3=G(nu**2,1.5)*m;wl=(m**2)*(L/255)**4+1e-9
    Lp=np.clip(G(I*wl[...,None],6)/G(wl,6)[...,None],0,255);A=np.clip(I-Lp,-34,34)*w3[...,None]
    ci=ag=None
    if "cielo" in r:
        ci=np.zeros((H,W),np.float32);cv2.fillPoly(ci,[P(r["cielo"])],1.);C=I*ci[...,None];p=ci.copy()
        for sg in (3,9,30): k=G(ci,sg);B=G(I*ci[...,None],sg)/(k[...,None]+1e-3);q=(1-p)*np.clip(k*6,0,1);C=C+B*q[...,None];p=p+q   # el cielo se prolonga detras del monte
        C=C+I*(1-p)[...,None];ci=G(ci,2.2)
    if "agua" in r: ag=np.zeros((H,W),np.float32);cv2.fillPoly(ag,[P(r["agua"])],1.);ag=G(ag,2);fj=np.zeros((H,W),np.float32);[cv2.fillPoly(fj,[np.array([[x*W/1920,y*H/1080] for x,y in q],np.int32)],1.) for q in r.get("fijo",())];ag=ag*(1-np.clip(G(fj,1.5)*1.3,0,1))
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);vel=62*e;T=.9
    ruido=G(np.random.default_rng(3).normal(0,1,(H,W)).astype(np.float32),1.1)
    ruido=sum(cv2.remap(ruido,(xx+vx*q*e).astype(np.float32),(yy+vy*q*e).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT) for q in np.arange(-12,13,1.5));ruido/=ruido.std()   # vetas alargadas en la direccion de caida
    amp=(20+18*np.clip((L-190)/50,0,1))*G(m,1)
    nie=None
    if "nie" in r: nie=np.zeros((H,W),np.float32);cv2.fillPoly(nie,[P(r["nie"])],1.);nie=G(nie,26)*np.clip((loc-120)/60,0,1)
    yl=(r["lago"]*h-Y)/ch*H;la=np.clip((yy-yl)/(6*e),0,1)
    def dos(Q,fx,fy,t,T):   # flujo continuo en dos fases
        o=0
        for k in (0,.5): f=(t/T+k)%1;b=1-abs(2*f-1);D=(f-.5)*T;o=o+b*cv2.remap(Q,(xx-fx*D).astype(np.float32),(yy-fy*D).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        return o
    so=None
    if "sombra" in r:   # sombras de nubes que cruzan el valle
        q=W//8;zz=np.random.default_rng(5).normal(0,1,(H//8,q*3)).astype(np.float32);zz=cv2.GaussianBlur(zz,(0,0),q*.075)+.35*cv2.GaussianBlur(zz,(0,0),q*.03)*.4;zz=(zz-zz.mean())/zz.std();zz=np.clip(zz*.9+.45,0,1);zz=zz*zz*(3-2*zz);so=cv2.resize(zz,(W*3,H),interpolation=cv2.INTER_CUBIC)
        yc=np.interp(np.arange(W)/W*960,*zip(*r["cresta"]))*e;tie=np.clip((yy-yc[None]+4*e)/(34*e),0,1)   # nada en el cielo
    for j in range(n):
        t=j/FPS;O=I
        if so is not None:
            s=cv2.warpAffine(so,np.float32([[1,0,-(W*1.6-52*e*t)],[0,1,0]]),(W,H),flags=cv2.INTER_LINEAR);s=(s*r["sombra"]*tie)[...,None];O=O*(1-s*np.float32([1,.93,.82]))
        if nie is not None: O=O*(1-nie[...,None])+dos(I,np.full_like(xx,7*e),np.full_like(xx,-1.5*e),t,7.)*nie[...,None]
        if ci is not None: O=O*(1-ci[...,None])+dos(C,np.full_like(xx,6*e),np.full_like(xx,-.4*e),t,8.)*ci[...,None]
        if ag is not None:
            dx=(np.sin(yy/(2.2*e)+t*2.1)+np.sin(yy/(1.3*e)-t*2.7+xx/(30*e)))*.8*e;O=O*(1-ag[...,None])+cv2.remap(I,(xx+dx).astype(np.float32),(yy+dx*.3).astype(np.float32),cv2.INTER_LINEAR)*ag[...,None]
        if yl<H:
            dx=(np.sin(yy/(5*e)+t*2.3)+np.sin(yy/(2.7*e)-t*3.1+xx/(60*e)))*1.1*e;dy=np.sin(xx/(23*e)+yy/(4*e)+t*2.6)*.7*e
            O=np.where(la[...,None]>0,cv2.remap(I,(xx+dx*la).astype(np.float32),(yy+dy*la).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),O)
        c=I*.6+Lp*.4+dos(A,vx*vel,vy*vel,t,T)*1.3+((dos(ruido,vx*vel,vy*vel,t,T)-.35)*amp)[...,None]*np.float32([1.1,1,.9])
        yield np.clip(O*(1-mm)+c*mm,0,255).astype(np.uint8)
if __name__=="__main__":
    import subprocess
    d=int(sys.argv[1]);a=tuple(map(float,sys.argv[2:5]));p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","960x540","-r","24","-i","-","-crf","16","-pix_fmt","yuv420p",f"an_{d}.mp4"],stdin=subprocess.PIPE)
    for k,f in enumerate(anima(d,a,960,540,72)):
        p.stdin.write(f.tobytes())
        if k in (0,10,20,30,71): Image.fromarray(f).save(f"an_{d}_{k}.png")
    p.stdin.close();p.wait()
