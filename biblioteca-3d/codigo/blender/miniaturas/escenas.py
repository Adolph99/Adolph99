"""Escenas. Cada una: monta() crea el decorado y devuelve anima(t). Los tiempos salen de las palabras."""
from comun import *
MAD=lambda n='madera',c='#8a5a33',v='#5b3519',e=(1,9,9),r=.42,capa=.25:pbr(n,c,r,veta=(v,e),esc=3.2,bump=.12,capa=capa)
def rejilla(o,m=3): return o
# --- piezas -----------------------------------------------------------------------------------
def campana(x,y,z,esc=1.,come=True,vid=None):
    """campana de cristal sobre peana de madera; el centro del vidrio queda en z+.30*esc"""
    m=MAD('peana','#6b3f22','#3a1e0e',(4,4,4),.3,.6) ;la=pbr('laton_c','#c8964a',.22,1.)
    p=torno('peana',[(0,0)]+redondea([(.235,0),(.235,.022),(.205,.034),(.205,.05),(0,.05)],.012),m,(x,y,z),72);a=torno('aro',redondea([(.178,.05),(.19,.05),(.19,.064),(.178,.064),(.178,.05)],.004),la,(x,y,z),72)
    q=np.linspace(0,np.pi/2,16);per=[(.172,.052),(.172,.36)]+[(.172*math.cos(k)+1e-5,.36+.172*math.sin(k)) for k in q[1:]]
    v=torno('campana',per,vid or vidrio('vidrio_c'),(x,y,z),72);b=bola('pomo',(x,y,z+.36+.172+.016),.018,la,24)
    for o in(p,a,v): o.scale=(esc,)*3
    b.location=(x,y,z+(.36+.172+.014)*esc);b.scale=(esc,)*3;return [p,a,v,b]
def maniqui(loc,mira=0.,gesto='sentado',come=True):
    """maniquí de dibujo, de madera clara, en piezas torneadas; mira hacia -x y gira con «mira»"""
    m=pbr('haya','#d9ae78',.45,veta=('#c08f58',(7,7,1.2)),esc=4,capa=.15,come=come);j=pbr('junta','#b5834c',.4,capa=.2,come=come);O=[]
    H=lambda n,a,b,r0,r1,h=1.15:O.append(tramo(n,a,b,[(1e-4,0),(r0*.72,.02),(r0*h,.2),(max(r0,r1)*h,.45),(r1*1.02,.8),(r1*.7,.98),(1e-4,1)],m))
    J=lambda p,r:O.append(bola('j',p,r,j,24))
    pe=(0,0,.50)
    O.append(bola('pelvis',pe,.135,m,36,(.95,1.12,.72)));J((.02,0,.61),.066);O.append(tramo('torso',(.02,0,.62),(.035,0,1.0),[(1e-4,0),(.085,.02),(.115,.2),(.15,.55),(.155,.78),(.115,.95),(.05,1.),(1e-4,1.)],m,40));O[-1].scale=(.82,1.12,1)
    O.append(tramo('cuello',(.03,0,.99),(.015,0,1.10),[(.042,0),(.036,.5),(.042,1)],j))
    cab=[bola('cabeza',(-.005,0,1.215),.108,m,48,(.98,.86,1.2))];O+=cab
    for s in(-1,1):
        h=(.03,.19*s,.94);J(h,.05)
        if gesto=='sentado': c=(-.02,.265*s,.70);mu=(-.255,.27*s,.675)
        else: c=(-.10,.24*s,.70);mu=(-.33,.12*s,.72)
        H('brazo',h,c,.042,.036);J(c,.038);H('ante',c,mu,.036,.028);J(mu,.027);H('mano',mu,(mu[0]-.13,mu[1]-.01*s,mu[2]-.004),.03,.018,1.05)
        ca=(-.05,.085*s,.49);ro=(-.47,.10*s,.50);J(ca,.068);H('muslo',ca,ro,.066,.05);J(ro,.05);to=(-.50,.10*s,.09);H('pierna',ro,to,.048,.034);J(to,.033);H('pie',(to[0]+.045,to[1],.045),(to[0]-.17,to[1]+.012*s,.034),.04,.03,1.05)
    p=D.objects.new('maniqui',None);C.scene.collection.objects.link(p)
    for o in O: o.parent=p
    p.location=loc;p.rotation_euler[2]=mira;return p,cab[0]
def sillon(loc,rot=0.):
    t=pbr('tela','#a8432f',.9,grano=.25,esc=60,bump=.25,tela=.6);pa=MAD('pata','#5a3520','#32190c',(4,4,4));O=[caja('as',(0,0,.31),(.66,.62,.17),t,.05,0,6),caja('cojin',(-.02,0,.405),(.60,.54,.11),t,.05,0,6),caja('resp',(.30,0,.66),(.17,.66,.80),t,.075,0,8)]
    O[2].rotation_euler[1]=.12
    for s in(-1,1): O.append(caja('br',(0,.36*s,.45),(.64,.13,.40),t,.06,0,7))
    for a in(-1,1):
        for b in(-1,1): O.append(tramo('p',(a*.26,b*.30,0),(a*.25,b*.29,.24),[(.016,0),(.028,1)],pa,16))
    p=D.objects.new('sillon',None);C.scene.collection.objects.link(p)
    for o in O:o.parent=p
    p.location=loc;p.rotation_euler[2]=rot;return p
