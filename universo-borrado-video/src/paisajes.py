"""Blender: capas de primer término con fondo transparente. python paisajes.py observatorio|cupula|colina [--alto 1920] [--m 48]"""
import sys,os,math,json,argparse,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','la-nada-video','src'));from comun import *
RR=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/recursos'
a=argparse.ArgumentParser();a.add_argument('que');a.add_argument('--alto',type=int,default=1920);a.add_argument('--m',type=int,default=48);a.add_argument('--sal',default=RR);a.add_argument('--n',default='0/1');a=a.parse_args()
def monte(f,x0,x1,y0,y1,nx,ny,mat):
    x=np.linspace(x0,x1,nx);y=np.linspace(y0,y1,ny);X,Y=np.meshgrid(x,y,indexing='ij');Z=f(X,Y);v=np.c_[X.ravel(),Y.ravel(),Z.ravel()];i,j=np.meshgrid(np.arange(nx-1),np.arange(ny-1),indexing='ij');k=(i*ny+j).ravel();return obj('monte',v,np.c_[k,k+ny,k+ny+1,k+1],mat)
def fbm(X,Y,sem,oct=7,f0=.05,cresta=False):
    g=np.random.default_rng(sem);o=np.zeros_like(X);am=1.;f=f0
    for _ in range(oct):
        s=0
        for _ in range(5): an=g.uniform(0,6.28);s=s+np.sin((X*math.cos(an)+Y*math.sin(an))*f*6.28*g.uniform(.7,1.4)+g.uniform(0,6.28))
        s/=2.6;o+=am*(1-2*np.abs(s) if cresta else s);am*=.48;f*=2.03
    return o
def ajusta():
    s=C.scene;r=s.render;r.engine='CYCLES';c=s.cycles;c.samples=a.m;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_quality='HIGH';c.max_bounces=4;c.seed=3;c.sample_clamp_indirect=3.;r.film_transparent=True;r.resolution_y=a.alto;r.resolution_x=a.alto*9//16;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.color_depth='16';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';return s
