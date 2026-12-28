"""Escenas del vídeo «El universo borra sus pruebas». Cada una: monta() -> pinta(t) -> imagen lista (0..1)."""
from motor import *
AZ=np.array([.30,.48,.95],np.float32);CA=np.array([1.,.72,.42],np.float32)
def e_apaga():
    """miles de galaxias que se apagan de fuera hacia dentro"""
    z=recursos();G=z['gal'];g=np.random.default_rng(4);n=1150;p=g.normal(size=(n,3));p=p/np.linalg.norm(p,axis=1)[:,None]*(g.random(n)**.42)[:,None]*np.array([30,46,30]);r=np.linalg.norm(p/np.array([.72,1.,.72]),axis=1);o=np.argsort(np.argsort(-r))/n;ix=(np.abs(g.normal(0,.35,n))*len(G)).astype(int)%len(G);gi=g.uniform(0,6.28,n);tm=g.lognormal(-.05,.55,n)*(1.35-.6*ix/len(G))
    te=o*1.;a,b=-1.2,T('para siempre',True)+.1;te=a+(b-a)*(te/.95)**.80;q=g.normal(size=(2600,3));q=q/np.linalg.norm(q,axis=1)[:,None]*g.uniform(40,120,2600)[:,None];cq=paleta(2600,g)*g.lognormal(-2.6,.8,(2600,1))
    def pinta(t):
        C=fondo(lienzo(),500,800,760,(.004,.006,.026));an=.20+t*.045;c,s=math.cos(an),math.sin(an);cz=-62+t*2.1;f=1250
        X=p[:,0]*c+p[:,2]*s;Z=-p[:,0]*s+p[:,2]*c-cz;X2=q[:,0]*c+q[:,2]*s;Z2=-q[:,0]*s+q[:,2]*c-cz;k=Z2>5;estrellas(C,np.c_[500+f*X2[k]/Z2[k],800+f*q[k,1]/Z2[k]],cq[k],1.8)
        for i in np.argsort(-Z):
            if Z[i]<8: continue
            u=t-te[i];x,y=500+f*X[i]/Z[i],800+f*p[i,1]/Z[i];w=f*1.9*tm[i]/Z[i];pf=cl(1.5-Z[i]/90,.35,1.2)
            if u<0: pon(C,G[ix[i]],x,y,w,gi[i],1.15*pf)
            else:
                e=math.exp(-u*7);v=.055*pf+.75*math.exp(-u*3.2);pon(C,G[ix[i]],x,y,w,gi[i],v,color=mix(AZ,np.ones(3),e))
                if u<.35: halo(C,x,y,min(w,70)*(.55+1.1*u),(1,.90,.72),(.8 if w<70 else .45)*(1-u/.35)**2,3.)
        return C
    return pinta
def e_luz():
    """no explotaron: siguen ahí, y su luz viene de camino"""
    z=recursos();g=np.random.default_rng(6);n=900;d=g.normal(size=(n,2));d/=np.linalg.norm(d,axis=1)[:,None];ro=g.uniform(.4,5,n)[:,None];ph=g.random(n);v=g.uniform(.16,.34,n);co=mix(paleta(n,g),np.array([1,.8,.62]),.4);bx=np.c_[g.uniform(0,1080,700),g.uniform(0,1920,700)];cb=paleta(700,g)*g.lognormal(-2.6,.9,(700,1));a=T('No explotaron');s1=T('Siguen ahí');s2=T('Su luz todavía');fin=T('Pero aunque')
    def pinta(t):
        C=fondo(lienzo(.0008),500,760,620,(.012,.007,.034));k=(t-a)/(fin-a);estrellas(C,(bx-[500,760])*(1+.05*k)+[500,760],cb,2.);v0=.07+.93*ss(t,s1-.1,s1+.9);w=1000*(1+.10*k);pon(C,z['m83'],500,760,w,.3+.02*k,1.25*v0,color=mix(AZ*1.3,np.ones(3),ss(t,s1,s1+.9)));l=ss(t,s2-.1,s2+.5)
        if l>0:
            u=((t-s2)*v+ph)%1.;zz=(1-u)*9+.35;zp=zz+.55*v*2.2;A=np.array([500,760])+d*ro*300/zz[:,None];B=np.array([500,760])+d*ro*300/zp[:,None];w_=np.clip(u*3,0,1)*np.clip((1-u)*8,0,1)*l
            rayas(C,A+(B-A)*1.5,A,co*(w_*.13)[:,None],1.6);rayas(C,A+(B-A)*.6,A,co*(w_*.30)[:,None],2.2)
        return C
    return pinta