def cuarto(noche=False):
    """el cuarto en miniatura: suelo, dos paredes, ventana al cielo, librería, mesa con la campana"""
    su=MAD('suelo','#94643c','#6a4023',(1.2,14,1),.38,.3);pa=pbr('pared','#2f5560',.85,grano=.08,esc=30,bump=.08);zo=pbr('zocalo','#e2d6c0',.5)
    for i in range(27): caja('tabla',(0,-4.97+i*.27,-.03),(7.6,.265,.06),su,.004,0,1).location.x=(.4 if i%2 else -.3)*.4
    caja('p1',(.8,2.25,2.2),(7.,.12,4.6),pa,.01);caja('zo1',(.8,2.17,.07),(6.9,.03,.14),zo,.006)
    # pared izquierda con hueco de ventana
    X=-2.3;caja('p2a',(X,-2.9,2.2),(.12,4.2,4.6),pa,.004);caja('p2b',(X,1.62,2.2),(.12,1.2,4.6),pa,.004);caja('p2c',(X,.11,.42),(.12,1.84,.95),pa,.004);caja('p2d',(X,.11,3.4),(.12,1.84,2.1),pa,.004);caja('zo2',(X+.08,.11,.07),(.03,4.4,.14),zo,.006)
    for y in(-.80,.11,1.02): caja('m',(X+.02,y,1.62),(.07,.045,1.47),zo,.006)
    for z in(.90,1.62,2.35): caja('m',(X+.02,.11,z),(.07,1.84,.045),zo,.006)
    # cielo tras la ventana
    g=np.random.default_rng(4);y,x=np.mgrid[0:512,0:512];im=np.zeros((512,512,3),np.float32)+np.array([.006,.013,.035]);im+=(np.exp(-((y-x*.6-120)/90.)**2)[...,None]*np.array([.03,.035,.07]))
    for _ in range(330): a,b=g.integers(2,510,2);im[a:a+2,b:b+2]+=g.lognormal(-1.2,1.)
    o=obj('cielo',[(-2.9,-1.4,.3),(-2.9,1.8,.3),(-2.9,1.8,3.),(-2.9,-1.4,3.)],[(0,1,2,3)],lamina_mat('cielo',imagen('cielo',im),1.6,True),False);o.data.uv_layers.new().data.foreach_set('uv',[0,0,1,0,1,1,0,1])
    # alfombra
    al=pbr('alf','#d8c7a4',.95,grano=.2,esc=90,bump=.3,tela=.4);al2=pbr('alf2','#b7543c',.95,grano=.2,esc=90,bump=.3,tela=.4);torno('alfo',redondea([(0,.012),(1.08,.012),(1.08,0)],.01),al,(-.1,.05,.001),90);torno('alfo2',[(.86,.0135),(.97,.0135)],al2,(-.1,.05,.001),90)
    # librería al fondo
    m=MAD('lib','#7a4c2a','#4d2b14',(1.5,9,1.5),.4,.2);x0=-.95
    for s in(-1,1): caja('l',(x0+s*.52,1.99,.95),(.04,.34,1.9),m,.006)
    for z in(.10,.55,1.0,1.45,1.88): caja('l',(x0,1.99,z),(1.02,.34,.035),m,.005)
    cs=['#b7543c','#e2b45c','#d8c7a4','#3f7d7a','#26343f','#8b3a3a','#c98a4b','#5f7f5a'];M=[pbr('lb%d'%i,c,.6,grano=.12,esc=20) for i,c in enumerate(cs)]
    for z in(.117,.567,1.017,1.467):
        x=x0-.48
        while x<x0+.44:
            w=g.uniform(.028,.06);h=g.uniform(.24,.35);
            if g.random()<.1: x+=.1;continue
            q=caja('li',(x+w/2,1.95+g.uniform(-.015,.015),z+h/2),(w*.94,.22,h),M[g.integers(8)],.004,0,2);x+=w
    # cuadros
    ma=pbr('marco','#c8964a',.3,1.)
    for cx,cz,w,h,c in((.55,1.55,.52,.68,'#d8c7a4'),(1.45,1.40,.42,.42,'#b7543c')):
        caja('ma',(cx,2.17,cz),(w,.035,h),ma,.008);caja('li',(cx,2.148,cz),(w*.84,.01,h*.86),pbr('lz'+c,c,.8),.002)
    o=bola('sol',(.55,2.14,1.62),.13,pbr('sl','#26343f',.8),40,(1,.03,1))
    # mesita con campana
    me=MAD('mesa','#7a4c2a','#4d2b14',(5,5,1.5),.35,.4);MX,MY=-1.12,.0;torno('tab',redondea([(0,.62),(.34,.62),(.34,.585),(0,.585)],.012),me,(MX,MY,0),72)
    tramo('pie',(MX,MY,.03),(MX,MY,.6),[(.05,0),(.028,.12),(.036,.4),(.025,.7),(.05,1)],me);torno('base',redondea([(0,.04),(.07,.04),(.2,.015),(.2,0)],.02),me,(MX,MY,.012),60)
    campana(MX,MY,.62,.92)
    # lámpara de pie
    la=pbr('laton','#c8964a',.25,1.);LX,LY=.95,1.45;torno('lb',redondea([(0,.03),(.17,.03),(.17,0)],.012),la,(LX,LY,.0),60);tubo('lp',[(LX,LY,.02),(LX,LY,1.62)],.012,la)
    pt=pbr('pantalla','#ffd9a0',.8,emi=1.7);torno('pan',[(.24,1.50),(.15,1.86)],pt,(LX,LY,0),60);tubo('ar',[(LX+.24*math.cos(a),LY+.24*math.sin(a),1.50) for a in np.linspace(0,6.283,60)[:-1]],.006,la,True)
    # planta
    ti=pbr('tiesto','#c96f4a',.7,grano=.15,esc=30);torno('ti',redondea([(0,0),(.12,0),(.165,.27),(.15,.27),(.14,.24),(0,.24)],.012),ti,(1.62,1.62,0),50);ho=pbr('hoja','#3f7a52',.45,grano=.3,esc=9)
    for i in range(15):
        a=i*2.4;L_=.45+.35*g.random();s=np.linspace(0,1,10);pz=np.c_[np.cos(a)*.42*s**1.4*(.6+L_*.6),np.sin(a)*.42*s**1.4*(.6+L_*.6),.24+L_*1.3*(s-.45*s**2.4)];w=.055*np.sin(np.pi*np.clip(s*.92+.06,0,1))**.8;n=np.array([-math.sin(a),math.cos(a),0])
        v=np.r_[pz+n*w[:,None],pz-n*w[:,None]];obj('h',v,[(k,k+1,k+11,k+10) for k in range(9)],ho,True,(1.62,1.62,0))
    # luces
    mundo('#5d7fa8' if noche else '#9fb4c8',.2 if noche else .32)
    foco((3.6,-4.2,4.6),(0,.2,.7),330 if noche else 420,'#ffe2bd' if not noche else '#9db8ff',2.2);punto((LX,LY,1.62),34 if noche else 28,'#ffb566',.09);foco((-2.8,.1,1.9),(0,0,.4),40,'#7fa6ff',1.7,1.3);return (MX,MY)