def guarda(n): C.scene.render.filepath=f'{a.sal}/{n}.png';bpy.ops.render.render(write_still=True);print('>>',n,flush=True)
if a.que in('observatorio','cupula'):
    limpia();mundo('#22304a',.28);ro=pbr('roca','#4a4a50',.95,grano=.8,esc=7.,bump=1.);nie=pbr('nieve','#aab6c8',.9,grano=.15,esc=3,bump=.5)
    def f(X,Y):
        d=np.hypot(X*.8,(Y-0)*1.0);c=9.2*np.exp(-(d/13)**2)+4.*np.exp(-(d/34)**2);z=c+fbm(X,Y,3,11,.07,True)*1.35*np.clip(d/7,.02,1.4)-2.;return np.where(d<4.2,z*(1-np.clip((4.2-d)/1.6,0,1))+11.0*np.clip((4.2-d)/1.6,0,1),z)
    monte(f,-34,34,-30,44,640,660,ro);Z0=11.0
    bl=pbr('blanco','#d8dade',.45,capa=.2);os_=pbr('oscuro','#15181f',.5);me=pbr('metal','#8f959e',.35,.8);luz=luz_mat('calida','#ffb566',6.,muestra=False)
    torno('tambor',redondea([(2.05,0),(2.05,1.5),(2.18,1.5),(2.18,1.66),(1.98,1.66)],.03),bl,(0,0,Z0),96);torno('piso',[(1e-3,.02),(2.6,.02),(2.6,-.6)],os_,(0,0,Z0),72)
    for i in range(24): q=i*math.pi/12;caja('ner',(2.06*math.cos(q),2.06*math.sin(q),Z0+.75),(.03,.05,1.5),me,.005,q)
    # casa anexa con ventana y puerta encendidas
    caja('casa',(3.1,-.35,Z0+.45),(1.7,1.3,1.3),bl,.03);caja('tejado',(3.1,-.35,Z0+1.14),(1.86,1.46,.09),me,.02);caja('ven',(3.35,-1.008,Z0+.62),(.46,.02,.34),luz,.004);caja('ven2',(2.72,-1.008,Z0+.5),(.26,.02,.62),luz,.004);punto((3.2,-1.7,Z0+.5),32,'#ffab5e',.12)
    for i in range(1,9): x=3.3+i*.55;y=-1.5-i*.95;z=float(f(np.array([x]),np.array([y]))[0]);bola('b',(x,y,z+.16),.045,luz,12);punto((x,y,z+.3),2.2,'#ffab5e',.04)
    # cúpula con ranura de verdad: dos hojas que se separan
    RD=2.02;n1,n2=72,40;hojas=[]
    def casco(q0,q1,mat,rad,nm):
        th=np.linspace(q0,q1,n1);ph=np.linspace(0,math.pi/2,n2);v=[(rad*math.cos(p)*math.cos(t),rad*math.cos(p)*math.sin(t),rad*math.sin(p)) for t in th for p in ph];return obj(nm,v,[(i*n2+j,(i+1)*n2+j,(i+1)*n2+j+1,i*n2+j+1) for i in range(n1-1) for j in range(n2-1)],mat,True,(0,0,Z0+1.66))
    # la ranura corre a lo largo de y=cte: se recorta por |x|<w en la mitad que mira a cámara
    w=.42;N=150;g_=np.linspace(-1,1,2*N+1);V=[];F=[]
    u=np.linspace(0,2*math.pi,241);ph=np.linspace(0,math.pi/2,91);X=np.array([[RD*math.cos(p)*math.cos(t),RD*math.cos(p)*math.sin(t),RD*math.sin(p)] for t in u for p in ph]);k=0;rj=[]
    for i in range(240):
        for j in range(90):
            q=(i*91+j,(i+1)*91+j,(i+1)*91+j+1,i*91+j+1);c_=X[list(q)].mean(0);rj.append((q,abs(c_[0])<w and c_[1]<.25 and c_[2]>.12))
    cu=obj('cupula',X,[q for q,h in rj if not h],bl,True,(0,0,Z0+1.66));so=cu.modifiers.new('s','SOLIDIFY');so.thickness=.05
    for s in(-1,1):
        q=np.linspace(math.radians(4),math.radians(97),40);pt=[(s*w,-math.sqrt(RD*RD-w*w)*math.cos(p)*1.005,math.sqrt(RD*RD-w*w)*math.sin(p)*1.005+Z0+1.66) for p in q];tubo('riel',pt,.032,me)
        xs=np.linspace(0,w+.02,9)*s;v=[(x,-math.sqrt((RD+.045)**2-x*x)*math.cos(p),math.sqrt((RD+.045)**2-x*x)*math.sin(p)) for x in xs for p in q];h=obj('hoja',v,[(i*40+j,(i+1)*40+j,(i+1)*40+j+1,i*40+j+1) for i in range(8) for j in range(39)],bl,True,(0,0,Z0+1.66));z=h.modifiers.new('s','SOLIDIFY');z.thickness=.03;hojas.append((h,s))
    # telescopio e interior encendido
    tramo('tubo',(0,.45,Z0+1.55),(0,-1.30,Z0+3.12),[(1e-3,0),(.30,0),(.30,.16),(.26,.18),(.26,.8),(.31,.82),(.31,1.),(.27,1.),(.25,.9),(1e-3,.9)],me,48);pI=punto((0,.55,Z0+2.4),0,'#ff9f57',.3);pI.visible_glossy=False
    foco((-26,-16,34),(0,0,Z0),7600,'#b9caee',3.);foco((18,28,20),(0,0,Z0+1),15000,'#93aefa',5.)
    camara((-6.4,-25.5,Z0+.2),(.35,0,Z0+4.6),43,.42);s=ajusta()
    def abre(k):
        for h,sg in hojas: h.rotation_euler=(0,sg*math.radians(27)*k,0) if 0 else (0,0,0);h.location.x=sg*(w+.03)*k;h.scale=(1,1+.02*k,1+.02*k)
        pI.data.energy=5+150*k
    from bpy_extras.object_utils import world_to_camera_view as wc
    if a.que=='observatorio': abre(0);guarda('observatorio')
    else:
        C.view_layer.update();p=[wc(s,s.camera,Vector(v)) for v in((-2.9,0,Z0+1.2),(2.9,0,Z0+1.2),(0,0,Z0+4.1))];x0,x1=p[0].x-.02,p[1].x+.02;y0,y1=p[0].y-.005,p[2].y+.012;W_,H_=s.render.resolution_x,s.render.resolution_y;x0,x1=math.floor(x0*W_)/W_,math.ceil(x1*W_)/W_;y0,y1=math.floor(y0*H_)/H_,math.ceil(y1*H_)/H_
        s.render.use_border=True;s.render.use_crop_to_border=True;s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=x0,x1,y0,y1;json.dump([(x0+x1)*540,1920-(y0+y1)*960,(x1-x0)*1080],open(a.sal+'/cupula.json','w'));i0,n0=map(int,a.n.split('/'))
        for i in range(16)[i0::n0]: q=i/15;abre(q);guarda(f'cupula_{i:02d}')