def e_camino():
    """un rayo de luz persigue a una galaxia y el camino crece"""
    z=recursos();g=np.random.default_rng(9);sx=np.c_[g.uniform(0,1080,900),g.uniform(0,1100,900)];cs=paleta(900,g)*g.lognormal(-2.5,.9,(900,1));a=T('Pero aunque');s1=T('a la velocidad de la luz');nu=T('no llegarías');fin=T('Porque el espacio');HZ=640;F=1150;h=1.45
    def pinta(t):
        C=lienzo(.001);k=(t-a)/(fin-a);estrellas(C,sx,cs*np.clip((1000-sx[:,1:])/300,0,1),2.);fondo(C,500,HZ,560,(.010,.012,.050));fondo(C,500,HZ+420,420,(.010,.004,.020))
        e=math.exp(1.55*max(0,(t-a-.4))/(fin-a));N=44;zg=7.2*e;P_=lambda x,zz:(500+F*x/zz,HZ+F*h/zz)
        for sg in(-1,1): trazo(C,[P_(sg*.8,q) for q in np.geomspace(1.15,min(zg,60),40)],1.6,(.40,.50,.72),.16)
        for i in range(1,N+1):
            q=i*.36*e*.62+.7
            if q<1.0 or q>zg: continue
            w=cl(1.6/q**.55,0,1)*.30*cl((q-.9)/1.2);trazo(C,[P_(-.8,q),P_(.8,q)],max(1.4,3./q),(.52,.62,.88),w)
        pon(C,z['m83'],500,HZ+F*(h-1.0)/zg-40/e,F*5.2/zg,.4,1.35)
        u=sal(t,s1-.35,fin+.6)*.60;zp=1.25+(zg-1.25)*u*.9;zp=max(zp,1.25)
        ap=ss(t,s1-.38,s1+.12)
        if ap>0:
            for j in range(26): zj=max(zp-j*.05*(1+zp*.12),1.05);x,y=P_(0,zj);halo(C,x,y-F*.10/zj,F*.22/zj+7,(1,.78,.45),.34*ap*(1-j/26)**2)
            x,y=P_(0,zp);halo(C,x,y-F*.10/zp,F*.42/zp+18,(1,.86,.62),2.6*ap,5.);halo(C,x,y,F*1.2/zp+20,(1,.6,.3),.16*ap)
        return C
    return pinta
def e_malla():
    """el espacio se estira: la malla crece, las galaxias no"""
    z=recursos();G=z['gal'];g=np.random.default_rng(3);I=[(i+g.uniform(-.28,.28),j+g.uniform(-.28,.28)) for i in range(-7,8) for j in range(-10,11) if (i or j)];I=np.array(I);n=len(I);ix=g.integers(0,70,n);gi=g.uniform(0,6.28,n);tm=g.uniform(46,92,n);a=T('Porque el espacio');s1=T('A partir de cierta');s2=T('el camino crece más');fin=T('De cada cien');RH=395;ry=g.uniform(0,6.28,16)
    def pinta(t):
        C=fondo(lienzo(.0003),500,770,640,(.003,.008,.034));e=mix(118,300,((t-a+.4)/(fin-a+.4))**1.25);cx,cy=500,770;m=int(1000/e)+2;B=lienzo()
        for i in range(-m,m+1):
            trazo(B,[(cx+i*e,0),(cx+i*e,1920)],2,(.16,.27,.62),.7)
        for j in range(-int(1200/e)-2,int(1200/e)+3): trazo(B,[(0,cy+j*e),(1080,cy+j*e)],2,(.16,.27,.62),.7)
        C+=B*.60;h=ss(t,s1,s1+.9);d=np.hypot(I[:,0],I[:,1])*e
        for i in range(n):
            x,y=cx+I[i,0]*e,cy+I[i,1]*e;v=1.05*(1-h*.90*ss(d[i],RH-25,RH+35));pon(C,G[ix[i]],x,y,tm[i],gi[i],v,color=mix(np.ones(3),AZ,h*ss(d[i],RH-20,RH+40)))
        halo(C,cx,cy,120,CA,.10);pon(C,z['m83'],cx,cy,150,t*.05,1.5)
        if h>0:
            aro(C,cx,cy,RH*(.90+.10*h),3.,CA,.95*h);aro(C,cx,cy,RH*(.90+.10*h),30,CA,.07*h)
            u=max(t-s2+.2,0)                                   # rayos que salen y se quedan clavados al borde
            for k_,q in enumerate(ry):
                r=RH*(1-math.exp(-u*(.95+.25*math.sin(k_*3)))) if u>0 else 0
                rr=max(r-(26+150*math.exp(-u*1.2)),0);c_,s_=math.cos(q),math.sin(q);u>0 and [halo(C,cx+(r+(rr-r)*j/12)*c_,cy+(r+(rr-r)*j/12)*s_,17-j,(1,.86,.6),1.0*(1-j/13)**2,3.) for j in range(12)]
        return C
    return pinta