def gal_campana(MX,MY,z=.62,e=.92,f=3.2):
    g=galaxia('gal',(MX,MY,z+.285*e),.158*e,(.42,-.25,0),1,f,5200,True);punto((MX,MY,z+.33*e),1.6,'#ffd2a0',.05);return g
# --- 1. el borde del universo ------------------------------------------------------------------------
def pon(o,a,b):
    a,b=Vector(a),Vector(b);o.rotation_mode='QUATERNION';o.location=a;o.rotation_quaternion=Vector((0,0,1)).rotation_difference(b-a)
def de_pie(loc):
    """maniquí de pie, mirando a -x; el brazo del lado de la cámara es móvil y devuelve su función de postura"""
    m=pbr('haya','#d9ae78',.45,veta=('#c08f58',(7,7,1.2)),esc=4,capa=.15);j=pbr('junta','#b5834c',.4,capa=.2);O=[];x0,y0,z0=loc
    V=lambda x,y,z:(x+x0,y+y0,z+z0)
    def H(a,b,r0,r1,h=1.15,q=None): o=tramo('mi',a,b,[(1e-4,0),(r0*.72,.02),(r0*h,.2),(max(r0,r1)*h,.45),(r1*1.02,.8),(r1*.7,.98),(1e-4,1)],m);return o
    J=lambda p,r:bola('j',p,r,j,24)
    bola('pelvis',V(0,0,.87),.135,m,36,(.95,1.12,.72));J(V(.0,0,.98),.066);o=tramo('torso',V(0,0,.98),V(.005,0,1.36),[(1e-4,0),(.085,.02),(.115,.2),(.15,.55),(.155,.78),(.115,.95),(.05,1.),(1e-4,1.)],m,40);o.scale=(.82,1.12,1)
    tramo('cuello',V(.0,0,1.35),V(-.01,0,1.46),[(.042,0),(.036,.5),(.042,1)],j);cab=bola('cabeza',V(-.02,0,1.575),.108,m,48,(.98,.86,1.2))
    for s in(-1,1):
        J(V(0,.19*s,1.30),.05);ca=V(0,.085*s,.86);ro=V(.0,.09*s,.48);to=V(.01,.095*s,.08);J(ca,.068);H(ca,ro,.066,.05);J(ro,.05);H(ro,to,.048,.034);J(to,.033);H((to[0]+.045,to[1],z0+.045),(to[0]-.17,to[1]+.01*s,z0+.034),.04,.03,1.05)
    h=V(0,.19,1.30);c=V(.03,.255,1.06);mu=V(-.03,.27,.83);H(h,c,.042,.036);J(c,.038);H(c,mu,.036,.028);J(mu,.027);H(mu,V(-.05,.27,.69),.03,.018,1.05)
    L1,L2=.26,.25;S=Vector(V(0,-.20,1.30));br=H((0,0,0),(0,0,L1),.043,.037);an=H((0,0,0),(0,0,L2),.037,.028);co=J((0,0,0),.038);mu=J((0,0,0),.027);ho=torno('corte',[(1e-5,.0),(.0285,.0)],_hold(),n=24)
    mano=D.objects.new('mano',None);C.scene.collection.objects.link(mano);M=[]           # palma y dedos, eje z hacia la punta
    pa=caja('palma',(0,0,.058),(.026,.072,.084),m,.012,0,5);M.append(pa)
    for i,(y,l) in enumerate(((-.027,.066),(-.009,.077),(.009,.073),(.027,.058))):
        a=(0,y,.098);b=(.004,y*1.12,.098+l*.52);d=(.013,y*1.2,.098+l);M+=[H(a,b,.0088,.0082),J(b,.0082),H(b,d,.0082,.0066)]
    M+=[H((.004,-.030,.03),(.012,-.062,.068),.0105,.0092),J((.012,-.062,.068),.009),H((.012,-.062,.068),(.02,-.072,.108),.0092,.007)]
    for o in M:o.parent=mano
    def brazo(w,con_mano=True):
        """w: muñeca (mundo). Codo hacia abajo."""
        w=Vector(w);v=w-S;d=min(v.length,L1+L2-1e-3);u=v.normalized();w=S+u*d;a=(L1*L1-L2*L2+d*d)/(2*d);h_=math.sqrt(max(L1*L1-a*a,0));q=(Vector((0,-.25,-1))-u*Vector((0,-.25,-1)).dot(u)).normalized();e=S+u*a+q*h_
        pon(br,S,e);pon(an,e,w);co.location=e;mu.location=w;f=(w-e).normalized();pon(mano,w,w+f)
        for o in M:o.hide_render=not con_mano
        mu.hide_render=not con_mano;ho.hide_render=con_mano;pon(ho,w+f*.0035,w+f);return w,e
    return brazo,cab