else:
    limpia();mundo('#22345a',.75);ti=pbr('tierra','#2c3a2c',.95,grano=.5,esc=5,bump=.5)
    f=lambda X,Y:1.9*np.exp(-((X-.6)/9.)**2-((Y)/6.)**2)+.10*fbm(X,Y,5,5,.12)
    monte(f,-16,16,-9,22,260,240,ti);g=np.random.default_rng(3);h0=lambda x,y:float(f(np.array([x]),np.array([y]))[0])
    # hierba
    n=26000;x=g.uniform(-6.5,6.5,n);y=-7+g.random(n)**.8*9.5;z=f(x,y);h=g.uniform(.07,.22,n)*(1+.5*(g.random(n)<.05));an=g.uniform(0,6.28,n);le=g.normal(.05,.05,n);w=.007;dx,dy=np.cos(an)*w,np.sin(an)*w;V=np.zeros((n*5,3));lx=le+.02
    for i,(px,py,pz) in enumerate(((-dx,-dy,-.01*np.ones(n)),(dx,dy,-.01*np.ones(n)),(dx*.7+lx*.35,dy*.7,h*.55),(-dx*.7+lx*.35,-dy*.7,h*.55),(lx,0*dy,h))): V[i::5]=np.c_[x+px,y+py,z+pz]
    k=np.arange(n)*5;F=[(q,q+1,q+2,q+3) for q in k]+[(q+3,q+2,q+4) for q in k];obj('hierba',V,F,pbr('hierba','#4c6a44',.7,grano=.4,esc=1.5),False)
    # persona de espaldas, de pie, piernas rectas, mirando arriba
    px,py=-.25,-.6;pz=h0(px,py);ch=pbr('chaqueta','#a8432f',.85,grano=.15,esc=40,tela=.4);pa=pbr('pantalon','#232a38',.9,grano=.15,esc=40);pi=pbr('piel','#b98262',.6);ne=pbr('bota','#1a1512',.7);go=pbr('gorro','#d9a441',.95,grano=.25,esc=60,bump=.4)
    Vv=lambda x,y,z:(px+x,py+y,pz+z)
    for s_ in(-1,1):
        tramo('pierna',Vv(.085*s_,0,.86),Vv(.105*s_,.0,.10),[(1e-3,0),(.085,.02),(.088,.2),(.068,.55),(.060,.95),(.066,1.),(1e-3,1.)],pa,28);tramo('bota',Vv(.108*s_,.045,.055),Vv(.118*s_,-.0+.17,.045),[(1e-3,0),(.052,.05),(.055,.4),(.045,.85),(1e-3,1)],ne,24);bola('tal',Vv(.106*s_,.02,.07),.062,ne,20)
        tramo('brazo',Vv(.178*s_,0,1.415),Vv(.225*s_,.02,1.14),[(1e-3,0),(.060,.02),(.066,.25),(.058,.8),(.054,1.),(1e-3,1.)],ch,32);bola('hombro',Vv(.172*s_,-.002,1.408),.073,ch,28,(1,.95,.95));bola('codo',Vv(.225*s_,.02,1.14),.055,ch,24);tramo('ante',Vv(.225*s_,.02,1.14),Vv(.150*s_,.13,.96),[(1e-3,0),(.054,.02),(.050,.6),(.046,1.),(1e-3,1.)],ch,28)
    h_=np.array([0,.02,.10,.25,.42,.60,.75,.86,.94,1.]);r_=np.array([.150,.165,.172,.168,.166,.176,.184,.170,.120,.055]);q=np.linspace(0,1,60);rr=np.interp(q,h_,r_);rr=np.convolve(np.pad(rr,4,'edge'),np.hanning(9)/np.hanning(9).sum(),'valid')
    o=tramo('torso',Vv(0,0,.80),Vv(0,-.01,1.515),[(1e-3,0)]+[(float(a_),float(b_)) for a_,b_ in zip(rr,q)]+[(1e-3,1.)],ch,56);o.scale=(1.06,.74,1);tubo('cinta',[Vv(.178*math.cos(q),.128*math.sin(q),.835) for q in np.linspace(0,6.28,40)[:-1]],.012,ch,True);tubo('capucha',[Vv(.092*math.cos(q),-.05+.062*math.sin(q),1.50-.035*math.cos(q-1.57)) for q in np.linspace(0,6.28,40)[:-1]],.042,ch,True)
    tramo('cuello',Vv(0,0,1.46),Vv(0,-.015,1.57),[(.055,0),(.052,1)],pi,20);bola('cabeza',Vv(0,-.02,1.655),.105,pi,36,(.92,1.02,1.12));bola('gorro',Vv(0,-.045,1.695),.116,go,36,(.96,1.02,.98));tubo('vuelta',[Vv(.112*math.cos(q),-.03+.118*math.sin(q),1.665+.035*math.sin(q)) for q in np.linspace(0,6.28,40)[:-1]],.021,go,True);bola('pompon',Vv(0,-.09,1.805),.036,go,18)
    # tienda de campaña encendida
    tx,ty=1.42,.3;tz=h0(tx,ty)-.06;te=pbr('lona','#e0933f',.8,emi=.32);nu,nv=40,30;caida=lambda s,v:.07*math.sin(math.pi*s)*(.4+.6*math.sin(math.pi*v))
    for lado in(-1,1):                                          # dos aguas con la lona algo vencida
        V=[(lado*(.78*(1-s)+.0*s)-lado*caida(s,v),-.62-.10*s+(1.36+.16*s)*v,1.08*s-.05*math.sin(math.pi*v)*s) for s in np.linspace(0,1,nu) for v in np.linspace(0,1,nv)];F=[(i*nv+j,(i+1)*nv+j,(i+1)*nv+j+1,i*nv+j+1) for i in range(nu-1) for j in range(nv-1)];o=obj('lona',V,F,te,True,(tx,ty,tz));o.rotation_euler[2]=.42
    c_,s_=math.cos(.42),math.sin(.42);W=lambda x,y,z:(tx+x*c_-y*s_,ty+x*s_+y*c_,tz+z);os2=pbr('ribete','#5e3318',.8);cal=luz_mat('dentro','#ffb060',2.2,muestra=False)
    o=obj('puerta1',[(-.76,-.60,0),(-.16,-.60,0),(-.02,-.70,1.05)],[(0,1,2)],te,False,(tx,ty,tz));o.rotation_euler[2]=.42;o=obj('puerta2',[(.76,-.60,0),(.16,-.60,0),(.02,-.70,1.05)],[(0,2,1)],te,False,(tx,ty,tz));o.rotation_euler[2]=.42;o=obj('hueco',[(-.17,-.585,0),(.17,-.585,0),(0,-.68,1.03)],[(0,1,2)],cal,False,(tx,ty,tz));o.rotation_euler[2]=.42
    for q in([(-.78,-.62,0),(0,-.72,1.085),(.78,-.62,0)],[(0,-.72,1.085),(0,.80,1.08)],[(-.16,-.61,0),(-.01,-.71,1.05)],[(.16,-.61,0),(.01,-.71,1.05)]): tubo('rib',[W(*v) for v in q],.011,os2)
    for a_,b_ in(((0,-.72,1.08),(.0,-1.5,.06)),): tubo('viento',[W(*a_),W(*b_)],.004,pbr('cuerda','#b9b2a0',.8))
    punto(W(0,-1.0,.35),9,'#ffac5c',.12)
    for q in((.0,-.62),(0,.72)): pass
    foco((-7,9,6),(0,0,2),2600,'#8fb0ff',2.5);foco((5,8,7),(0,0,2),700,'#8fb0ff',2.);foco((-5,-9,7),(0,-2,1),420,'#8fa6e0',4.)
    camara((.35,-9.2,1.55),(.42,0,3.55),46,.38);ajusta();guarda('colina')