def e_cien():
    """cien galaxias reales: noventa y cinco se apagan"""
    z=recursos();G=z['gal'];g=np.random.default_rng(21);q=[17,43,58,64,82];cel=74.;or_=g.permutation([i for i in range(100) if i not in q]);a=T('De cada cien');s1=T('noventa y cinco');s2=T('ya son imposibles');fin=T('Esas fotos');te=np.full(100,1e9)
    for k,i in enumerate(or_): te[i]=s1-.05+1.75*(k/95)**.85
    ne=np.argsort(np.argsort(g.random(100)))
    def pinta(t):
        C=fondo(lienzo(.0003),500,745,560,(.007,.006,.032));k=(t-a)/(fin-a);es=1+.045*k
        for i in range(100):
            x=500+((i%10)-4.5)*cel*es;y=745+((i//10)-4.5)*cel*es;ap=sal(t,a-.15+.012*(i%10+i//10),a+.35+.012*(i%10+i//10));im=G[i];w=96*es*(im.w/max(im.w,im.h));u=t-te[i]
            if u<0:
                pon(C,im,x,y,w*mix(.6,1,ap),0,1.25*ap*(1+.35*ss(t,s2,s2+.5)*(i in q)))
                if i in q: v=ss(t,s2-.1,s2+.5);aro(C,x,y,40*es,2.,CA,.85*v);halo(C,x,y,80,CA,.12*v)
            else:
                pon(C,im,x,y,w,0,.045+1.1*math.exp(-u*6),color=mix(AZ,np.ones(3),math.exp(-u*5)))
                if u<.3: halo(C,x,y,40+40*u,(1,.90,.72),.9*(1-u/.3)**2,3.)
        return C
    return pinta
_XF=None
def foto(t,cx,cy,ancho,vis=None,resto=1.):
    """la foto del Hubble (XDF); vis: brillo de cada galaxia"""
    z=recursos();global _XF
    if _XF is None: _XF=Img(z['resto'])
    C=lienzo();e=ancho/2382;pon(C,_XF,cx,cy,ancho,0,resto)
    x0,y0=cx-ancho/2,cy-2078*e/2
    for i,(a,b) in enumerate(z['pos']):
        v=1. if vis is None else vis[i]
        if v<=.004: continue
        s=z['S'][i];h,w=s.shape[:2];x,y=x0+(a+w/2)*e,y0+(b+h/2)*e
        if -80<x<1160 and -80<y<2000:
            if i not in _F: _F[i]=Img(s)
            pon(C,_F[i],x,y,w*e,0,v)
    return C
_F={}
def e_foto():
    """la foto real, que se va quedando vacía"""
    z=recursos();n=len(z['S']);g=np.random.default_rng(2);a=T('Esas fotos');s1=T('son una despedida');fin=T('Y ahora viene');te=s1-.45+(fin-.35-s1)*g.random(n)**.9
    def pinta(t):
        k=(t-a)/(fin-a);v=np.where(t<te,1.,np.exp(-np.clip(t-te,0,9)*4.));return foto(t,540+70-50*k,960+40,2360+130*k,v*1.5,1.5*(1-.93*ss(t,s1-.1,fin-.25)))
    return pinta
def e_sol():
    a=T('Y ahora viene');s0=T('Mucho después');s1=T('muera el Sol');fin=T('las galaxias lejanas');N1=ruido(1000,1000,(26,60,120,240,480),5);N2=ruido(1000,1000,(34,80,170,340),8);N1/=N1.std();N2/=N2.std();g=np.random.default_rng(1);sx=np.c_[g.uniform(0,1080,900),g.uniform(0,1920,900)];cs=paleta(900,g)*g.lognormal(-2.5,.9,(900,1));cap=ruido(L.H,L.W,(5,11,24,50),4);cap/=cap.std()
    def pinta(t):
        C=fondo(lienzo(.0005),500,760,700,(.010,.003,.012));gi=ss(t,s0-.55,fin-.75);co=ss(t,fin-.80,fin-.32);r=mix(mix(215,900,gi**1.7),13,co)*1.;cx,cy=500,mix(740,900,gi*(1-co))-0*co;estrellas(C,sx,cs*(1-.75*gi*(1-co)),2.)
        T_=gi*(1-co);c1=mix(np.array([1.,.80,.42]),np.array([1.,.23,.06]),T_);c2=mix(np.array([1.,.42,.10]),np.array([.42,.035,.01]),T_)
        if co<1:
            Y,X=np.mgrid[:L.H,:L.W].astype(np.float32);u=(X/L.K-cx)/r;v=(Y/L.K-cy)/r;d2=u*u+v*v;m=np.clip((1-np.sqrt(d2))*r*L.K+.5,0,1);w=np.sqrt(np.clip(1-d2,0,1));ra=np.sqrt(np.clip(d2,1e-9,1));bu=np.arcsin(ra)/ra/np.pi;lo=u*bu;la=v*bu
            h_=t-a;bz=.008*np.sin(la*22+h_*.9);q=cv2.remap(N1,((lo*.72+.5+h_*.010+bz)*999).astype(np.float32),((la*.72+.5)*999).astype(np.float32),cv2.INTER_LINEAR)*.5+cv2.remap(N2,((lo*.72+.52-h_*.012)*999).astype(np.float32),((la*.72+.5+bz)*999).astype(np.float32),cv2.INTER_LINEAR)*.5;q=q+.16*np.exp(-(q/.30)**2)
            q=np.clip(.55+.24*q,0,1.35);im=(c2+(c1-c2)*q[...,None]**1.4)*(q[...,None]*1.7+.25)*(.30+.70*w[...,None]**.75);C=C*(1-m[...,None])+im.astype(np.float32)*m[...,None]*(1-co)**1.5
            d=np.sqrt(d2);C+=(np.exp(-np.clip(d-1,0,9)*mix(5.5,9,T_))*(1-m)*(1-co)**2)[...,None].astype(np.float32)*c1.astype(np.float32)*.55
        if t>fin-.78:                                             # capas que se van y la enana blanca
            u=(t-fin+.74)*1.5;Y,X=np.mgrid[:L.H,:L.W];d=np.hypot(X/L.K-cx,Y/L.K-cy);R_=150+1300*(1-math.exp(-max(u,0)*1.1));b=np.exp(-((d*(1+.05*cap)-R_)/(70+.16*R_))**2)*np.logaddexp(0,(.5+.32*cap)*5)/5*math.exp(-max(u,0)*1.0);C+=(b[...,None]*np.array([.9,.32,.30])*.75).astype(np.float32);b2=np.exp(-((d*(1+.06*cap)-R_*.62)/(50+.18*R_))**2)*np.logaddexp(0,(.4-.3*cap)*4)/5*math.exp(-max(u,0)*1.0);C+=(b2[...,None]*np.array([.22,.62,.70])*.6).astype(np.float32)
            halo(C,cx,cy,110,(.65,.82,1),1.2*co,3.);halo(C,cx,cy,15,(1,1,1),4*co,1.)
        return C*(.05+.95*ss(t,a-.1,a+.7))
    return pinta
# --- paisajes (capas hechas en Blender) ------------------------------------------------------------------
def capa(n):
    a=cv2.imread(f'{R}/recursos/{n}.png',cv2.IMREAD_UNCHANGED).astype(np.float32);a/=65535. if a.max()>255 else 255.;a=a[...,[2,1,0,3]];a[...,:3]*=a[...,3:];return Img(a)
def encima(o,im,x,y,ancho,luz=1.):
    b=pon(o,im,x,y,ancho,0,1.,modo='capa')
    if b is None: return o
    b,(x0,y0,x1,y1)=b;b=np.clip(b,0,1);o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-b[...,3:])+b[...,:3]*luz;return o
def cielo(sem,n=5200,am=1.): g=np.random.default_rng(sem);return np.c_[g.uniform(-60,1140,n),g.uniform(-60,1500,n)],paleta(n,g)*g.lognormal(-2.25,1.05,(n,1))*am,np.clip(g.lognormal(.62,.33,n),1.5,5.),g.uniform(0,6.28,n)
def e_otro(modo):
    """el observatorio de otra época. modo: 'apaga' (se van las galaxias), 'abre' (abre la cúpula), 'calma'"""
    z=recursos();G=z['gal'];xy,co,tm,ph=cielo(31);g=np.random.default_rng(12);n=150;gp=np.c_[g.uniform(20,1060,n),g.uniform(60,1150,n)];ix=g.integers(0,90,n);gi=g.uniform(0,6.28,n);gt=g.uniform(26,86,n)*g.choice([1,1,1.5],n);la=capa('observatorio');dom=[capa(f'cupula_{i:02d}') for i in range(16)];DX,DY,DW=json.load(open(R+'/recursos/cupula.json'))
    A=T('las galaxias lejanas');s1=T('desaparecerán del');s2=T('Si entonces');s3=T('construye el mejor');s4=T('mirará más allá');c0=T('Porque a esa civilización');c1=T('le falta algo');c2=T('no habrá un hueco');c3=T('Así que esta noche');te=s1-.5+(s2-s1-.05)*g.random(n)
    a,b={'apaga':(A,s2),'abre':(s2,s4),'calma':(c0,c3)}[modo]
    def pinta(t):
        k=(t-a)/(b-a);C=lienzo();Y=np.linspace(0,1,L.H)[:,None,None];C+=(np.array([.0010,.0026,.0125])*(1-Y)+np.array([.008,.016,.052])*Y**2.2).astype(np.float32);es={'apaga':1.+.05*k,'abre':1.14+.14*ss(k,0,1),'calma':1.10-.06*k}[modo];ox,oy=(500,1205)
        # la única galaxia que queda: su propio cielo, visto desde dentro
        halo(C,650,520,1150,(.22,.10,.10),.075,1.6);halo(C,650,520,520,(.50,.26,.11),.10,1.5);q=(xy-[ox,oy])*(1+(es-1)*.35)+[ox,oy];estrellas(C,q,co*(1+.22*np.sin(t*2.2+ph))[:,None],tm)
        if modo=='apaga':
            for i in range(n):
                u=t-te[i];v=.95 if u<0 else .95*math.exp(-u*3.6);x,y=(gp[i]-[ox,oy])*(1+(es-1)*.35)+[ox,oy];pon(C,G[ix[i]],x,y,gt[i],gi[i],v)
                if 0<u<.3: halo(C,x,y,gt[i]*.9,(1,.93,.8),.28*(1-u/.3)**2)
        if modo=='calma':                                       # lo que falta: solo lo ve quien mira el vídeo
            v=ss(t,c1-.3,c1+.5)*(1-ss(t,c2-.1,c2+1.))
            if v>0:
                for i in range(n): x,y=(gp[i]-[ox,oy])*(1+(es-1)*.35)+[ox,oy];pon(C,G[ix[i]],x,y,gt[i],gi[i],.20*v,color=AZ*1.2)
        o=acaba(C,int(t*1000),.45);j=0. if modo=='apaga' else 15. if modo=='calma' else 15*ss(t,s3-.3,s3+1.6);X0,Y0,W_=(540-ox)*es+ox,(960-oy)*es+oy,1080*es;encima(o,la,X0,Y0,W_)
        dx,dy=(DX-ox)*es+ox,(DY-oy)*es+oy;j0=min(int(j),14);f=j-j0;c_=dom[j0] if f<1e-3 else dom[j0+1] if f>1-1e-3 else Img(dom[j0].n[0]*(1-f)+dom[j0+1].n[0]*f);encima(o,c_,dx,dy,DW*es);return o
    pinta.listo=True;return pinta
def e_ocular():
    """por el ocular: pasan las estrellas propias y después no hay nada"""
    g=np.random.default_rng(14);n=2600;d=g.normal(0,5.2,(n,2));z0=g.uniform(.3,30,n);co=paleta(n,g)*g.lognormal(-.6,.8,(n,1));a=T('mirará más allá');s1=T('y no verá nada');s2=T('Ni rastro del');fin=T('Hará bien todas');nb=ruido(L.H,L.W,(26,54,110,200),3);nb/=nb.std();nb=cv2.GaussianBlur(nb,(0,0),4*L.K);CX,CY,RR=500,730,372
    def pinta(t):
        C=lienzo();u=max(t-a+.1,0)*3.4/(s1+.45-a);v=9*u+5.5*u*u;zz=z0*3.0-v*.95;k=(zz>.25);w=1/zz[k];X=np.c_[CX+d[k,0]*430*w,CY+d[k,1]*430*w];zt=zz[k]+.10+.02*u;Xt=np.c_[CX+d[k,0]*430/zt,CY+d[k,1]*430/zt];b=np.clip(w*2.2,.02,1.3)*np.clip((zz[k]-.25)*2,0,1)*np.clip((95-zz[k])/30,0,1)
        for j in range(4): estrellas(C,X+(Xt-X)*j/4,co[k]*(b*.7*(1-j/4.5))[:,None],np.clip(w*7,1.5,6))
        m=ss(t,s2-.6,s2+.1)*(1-ss(t,s2+.55,s2+1.5))
        if m>0: C+=((.05+.016*nb).clip(0)[...,None]*np.array([1.,.42,.16])*m*.55).astype(np.float32)
        Y,Xx=np.mgrid[:L.H,:L.W];r=np.hypot(Xx/L.K-CX,Y/L.K-CY);C*=np.clip((RR-r)/14,0,1)[...,None]*(1-.45*np.clip(r/RR,0,1)[...,None]**4);an=np.arctan2(Y/L.K-CY,Xx/L.K-CX)
        br=np.exp(-((r-RR-15)/9)**2)*(.10+.5*np.clip(np.cos(an+2.2),0,1)**5+.22*np.clip(np.cos(an-.8),0,1)**8);C+=(br[...,None]*np.array([.95,.62,.28])*.75).astype(np.float32);C+=(np.exp(-((r-RR-46)/16)**2)*(.02+.07*np.clip(np.cos(an+2.0),0,1)**3))[...,None].astype(np.float32)*np.array([.9,.6,.3],np.float32);C+=(np.exp(-(((r-RR-60)/330).clip(0))**2)*(r>RR+6))[...,None].astype(np.float32)*np.array([.0025,.003,.011],np.float32);return C*ss(t,a-.12,a+.15)
    return pinta
def tiza(g,pts,am=1.6):
    pts=np.asarray(pts,float);return pts+g.normal(0,am,pts.shape)*.5
def e_pizarra():
    """las cuentas perfectas de una conclusión falsa"""
    g=np.random.default_rng(5);a=T('Hará bien');s1=T('No cometerá');s2=T('Y su conclusión');s3=T('todo lo que existe');fin=T('Te parece absurdo');gr=ruido(L.H,L.W,(6,14,40,200,420),6);gr/=gr.std();gf=np.random.default_rng(3).random((L.H,L.W)).astype(np.float32);gf=cv2.GaussianBlur(gf,(0,0),.6+.4*L.K);gf=np.clip((gf-gf.mean())/gf.std()*.35+.85,0,1.2)
    q=np.linspace(0,1,260);esp=[]
    for f in(0,math.pi): r=22+175*q;an=f+q*7.2;esp.append(np.c_[500+r*np.cos(an),690+r*np.sin(an)*.52])
    pt=[(500+rr*math.cos(aa),690+rr*math.sin(aa)*.52) for rr,aa in zip(np.abs(g.normal(0,95,240)),g.uniform(0,6.28,240))];cir=[(500+(300+7*math.sin(5*x))*math.cos(x-1.7),690+(222+6*math.cos(4*x))*math.sin(x-1.7)) for x in np.linspace(0,6.55,180)]
    F=[(tex('edad de las estrellas','60','caveat600') if 0 else tex('galaxias observadas:  1',72,'caveat600'),390,a+.1),(tex('expansión:  ninguna',72,'caveat600'),390+0,a+.75),(tex('error:  0',72,'caveat600'),0,s1+.35)];Y0=[408,496,584];TT=tex('TODO LO QUE EXISTE',80,'caveat600')
    def rev(im,t,t0,d,x0,y,al):                                 # texto que se escribe de izquierda a derecha
        B=lienzo();an=al*im.w/im.h;pon(B,im,x0+an/2,y,an);X=np.arange(L.W)/L.K;return B*np.clip((x0+an*1.03*cl((t-t0)/d)-X)/12,0,1)[None,:,None]
    def pinta(t):
        k=(t-a)/(fin-a);B=lienzo();sub=ss(t,s2-.35,s2+.45)
        for (im,_,t0),y in zip(F,Y0): B+=rev(im,t,t0,.75,150,y,im.h/2)*(1-sub)
        for i,y in enumerate(Y0):                               # vistos buenos
            u=cl((t-s1-.15-i*.28)/.25)
            if u>0: p=np.array([(812,y),(832,y+24),(878,y-34)],float);n=max(2,int(2+u*30));L_=np.interp(np.linspace(0,u,n),[0,.35,1],[0,1,2]);trazo(B,np.c_[np.interp(L_,[0,1,2],p[:,0]),np.interp(L_,[0,1,2],p[:,1])],6,(1.,.80,.45),1-sub)
        D=lienzo();v=cl((t-a-.2)/2.6);v2=cl((t-s1)/1.4)
        for e in esp: trazo(D,tiza(np.random.default_rng(1),e[:max(2,int(260*v))]),6,(1,1,1),.95)
        for i,(x,y) in enumerate(pt[:int(240*v2)]): halo(D,x,y,5.5,(1,1,1),.8,.8)
        u=cl((t-s2-.3)/1.5);u>0 and trazo(D,cir[:max(2,int(180*u))],7,(1.,.80,.45),1.);dy=mix(880,700,sub)-690;M=np.float32([[1,0,0],[0,1,dy*L.K]]);D=cv2.warpAffine(D,M,(L.W,L.H));B+=D;aw=TT.h/2*TT.w/TT.h;B+=rev(TT,t,T('su galaxia es'),1.35,500-aw/2,1010,TT.h/2)*np.array([1.,.86,.6],np.float32)
        o=lienzo();o+=np.array([.050,.125,.130],np.float32);o*=(1+.10*gr[...,None]);es=1+.03*k;B=cv2.warpAffine(B,np.float32([[es,0,(1-es)*250],[0,es,(1-es)*375]]) if L.W==540 else np.float32([[es,0,(1-es)*500*L.K],[0,es,(1-es)*750*L.K]]),(L.W,L.H));B=np.clip(B,0,1)*gf[...,None];Y,X=np.mgrid[:L.H,:L.W];o*=(.35+1.1*np.exp(-((X/L.K-330)**2+(Y/L.K-520)**2)/820**2))[...,None];o=o+B*np.array([.80,.82,.78],np.float32);return np.clip(o+np.random.default_rng(int(t*1000)).normal(0,.012,(L.H,L.W,1)),0,1).astype(np.float32)
    pinta.listo=True;return pinta
def e_placa():
    """hace cien años: una galaxia, M83, tomada por una nube cercana"""
    z=recursos();a=T('Te parece absurdo');s0=T('Hace apenas');s1=T('muchos de nuestros');s2=T('creían exactamente');fin=T('Nosotros tuvimos');gr=ruido(L.H,L.W,(5,12,40,160,420),16);gr/=gr.std();g=np.random.default_rng(7);T1=tex('Nebulosa espiral M 83',58,'caveat600');T2=tex('¿una nube de la Vía Láctea?',58,'caveat600');n=700;sx=np.c_[g.uniform(150,850,n),g.uniform(400,1080,n)];cs=g.lognormal(-1.9,.9,(n,1)).repeat(3,1).astype(np.float32);x0,x1,y0,y1=140,860,372,1104
    def rev(B,im,t,t0,d,x,y,al): an=al*im.w/im.h;D=lienzo();pon(D,im,x+an/2,y,an);X=np.arange(L.W)/L.K;B+=D*np.clip((x+an*1.03*cl((t-t0)/d)-X)/12,0,1)[None,:,None]
    def pinta(t):
        k=(t-a)/(fin-a);es=1+.05*k;c=ss(t,s2+.35,s2+1.25);Y,X=np.mgrid[:L.H,:L.W].astype(np.float32);X=(X/L.K-500)/es+500;Y=(Y/L.K-738)/es+738;mad=lienzo();mad+=np.array([.165,.072,.034],np.float32);mad*=(1+.16*np.sin(X*.011+gr*.9)[...,None]+.10*gr[...,None]);lz=np.exp(-((X-420)**2+(Y-620)**2)/760**2)[...,None];o=np.clip(mad,0,1)*(.20+1.15*lz)
        def dent(m,s=3): return np.clip(np.minimum(np.minimum(X-x0-m,x1-m-X),np.minimum(Y-y0-m,y1-m-Y))/s+.5,0,1)[...,None]
        so=cv2.GaussianBlur(dent(-6,20),(0,0),16*L.K);so=so[...,None] if so.ndim==2 else so;o=o*(1-.72*so);C=lienzo(.018);q=(sx-[500,738])*es+[500,738];estrellas(C,q,cs,2.2);C2=C-.018;pon(C,z['m83'],500,745,930*es,.4,1.5);pon(C2,z['m83'],500,745,930*es,.4,1.3);gris=C.mean(-1,keepdims=True)
        pl=1-np.exp(-gris*2.3);pl=np.clip(pl,0,1)**.5*(1+.05*gr[...,None])*.92+.05*np.random.default_rng(int(t*1000)).normal(size=(L.H,L.W,1));pl=np.clip(pl,0,1)*np.array([.90,.80,.63],np.float32)+np.array([.045,.036,.024],np.float32);cc=np.clip(1-np.exp(-C2*1.7),0,1)**(1/2.2)
        d=np.hypot(X-500,Y-738);w=np.clip((c*640-d)/70,0,1)[...,None];im=pl*(1-w)+cc*w+np.exp(-((c*640-d-20)/26)**2)[...,None]*(0<c<1)*np.array([1,.8,.5],np.float32)*.55;m=dent(0);o=o*(1-m)+im*m;bo=dent(-3)-dent(3);o=o+np.clip(bo,0,1)*np.array([.55,.60,.55],np.float32)*(.35+.6*lz)
        B=lienzo();rev(B,T1,t,s0-.1,1.0,185,1054,T1.h/2*.86);rev(B,T2,t,s1,1.5,185,430,T2.h/2*.86);o=o*(1-B*(1-c)*.95)+B*(1-c)*.95*np.array([.98,.95,.86],np.float32);return np.clip(o,0,1).astype(np.float32)
    pinta.listo=True;return pinta
def e_pruebas():
    """las pruebas: la foto entera. ¿O no? un hueco oscuro entre galaxias"""
    a=T('Nosotros tuvimos');s1=T('O no');fin=T('Porque a esa civilización');z=recursos();o=np.ones((2078,2382),np.uint8)
    for (x,y),(h,w),ar in zip(z['pos'],[s.shape[:2] for s in z['S']],z['area']):
        if ar>25: o[y+3:y+h-3,x+3:x+w-3]=0
    d=cv2.distanceTransform(o,cv2.DIST_L2,5);d[:700]=0;d[1400:]=0;d[:,:800]=0;d[:,1600:]=0;hy,hx=np.unravel_index(d.argmax(),d.shape);n=len(z['S'])
    def pinta(t):
        k=(t-a)/(fin-a);q=ss(t,s1-1.7,fin+1.1);an=2380*(1.02+.05*k)*(1+1.5*q);e=an/2382;f=ss(t,s1-1.8,fin+.5);cx=mix(560,500+(1191-hx)*e,f);cy=mix(960,745+(1039-hy)*e,f);C=foto(t,cx,cy,an,np.full(n,1.5*ss(t,a-.12,a+.5)),1.4);return C
    return pinta
def e_noche():
    """esta noche: alguien mira el cielo"""
    z=recursos();G=z['gal'];xy,co,tm,ph=cielo(77,6500);g=np.random.default_rng(8);la=capa('colina');a=T('Así que esta noche');s1=T('Piensa en lo');s2=T('pudo borrar');s3=T('antes de que');fin=T('llegáramos',True)+1.0
    H2,W2=960,540;Y,X=np.mgrid[:H2,:W2].astype(np.float32);u=((X*2-620)*.86-(Y*2-420)*.50);v=((X*2-620)*.50+(Y*2-420)*.86);N=ruido(H2,W2,(5,12,28,60,120),9);N/=N.std();N3=ruido(H2,W2,(4,9,20,45,100),19);N3/=N3.std();u2=u+28*N;b=np.exp(-(u2/185)**2)*(1+.42*N)*np.exp(-(v/1300)**2);pol=np.exp(-((u2+18+30*N3)/52)**2)*np.clip(.72+.35*N3,0,1);mw=np.clip(b*(1-.80*pol),0,None);col=mix(np.array([.30,.34,.78]),np.array([.92,.50,.36]),np.exp(-(v/520)**2)[...,None]);VL=((mw[...,None]**1.5)*col*.25).astype(np.float32);nd=int(9000);dv=g.normal(0,1,nd);du=g.normal(0,150,nd);vv=dv*620;xd=np.c_[620+du*.86+vv*.50,420-du*.50+vv*.86];cd=paleta(nd,g)*g.lognormal(-3.2,.8,(nd,1))
    m=46;fp=np.c_[g.uniform(40,1040,m),g.uniform(90,1080,m)];fi=g.permutation(120)[:m];ft=g.uniform(70,230,m);fg=g.uniform(0,6.28,m);td=s2+.15+1.5*g.random(m)
    def pinta(t):
        k=(t-a)/(fin-a);C=lienzo();y=np.linspace(0,1,L.H)[:,None,None];C+=(np.array([.0012,.0026,.0130])*(1-y)+np.array([.010,.018,.050])*y**2.2).astype(np.float32);es=1.04+.05*k;C+=cv2.resize(VL,(L.W,L.H))
        q=lambda p:(p-[500,1200])*es+[500,1200];estrellas(C,q(xd),cd,1.5);estrellas(C,q(xy),co*(1+.25*np.sin(t*2.4+ph))[:,None],tm);w=ss(t,s1,s2+.1)
        for i in range(m):
            if w<=0: break
            h=t-td[i];vv_=.42*w*(1 if h<0 else math.exp(-h*3.));x,yy=q(fp[i]);pon(C,G[fi[i]],x,yy,ft[i],fg[i],vv_,color=AZ*1.15)
            if 0<h<.35: halo(C,x,yy,ft[i]*.6,AZ,.25*(1-h/.35)**2)
        o=acaba(C,int(t*1000),.45);encima(o,la,(540-500)*es+500,(960-1200)*es+1200,1080*es);return o*(1-ss(t,fin-.55,fin-.08))
    pinta.listo=True;return pinta
ESC=[('apaga','Mientras escuchas',e_apaga),('luz','No explotaron',e_luz),('camino','Pero aunque salieras',e_camino),('malla','Porque el espacio',e_malla),('cien','De cada cien',e_cien),('foto','Esas fotos',e_foto),('sol','Y ahora viene',e_sol),('otro1','las galaxias lejanas',lambda:e_otro('apaga')),('otro2','Si entonces nace',lambda:e_otro('abre')),('ocular','mirará más allá',e_ocular),('pizarra','Hará bien todas',e_pizarra),('placa','Te parece absurdo',e_placa),('pruebas','Nosotros tuvimos',e_pruebas),('otro3','Porque a esa civilización',lambda:e_otro('calma')),('noche','Así que esta noche',e_noche)]
def planos():
    c=[0.]+[T(f)-.1 for _,f,_ in ESC[1:]]+[T('llegáramos',True)+1.];return [(e[0],c[i],c[i+1]) for i,e in enumerate(ESC)]