def e_borde():
    limpia();mundo('#0b1430',.6);ci=bola('cie',(0,0,0),900,_interior(True),48);o,pos,rad=estrellas(6500,40,420,.00062,8,7.,True)
    g=galaxia('g',(10.5,40,7.5),11,(1.02,.42,0),5,2.7,7000,True,cal='#ffcf9a',fr='#6f9dff')
    ma=MAD('muelle','#7d5636','#4a2d18',(12,1.3,1),.6,.05);vi=MAD('viga','#5a3b24','#32200f',(1.2,9,9),.6,.05);gg=np.random.default_rng(3)
    for i in range(46): caja('tb',(-.8+i*.152,gg.uniform(-.015,.015),-.022+gg.uniform(-.004,.004)),(.142,1.24,.044),ma,.006,gg.uniform(-.008,.008),2)
    for y in(-.42,.42): caja('vg',(2.6,y,-.105),(7,.09,.12),vi,.01)
    for x in(.95,2.75,4.6):
        for y in(-.60,.60):
            if y<0 and x<1: continue
            caja('po',(x,y,.12),(.10,.10,.95),vi,.014)
    tubo('cu',[(.95+1.8*k,.60,.52-.20*math.sin(math.pi*k)) for k in np.linspace(0,1,24)],.014,pbr('cuerda','#cdb48a',.9,grano=.3,esc=60));tubo('cu',[(2.75+1.85*k,.60,.52-.20*math.sin(math.pi*k)) for k in np.linspace(0,1,24)],.014,D.materials['cuerda'])
    # farol
    la=pbr('laton','#c8964a',.25,1.);X,Y=.95,.60;torno('f1',redondea([(0,.62),(.075,.62),(.075,.595),(0,.595)],.006),la,(X,Y,0),40);torno('f2',redondea([(.0,.90),(.03,.87),(.085,.82),(.085,.805),(0,.805)],.006),la,(X,Y,0),40);tubo('f3',[(X+.045*math.cos(a),Y,.90+.045*math.sin(a)) for a in np.linspace(0,3.14,16)],.005,la);tramo('ll',(X,Y,.64),(X,Y,.75),[(1e-4,0),(.022,.2),(.026,.4),(.012,.8),(1e-4,1)],luz_mat('llama','#ffb35c',14,True))
    for a in np.arange(0,6.28,math.pi/2): tubo('f4',[(X+.07*math.cos(a),Y+.07*math.sin(a),.61),(X+.07*math.cos(a),Y+.07*math.sin(a),.815)],.004,la)
    punto((X,Y,.71),11,'#ffb163',.03);brazo,cab=de_pie((.44,0,0))
    foco((2.4,-2.6,2.7),(.4,0,1.),75,'#ffe6c8',1.2);foco((3.4,2.4,2.),(.4,0,1.),110,'#7fa6ff',1.1);foco((-.3,-1.6,2.6),(.4,0,1.1),16,'#cfe0ff',.8)
    s1=T('sacaras la mano');s2=T('no la verías');s3=T('simplemente tu mano');s4=T('dejaría de existir');s5=T('porque ahí fuera');n1=T('no hay espacio');n2=T('no hay tiempo');n3=T('no hay nada');fin=T('Trata de imaginarte')
    W=[(-9,(.40,-.23,.80)),(.35,(.38,-.23,.82)),(s1-.05,(.15,-.21,1.18)),(s1+.75,(-.025,-.20,1.31)),(s3+.1,(-.03,-.20,1.31)),(s4+.4,(.17,-.43,1.29)),(99,(.18,-.43,1.31))]
    def anima(t):
        for (a,p),(b,q) in zip(W,W[1:]):
            if a<=t<b: w=Vector(p).lerp(Vector(q),ss(t,a,b))
        w.z+=.004*math.sin(t*2.3);w.x+=.004*math.sin(t*1.7)*(t>s2);brazo(w,t<s3+.35);g.rotation_euler[2]=t*.05
        if t<s2-.05: k=ss(t,-1.5,s2+.6);camara((0,mix(-4.7,-3.9,k),mix(1.55,1.45,k)),(mix(.40,.34,k),0,1.10),50,.42)
        elif t<s5-.05: k=(t-s2)/(s5-s2);camara((0,mix(-1.75,-1.52,k),1.45),(mix(.11,.14,ss(t,s3,s4+.4)),-.2,1.30),50,.40,(0,-.2,1.3),5)
        x=.40*ss(t,n1-.15,n1+.65)+.34*ss(t,n2-.15,n2+.65)+1.3*ss(t,n3-.15,n3+.75)
        if t>=s5-.05: k=ss(t,s5-1.,n3+.3);camara((x,mix(-3.8,-4.4,k),1.5),(.42,0,1.10),50,.42)
        nada(r=-1,h=(x,0,1.1),f=(1,0,0),k=1.02 if t>n3+.75 else 0)
    return anima
# --- 2a. el negro es algo que ves ------------------------------------------------------------------
def e_negro():
    limpia();mundo('#c9b79c',.55);nada(r=-1);fo=pbr('ciclo','#b7543c',.85,grano=.05,esc=5);y=np.linspace(0,np.pi/2,14);per=[(-3.5,0)]+[(1.2+.9*math.sin(q),.9-.9*math.cos(q)) for q in y]+[(2.1,4)];n=len(per);obj('cic',[(x,a,b) for a,b in per for x in(-5,5)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)],fo)
    torno('ped',redondea([(0,.36),(.24,.36),(.24,0)],.012),pbr('yeso','#234a54',.8,grano=.06,esc=30,bump=.1),n=90);s=bola('negra',(0,0,.36+.165),.165,pbr('negro','#050506',.16,capa=1.),90)
    foco((-1.6,-1.5,2.),(0,0,.45),75,'#fff1dc',.9);foco((1.7,-.3,1.),(0,0,.5),30,'#ffc99a',.3,1.3);hu=bola('hu',(0,0,.52),1.,_hold(),64);a=T('Trata de imaginarte');b=T('Entonces piensas')
    def anima(t): k=(t-a)/(b-a);camara((.46-.5*k,-2.35+.62*k,.90),(0,0,.44),55,.41,(0,-.12,.52),4);r=T('Lo primero que');z=cl((r+1.3-t)/1.5);z=z*z*(3-2*z);hu.hide_render=z<=0;hu.scale=(max(z,1e-3)*1.7,)*3
    return anima
# --- 2b. el vacío tiene tamaño; la nada, no ---------------------------------------------------------
def cinta(largo,mat,mt,alto=.075,y0=0.):
    """cinta métrica de acero: marcas en geometría"""
    O=[caja('ci',(largo/2,y0,alto/2),(largo,.0016,alto),mat,.0004)]
    for i in range(1,int(largo/.0125)):
        h=.038 if i%10==0 else .026 if i%5==0 else .015;O.append(caja('mk',(i*.0125,y0-.0011,alto-h/2),(.0016 if i%5 else .0024,.0006,h),mt,0))
    return O
def e_vacio():
    limpia();mundo('#8fa9b5',.42);nada(r=-1);su=MAD('mesa','#6f4526','#43240f',(1,7,7),.3,.5);caja('tab',(0,-.4,-.03),(4.4,3.4,.06),su,.01);pa=pbr('pared','#2f5560',.88,grano=.08,esc=20,bump=.05);obj('pa',[(-6,1.6,-2),(6,1.6,-2),(6,1.6,4),(-6,1.6,4)],[(0,1,2,3)],pa);campana(0,0,0)
    ac=pbr('acero','#f0c64c',.45);mt=pbr('tinta','#1b1b1d',.6);O=cinta(.50,ac,mt);p=D.objects.new('cinta',None);C.scene.collection.objects.link(p)
    for o in O:o.parent=p
    p.rotation_euler=(0,-math.pi/2,0);p.location=(.262,-.10,0);cj=caja('cj',(.287,-.08,.045),(.10,.055,.09),pbr('caja','#b7543c',.35,capa=.5),.018,0,5)
    # reloj de bolsillo: queda fuera de la nada hasta «cuándo»
    la=pbr('laton2','#c8964a',.2,1.,come=False);es=pbr('esfera','#f1e8d6',.6,come=False);ne=pbr('aguja','#1b1b1d',.4,come=False);R_=D.objects.new('reloj',None);C.scene.collection.objects.link(R_);K=[]
    K.append(torno('cr',redondea([(0,-.016),(.085,-.016),(.094,0),(.085,.016),(.076,.016),(.076,.009),(0,.009)],.006),la,n=72));K.append(torno('ef',[(0,.0095),(.075,.0095)],es,n=72))
    for i in range(12): a=i*math.pi/6;K.append(caja('h',(math.cos(a)*.064,math.sin(a)*.064,.0103),(.014 if i%3==0 else .008,.0036 if i%3==0 else .002,.001),ne,0,a))
    ag=[]
    for L_,w,z in((.034,.005,.0125),(.054,.0034,.0140),(.060,.0014,.0152)): q=D.objects.new('ag',None);C.scene.collection.objects.link(q);c=caja('a',(L_/2-.006,0,z),(L_,w,.0012),ne,0);c.parent=q;q.parent=R_;ag.append(q)
    K.append(bola('ej',(0,0,.0145),.0042,la,16));K.append(tramo('co',(0,.092,0),(0,.112,0),[(.010,0),(.012,.5),(.010,1)],la,20));K.append(tubo('an',[(.019*math.cos(a),.130+.019*math.sin(a),0) for a in np.linspace(0,6.283,40)[:-1]],.0028,la,True))
    for o in K:o.parent=R_
    R_.location=(-.245,-.20,.105);R_.rotation_euler=(math.radians(76),0,math.radians(8));pie=caja('pi',(-.245,-.165,.045),(.05,.05,.09),su,.006)
    foco((-1.5,-1.4,1.8),(0,0,.2),58,'#ffe0b8',.7);foco((-.2,1.0,1.7),(.1,1.6,.6),22,'#7fd0d8',1.);foco((1.5,.5,1.2),(0,0,.25),20,'#8fc0ff',.4,1.);ho=D.objects['campana']
    a=T('Entonces piensas');t0=T('mide algo');n1=T('La nada no mide');n2=T('No dura');n3=T('no está en ninguna');fin=T('Hay un truco');hu=bola('hueco',(0,0,.27),1.,_hold(),64);hr=bola('hueco2',(0,0,0),1.,_hold(),64);R0=Vector(R_.location);hijos=[x for x in D.objects if x.parent==R_ or (x.parent and x.parent.parent==R_)]
    def anima(t):
        k=ss(t,a-1,n3+.5);camara((-.42+.5*k,-2.12+.22*k,.60-.06*k),(-.015,0,.25),52,.40,(0,-.08,.28),4.5)
        s=.02+.98*sal(t,t0-.45,t0+.65);p.scale=(s,1,1)
        z=.165*sal(t,n1-.1,n1+.5);hu.hide_render=z<=0;hu.scale=(max(z,1e-4),)*3
        r=-1 if t<n1+.25 else .10+.33*sal(t,n1+.25,n1+1.)+3.6*ss(t,n3-.05,n3+1.15)**1.6;nada(c=(.03,-.02,.27),r=r)
        q=ss(t,n1,n2);R_.rotation_euler=(math.radians(76),0,math.radians(8)-.2*q)
        for g_,v in zip(ag,(.013,.16,3.)): g_.rotation_euler[2]=math.radians(90)-(t*v+{.013:2.1,.16:.8}.get(v,0))
        z=sal(t,n2+.1,n2+.85);hr.hide_render=z<=0;hr.location=(R0.x+.03,R0.y-.02,R0.z+.01);hr.scale=(.17*z+1e-4,)*3
        for x in hijos: x.hide_render=z>=1
    return anima
def _hold():
    m=D.materials.get('hold')
    if m: return m
    m=D.materials.new('hold');m.use_nodes=True;n=m.node_tree;n.nodes.clear();n.links.new(n.nodes.new('ShaderNodeHoldout').outputs[0],n.nodes.new('ShaderNodeOutputMaterial').inputs[0]);return m
# --- 3. detrás de tu cabeza -------------------------------------------------------------------------
def e_cabeza():
    limpia();MX,MY=cuarto();g=gal_campana(MX,MY);sillon((.35,.0,0));m,cab=maniqui((.30,0,0),come=False);H=(.295,0,1.215)
    a=T('Hay un truco');q=T('detrás de tu cabeza');b=T('No ves sombra');nn=T('antes de nacer');fin=T('Pero lo que da miedo');hu=bola('hu',(.26,-.05,.95),1.,_hold(),64)
    def anima(t):
        g.rotation_euler[2]=t*.3
        if t<b-.1: k=ss(t,a-.8,b+.6);camara((mix(2.1,.9,k),mix(-5.2,-4.7,k),mix(3.1,2.4,k)),(mix(.12,.16,k),.1,.86),46,.42)
        else: k=(t-b)/(fin-b);camara((mix(.74,.36,k),mix(-2.75,-2.15,k),1.42),(.22,0,1.08),50,.40,(.2,-.05,1.2),4.5)
        ang=math.pi*(1-.47*ss(t,q-.25,q+1.05)-.53*ss(t,nn+.1,nn+1.1));nada(r=-1,h=H,f=(-1,0,.0),k=1.01 if ang<.01 else math.cos(ang) if ang<math.pi-1e-3 else -2)
        z=ss(t,nn-.05,nn+1.1)**1.5;hu.hide_render=z<=0;hu.scale=(max(z,1e-4)*1.25,)*3
    return anima
# --- 4a. vaciar una caja ----------------------------------------------------------------------------
def e_caja():
    limpia();nada(r=-1);mundo('#7f95a3',.30);su=pbr('banco','#b9c2c4',.35,.9,grano=.1,esc=12);caja('ban',(0,-.9,-.04),(6,5.0,.08),su,.01);pa=pbr('pared','#d8c7a4',.9,grano=.06,esc=20);obj('pa',[(-6,1.9,-2),(6,1.9,-2),(6,1.9,4),(-6,1.9,4)],[(0,1,2,3)],pa)
    la=pbr('laton','#c8964a',.24,1.);ac=pbr('acero','#aeb6ba',.28,1.);go=pbr('goma','#1c1d20',.6);W,H_=.30,.46;os=pbr('osc','#20343c',.7)
    caja('base',(0,0,.035),(W*2+.10,W*2+.10,.07),ac,.012);caja('tapa',(0,0,.07+H_+.025),(W*2+.10,W*2+.10,.05),ac,.012);caja('fnd',(0,W+.004,.07+H_/2),(W*2,.008,H_),os,0)
    for x in(-1,1):
        for y in(-1,1): tubo('po',[(x*W,y*W,.06),(x*W,y*W,.08+H_)],.013,la);bola('tu',(x*(W+.02),y*(W+.02),.07+H_+.055),.017,la,16)
    vi=vidrio('vi',tinte='#eef8f6');v1=caja('v1',(0,-W,.07+H_/2),(W*2,.006,H_),vi,0);caja('v2',(-W,0,.07+H_/2),(.006,W*2,H_),vi,0);caja('v3',(W,0,.07+H_/2),(.006,W*2,H_),vi,0)
    # tubo de la bomba y manómetro
    tubo('man',[(.35+.02*0+x,0,z) for x,z in [(0,.16)]+[(.06+.09*math.sin(a),.16-.09+.09*math.cos(a)) for a in np.linspace(0,1.57,10)]+[(.15,-.02)]],.022,go);torno('bri',redondea([(0,0),(.042,0),(.042,.02),(0,.02)],.004),la,(.335,0,.16)).rotation_euler=(0,math.pi/2,0)
    # bombilla
    tubo('ca',[(0,0,.07+H_),(0,0,.44)],.004,go);torno('cas',redondea([(0,.045),(.017,.045),(.017,0),(0,0)],.004),la,(0,0,.40),30);bm=pbr('bomb','#ffd9a0',.4,emi=9.);bola('bom',(0,0,.375),.034,bm,30,(1,1,1.15));pl=punto((0,0,.36),7,'#ffc98a',.035)
    ctr=np.array([0,0,.07+H_/2]);g=np.random.default_rng(5);n=170;p0=np.c_[g.uniform(-W+.03,W-.03,n),g.uniform(-W+.03,W-.03,n),g.uniform(.10,.05+H_,n)];r0=g.uniform(.0035,.0075,n);ph=g.uniform(0,6.28,(n,3));ord_=g.random(n)
    pp=puntos('aire',p0,r0,np.array([.62,.85,1.])*g.uniform(.5,1.2,(n,1)),pbr('ai','#9fd2e6',.3,emi=.7));at=bola('atomo',(0,0,.24),.022,pbr('at','#ff8a5c',.3,emi=2.2),30);pa_=punto((0,0,.24),.5,'#ff8a5c',.02)
    # el vacío que tiembla: malla de latón muy fina
    N=26;ma=luz_mat('ma','#8fd8ea',1.5);cu=D.curves.new('red','CURVE');cu.dimensions='3D';cu.bevel_depth=.0011;cu.bevel_resolution=1;cu.materials.append(ma);xs=np.linspace(-W+.025,W-.025,N)
    for i in range(2*N): s=cu.splines.new('POLY');s.points.add(N-1);s.use_smooth=True
    red=D.objects.new('red',cu);C.scene.collection.objects.link(red);kk=g.normal(size=(14,2))*13;pw=g.uniform(0,6.28,14);om=g.uniform(4,11,14);X,Y=np.meshgrid(xs,xs,indexing='ij')
    foco((-1.7,-1.7,2.1),(0,0,.3),60,'#fff0da',.9);foco((1.8,.6,1.3),(0,0,.3),30,'#9ec9ff',.4,1.2)
    a=T('Pero lo que da miedo');ta=T('el aire la luz');tl=T('la luz hasta');tm=T('hasta el último átomo');tv=T('Siempre queda algo');tt=T('temblando');tn=T('Por eso hay');fin=T('que el universo no nació');hu=bola('hu',(0,0,.28),1.,_hold(),64);SAL=np.array([.31,0,.16])
    def anima(t):
        k=ss(t,a-.6,fin+.4);camara((mix(-.62,.38,k),mix(-2.35,-1.75,k),mix(.86,.66,k)),(.03,0,.28),48,.40,(0,-.1,.28),5)
        v=.012*np.sin(t*np.array([.9,1.1,.8])+ph);e=np.array([ss(t,ta-.1+o*.55,ta+.55+o*.75) for o in ord_])[:,None];p=(p0+v)*(1-e**1.6)+SAL*e**1.6;mueve(pp,p,r0*(e[:,0]<.985)*(1-.5*e[:,0])+1e-6)
        l=1-ss(t,tl+.15,tl+.35);bm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=9*l+.02;pl.data.energy=7*l
        q=ss(t,tm+.75,tm+1.35);z=ss(t,tl,tm+.2);x=Vector((.012*math.sin(t*2.1),0,.24+.012*math.sin(t*1.7))).lerp(Vector(SAL),q**1.5);at.location=x;pa_.location=x;at.scale=((.45+.75*z)*(1-.6*q) if q<.98 else 1e-4,)*3;pa_.data.energy=.6*z*(1-q)
        z=ss(t,tn+.2,fin-.02);hu.hide_render=z<=0;v1.hide_render=z>0;hu.scale=(max(z**1.5*1.6,1e-4),)*3;am=.026*ss(t,tv,tt+.3)+.008*ss(t,tv-.2,tv+.2)+.022*ss(t,tt+.8,tn);vis=ss(t,tv-.3,tv+.5);red.hide_render=vis<=0;ma.node_tree.nodes['E'].inputs[1].default_value=1.7*vis
        if vis>0:
            Z=sum(np.sin(X*a_+Y*b_+c_+o_*t) for (a_,b_),c_,o_ in zip(kk,pw,om))/3.;bo=np.clip((1-np.maximum(abs(X),abs(Y))/(W-.02))*6,0,1);Z=.25+am*Z*bo
            for i in range(N):
                for s,co in((cu.splines[i],np.c_[X[i],Y[i],Z[i],np.ones(N)]),(cu.splines[N+i],np.c_[X[:,i],Y[:,i],Z[:,i],np.ones(N)])): s.points.foreach_set('co',co.astype(np.float32).ravel())
            cu.update_tag()
    return anima
# --- 5. nacer de la nada y burbuja de nada -------------------------------------------------------------
def e_quiebra():
    """la nada (una lámina lisa) se agrieta y salta en pedazos; detrás está el universo"""
    from scipy.spatial import Voronoi
    limpia();nada(r=-1);mundo('#000000',0);bola('cie',(0,0,0),900,_interior(),48);o,pos,rad=estrellas(7500,14,420,.00062,8,7.)
    G=[galaxia('g%d'%i,p,r,ro,20+i,f,6000 if i<1 else 1500,False,cal=c1,fr=c2) for i,(p,r,ro,f,c1,c2) in enumerate((((.3,30,1.5),9,(.95,.42,0),2.9,'#ffd2a0','#79a8ff'),((9,46,-16),7.,(1.25,-.5,0),2.2,'#ffc08a','#ff9ab0'),((-10,60,22),7,(.5,.9,0),2.2,'#ffe2c0','#8fd0ff'),((-15,70,-20),8,(1.4,.2,0),2.,'#ffd2a0','#9fb4ff')))]
    g=np.random.default_rng(12);n=190;q=g.exponential(.42,n);a_=g.uniform(0,6.283,n);S=np.c_[q*np.cos(a_),q*np.sin(a_)*1.5];S=S[(abs(S[:,0])<1.6)&(abs(S[:,1])<2.4)];bx=[(x,y) for x in np.linspace(-1.7,1.7,5) for y in(-2.6,2.6)]+[(x,y) for y in np.linspace(-2.1,2.1,6) for x in(-1.8,1.8)];S=np.r_[S,np.array(bx),np.array([(x,y) for x in(-9,0,9) for y in(-9,0,9) if x or y])];vo=Voronoi(S)
    PZ=[]
    for i,r_ in enumerate(vo.point_region):
        k=vo.regions[r_]
        if k and -1 not in k and abs(S[i]).max()<8: PZ.append(vo.vertices[k].clip(-6,6))
    V=[];F=[];CE=[];TI=[]
    for p in PZ:
        c=p.mean(0);m=len(p);b0=sum(len(x) for x in V);V.append(np.r_[np.c_[p,np.zeros(m)],np.c_[p,np.ones(m)]]);CE+=[(*c,0)]*(2*m);F+=[tuple(range(b0,b0+m)),tuple(range(b0+2*m-1,b0+m-1,-1))]+[(b0+j,b0+(j+1)%m,b0+m+(j+1)%m,b0+m+j) for j in range(m)];TI+=[0,0]+[1]*m
    V=np.concatenate(V);CE=np.array(CE);Id=np.concatenate([[i]*(2*len(p)) for i,p in enumerate(PZ)]);me_=obj('trozos',V,F,_hold(),False);me_.data.materials.append(pbr('canto','#e8dcc2',.7,emi=.25,come=False));me_.data.polygons.foreach_set('material_index',TI);N=len(PZ);eje=g.normal(size=(N,3));eje/=np.linalg.norm(eje,axis=1)[:,None];vg=g.uniform(.5,1.6,N);di=np.array([np.hypot(*p.mean(0)) for p in PZ]);gro=g.uniform(.03,.07,N)
    DY=4.;foco((0,DY+2.5,0),(0,0,0),260,'#ffd9a8',2.);foco((-3,1,3),(0,DY,0),160,'#a9c8ff',1.)
    a=T('que el universo no nació');c1=T('universo no nació');q_=T('quebró');gr=T('por esa grieta');fin=T('Pero si venimos')
    def anima(t):
        k=ss(t,q_+.3,fin+.3);camara((0,mix(0,13.5,k),0),(.3*k,30,1.5*k),40,.42);
        ab=np.clip((sal(t,c1-.2,q_+.1)*1.15+.9*ss(t,q_-.12,q_+.05)-di)/.35,0,1);gap=ab*(.010+.022*ss(t,c1,q_)+.05*ss(t,q_-.05,q_+.15))
        ti=np.maximum(t-q_-.02-di*.10,0);L=V-CE;L[:,:2]*=(1-gap[Id]/np.maximum(np.hypot(L[:,0],L[:,1]),.05))[:,None].clip(.0,1);X=np.c_[L[:,0],L[:,2]*gro[Id],L[:,1]]
        an=(vg*ti*1.5)[Id][:,None];e=eje[Id];X=X*np.cos(an)+np.cross(e,X)*np.sin(an)+e*(e*X).sum(1)[:,None]*(1-np.cos(an))
        ce=np.array([p.mean(0) for p in PZ]);uu=ce/np.maximum(di,.08)[:,None];de=ti*1.1*vg+ti**2*.9;Q=np.c_[ce[:,0]+uu[:,0]*de,DY-ti*1.3*vg-ti**2*1.2,ce[:,1]+uu[:,1]*de]
        me_.data.vertices.foreach_set('co',(X+Q[Id]).astype(np.float32).ravel());me_.data.update();me_.hide_render=t>q_+3.2
        for i,g_ in enumerate(G): g_.rotation_euler[2]=t*(.10-.02*i)
    return anima
def _interior(come=False):
    m=D.materials.new('int');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes;L=nt.links;o=N.new('ShaderNodeOutputMaterial');e=N.new('ShaderNodeEmission');ge=N.new('ShaderNodeNewGeometry');t=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.6;ra=N.new('ShaderNodeValToRGB')
    ra.color_ramp.elements[0].color=(.0015,.003,.010,1);ra.color_ramp.elements[1].color=(.020,.018,.055,1);L.new(no.outputs[0],ra.inputs[0]);L.new(ra.outputs[0],e.inputs[0]);L.new(ge.outputs['Backfacing'],x.inputs[0]);L.new(t.outputs[0],x.inputs[1]);L.new(e.outputs[0],x.inputs[2]);m.cycles.emission_sampling='NONE';sh=x.outputs[0]
    if come: y=N.new('ShaderNodeMixShader');gn=N.new('ShaderNodeGroup');gn.node_tree=grupo_nada();h=N.new('ShaderNodeHoldout');L.new(gn.outputs[0],y.inputs[0]);L.new(sh,y.inputs[1]);L.new(h.outputs[0],y.inputs[2]);sh=y.outputs[0]
    L.new(sh,o.inputs[0]);return m
# --- 6. la Tierra dentro de su canica de universo ------------------------------------------------------
def e_canica():
    limpia();nada(r=-1);mundo('#000000',0);RT=.17;bola('fon',(0,0,0),.985,_interior(),96);o,pos,rad=estrellas(1500,.42,.95,.0011,11,4.5);bola('can',(0,0,0),1.,borde_mat('bo','#8fc8ff',2.2,7.),96);bola('vid',(0,0,0),1.004,vidrio('vc',False,'#ffffff',1.22),96)
    m=D.materials.new('tie');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;b=N['Principled BSDF'];sol=Vector((-.62,-.74,.32)).normalized()
    ti=N.new('ShaderNodeTexImage');ti.image=D.images.load(R+'/public/tierra_dia.jpg');no=N.new('ShaderNodeTexImage');no.image=D.images.load(R+'/public/tierra_noche.jpg');li=N.new('ShaderNodeMix');li.data_type='RGBA';li.blend_type='LIGHTEN';li.inputs[0].default_value=1.;L.new(ti.outputs[0],li.inputs[6]);li.inputs[7].default_value=(.008,.036,.095,1);L.new(li.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.55;b.inputs['Specular IOR Level'].default_value=.25
    ge=N.new('ShaderNodeNewGeometry');dp=N.new('ShaderNodeVectorMath');dp.operation='DOT_PRODUCT';L.new(ge.outputs['Normal'],dp.inputs[0]);dp.inputs[1].default_value=sol;mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.12;mr.inputs[2].default_value=-.12;mr.inputs[3].default_value=0;mr.inputs[4].default_value=1.6;L.new(dp.outputs['Value'],mr.inputs[0]);L.new(no.outputs[0],b.inputs['Emission Color']);L.new(mr.outputs[0],b.inputs['Emission Strength'])
    e=bola('tierra',(0,0,0),RT,m,160);me=e.data;co=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)/RT;U=[]
    for p in me.polygons:
        q=[co[i] for i in p.vertices];lo=[math.atan2(c[1],c[0])/(2*math.pi)+.5 for c in q]
        if max(lo)-min(lo)>.5: lo=[x+1 if x<.5 else x for x in lo]
        for c,x in zip(q,lo): U+=[x,math.asin(cl(float(c[2]),-1,1))/math.pi+.5]
    me.uv_layers.new().data.foreach_set('uv',U);bola('atm',(0,0,0),RT*1.022,borde_mat('atm','#6ab2ff',1.5,6.),96)
    bola('luna',(.36,.16,.17),RT*.27,pbr('lun','#b9b3aa',.95,grano=.45,esc=30,bump=.4,come=False),64);l=D.lights.new('sol','SUN');l.energy=5.4;l.angle=.01;so=D.objects.new('sol',l);C.scene.collection.objects.link(so);so.rotation_euler=sol.to_track_quat('Z','Y').to_euler();foco((-3,-3,4),(0,0,0),120,'#fff0dc',1.2)
    for x in('fon','can','vid','atm'): D.objects[x].visible_shadow=False
    a=T('Pero si venimos');s1=T('la nada nunca se fue');s2=T('Sigue detrás');s3=T('a tu alrededor');fin=T('Así que no preguntes')
    def anima(t):
        k=ss(t,s1-.5,s3+1.6);d=.80*(14./.80)**k+.05*(t-a)*(1-k);camara((.10*(1-k),-d,.10*(1-k)+.02),(0,0,0),50,.41);e.rotation_euler[2]=math.radians(2)+(t-a)*.035
        for x in('can','vid'): D.objects[x].hide_render=d<1.12
    return anima
# --- 7. ya empezó a entrar ---------------------------------------------------------------------------------
def e_final():
    limpia();MX,MY=cuarto(True);g=gal_campana(MX,MY);sillon((.35,.0,0));m,cab=maniqui((.24,0,0),come=True)
    a=T('Así que no preguntes');b=T('Pregúntate cuánto');y=T('nos va a dejar');D_=T('estar aquí',True)+1.0;Cn=(1.22,2.16,1.72)
    def anima(t):
        g.rotation_euler[2]=t*.3;k=ss(t,a-.8,D_);camara((mix(-1.15,.55,k),mix(-5.0,-4.3,k),mix(1.35,1.75,k)),(mix(-.45,.42,k),.3,mix(.98,1.12,k)),50,.42)
        r=-1 if t<a+.9 else .02+.16*sal(t,a+.9,a+1.7)+.42*ss(t,b,y)+1.0*ss(t,y-.2,D_-.8)+6.5*ss(t,D_-1.25,D_-.25)**2;nada(c=Cn,r=r)
    return anima
def planos():
    q=[('borde','Si llegaras'),('negro','Trata de imaginarte'),('vacio','Entonces piensas'),('cabeza','Hay un truco'),('caja','Pero lo que da miedo'),('quiebra','que el universo no nació'),('canica','Pero si venimos'),('final','Así que no preguntes')]
    c=[0.]+[T(f)-.1 for _,f in q[1:]]+[T('estar aquí',True)+1.];return [(n,c[i],c[i+1]) for i,(n,_) in enumerate(q)]
