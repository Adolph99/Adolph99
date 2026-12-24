"""python3 escenas.py <escena> <f0> <f1> <fps> [ancho] [paso]   -> f/<escena>/00000.jpg"""
import sys;sys.path.insert(0,'/tmp/claude-0/s/839712052441/scratchpad')
from lib3d import *
from scipy import ndimage as nd
from detalle import terreno_fino,bosque
FINO=float(os.environ.get('FINO','1'))
rng=np.random.default_rng(7)
def ruido(h,w,esc,sem=0,oct=4):
    r=np.random.default_rng(sem);o=np.zeros((h,w),np.float32);a=1
    for k in range(oct):
        s=max(esc/2**k,1);n=nd.zoom(r.standard_normal((int(h/s)+4,int(w/s)+4)),s,order=3)[:h,:w];o+=a*n;a*=.5
    return o
def setz(o,z,px=None):
    me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get("co",co);co[2::3]=(z*.001).ravel();me.vertices.foreach_set("co",co);me.update()
def objeto(nombre,v,f,m):
    me=bpy.data.meshes.new(nombre);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(o);me.materials.append(m);return o
def tubo(nombre,pts,r,m):
    c=bpy.data.curves.new(nombre,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new(nombre,c);bpy.context.collection.objects.link(o);c.materials.append(m);return o
def esfera(nombre,p,r,m,sub=2):
    import bmesh
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=sub,radius=r);me=bpy.data.meshes.new(nombre);b.to_mesh(me);b.free();me.shade_smooth();o=bpy.data.objects.new(nombre,me);o.location=p;bpy.context.collection.objects.link(o);me.materials.append(m);return o
def mat_hielo(estria=(1,1,1),nb=True,esc=5,grieta='x'):
    m=bpy.data.materials.new("hielo");n,l=nodos(m);b=n["Principled BSDF"];b.inputs["Roughness"].default_value=.38
    g=n.new("ShaderNodeNewGeometry");mp=n.new("ShaderNodeMapping");mp.name="flujo";mp.inputs["Scale"].default_value=estria;l.new(g.outputs["Position"],mp.inputs[0])
    ns=n.new("ShaderNodeTexNoise");ns.inputs["Scale"].default_value=esc;ns.inputs["Detail"].default_value=10;ns.inputs["Roughness"].default_value=.6;l.new(mp.outputs[0],ns.inputs["Vector"])
    gx=n.new("ShaderNodeMapping");gx.inputs["Scale"].default_value=(.32,1.5,.6) if grieta=='x' else (1.5,.32,.6);l.new(mp.outputs[0],gx.inputs[0])
    vo=n.new("ShaderNodeTexNoise");vo.inputs["Scale"].default_value=esc*.75;vo.inputs["Detail"].default_value=2.5;vo.inputs["Distortion"].default_value=.5;l.new(gx.outputs[0],vo.inputs["Vector"])
    di=n.new("ShaderNodeMath");di.operation='SUBTRACT';di.inputs[1].default_value=.5;l.new(vo.outputs[0],di.inputs[0]);ab=n.new("ShaderNodeMath");ab.operation='ABSOLUTE';l.new(di.outputs[0],ab.inputs[0])
    gr=n.new("ShaderNodeMapRange");gr.inputs["From Max"].default_value=.016;gr.inputs["To Min"].default_value=.12;l.new(ab.outputs[0],gr.inputs[0])
    cr=n.new("ShaderNodeValToRGB");e=cr.color_ramp.elements;e[0].position=.34;e[0].color=(.30,.55,.70,1);e[1].position=.55;e[1].color=(.80,.87,.92,1);l.new(ns.outputs[0],cr.inputs[0])
    ni=foto(n,l,S+"/tx/nieve.jpg",1.1,mp.outputs[0]);az=rgbmix(n,l,gr.outputs[0],(.055,.27,.44,1),rgbmix(n,l,.75,cr.outputs[0],ni.outputs[0],"OVERLAY"))
    sx=n.new("ShaderNodeSeparateXYZ");l.new(g.outputs["True Normal"],sx.inputs[0]);la=n.new("ShaderNodeMapRange");la.inputs["From Min"].default_value=.5;la.inputs["From Max"].default_value=.15;la.inputs["To Max"].default_value=.95;l.new(sx.outputs["Z"],la.inputs[0])
    mxg=n.new("ShaderNodeMath");mxg.operation="MAXIMUM";l.new(gr.outputs[0],mxg.inputs[0]);l.new(la.outputs[0],mxg.inputs[1])
    pz=n.new("ShaderNodeMapping");pz.inputs["Scale"].default_value=(.35,.35,5);l.new(mp.outputs[0],pz.inputs[0]);ba=n.new("ShaderNodeTexNoise");ba.inputs["Scale"].default_value=1.7;ba.inputs["Detail"].default_value=6;l.new(pz.outputs[0],ba.inputs["Vector"])
    cb=n.new("ShaderNodeValToRGB");e=cb.color_ramp.elements;e[0].position=.35;e[0].color=(.06,.28,.44,1);e[1].position=.68;e[1].color=(.50,.76,.86,1);l.new(ba.outputs[0],cb.inputs[0])
    l.new(rgbmix(n,l,la.outputs[0],az,cb.outputs[0]),b.inputs["Base Color"])
    ml=n.new("ShaderNodeMath");ml.operation='MULTIPLY_ADD';ml.inputs[1].default_value=.8;l.new(mxg.outputs[0],ml.inputs[0]);l.new(ns.outputs[0],ml.inputs[2])
    bp=n.new("ShaderNodeBump");bp.inputs["Strength"].default_value=.75;bp.inputs["Distance"].default_value=.05;l.new(ml.outputs[0],bp.inputs["Height"]);l.new(bp.outputs[0],b.inputs["Normal"])
    if nb: niebla(m)
    return m
def anillo(fin=369,mar=-45,baja=0,p=2):
    """terreno real alrededor del modelo (100 m); hueco donde esta el detallado: x 0..45, y 0..-fin/10"""
    z=np.load(S+"/geix_z.npy");z=np.where(z<0,mar,z)-baja;z[454:450+fin-4,454:896]=-600;z=z[::p,::p];m=mat_terreno(S+"/geix_tex.png",ext=(-45,-77,135,122),bump=False);malla("anillo",z,-45,45,.1*p,m);return m
def geiranger(z="z.npy",cerca=(1500,2900,600,2600),agua=True,cielo_kw={},paso=2,arb=None,radio=1.6,k=2,maxn=600000):
    """arb: puntos (x,y) km del recorrido junto a los que se plantan arboles"""
    Z=np.load(S+"/"+z);M=np.load(S+"/mar.npy");r0,r1,c0,c1=cerca;m=mat_terreno(S+"/tex_h.png",ao=S+"/ao_h.png");L=Z[::4,::4].copy();L-=14
    malla("lejos",L,0,0,.04,m);_,co,s_=terreno_fino("cerca",Z,M if agua else M&False,r0,r1,c0,c1,k,m)
    if arb is not None: bosque(co,s_,r0,c0,k,arb,radio,maxn=maxn)
    w=mat_agua() if agua else None
    if agua: plano("mar",22,-18,900,900,0,w)
    anillo(mar=-45 if agua else -260)
    for mm in [q for q in bpy.data.materials if q.use_nodes]:   # aire mas limpio en planos cercanos
        for q in mm.node_tree.nodes:
            if q.type=='MAP_RANGE' and q.interpolation_type=='SMOOTHERSTEP': q.inputs["From Min"].default_value=1.2;q.inputs["From Max"].default_value=62
    cielo(**cielo_kw);return Z,w
class Libre:
    """evita que la camara roce el terreno: sube z sobre el maximo local suavizado"""
    def __init__(s,Z): s.M=nd.gaussian_filter(nd.maximum_filter(np.maximum(Z[::4,::4],0),13),3)*.001
    def __call__(s,p,h=.14):
        z=nd.map_coordinates(s.M,[[-p[1]*25],[p[0]*25]],order=1,mode='nearest')[0];p=Vector(p);k=.05;d=(z+h)-p.z;p.z+=k*math.log1p(math.exp(min(d/k,60)));return p
def olas(w,t):
    """deriva del oleaje moviendo el plano (no el material: tocarlo obliga a recalcular toda la escena)"""
    return   # a esta altura no se aprecia y multiplica por 5 el tiempo
    for o in bpy.data.objects:
        if o.type=='MESH' and len(o.data.vertices)==4 and o.data.materials[0]==w:
            if "x0" not in o: o["x0"],o["y0"]=o.location.x,o.location.y
            o.location.x=o["x0"]+t*.006;o.location.y=o["y0"]+t*.004
def tray(P,u):
    """catmull-rom por puntos (x,y,z)"""
    P=[Vector(p) for p in P];P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];n=len(P)-3;s=min(max(u,0),.99999)*n;i=int(s);t=s-i;a,b,c,d=P[i:i+4]
    return .5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
def lineal(u,e=.12):
    """velocidad constante con arranque y freno suaves"""
    v=1/(1-e);return v*u*u/(2*e) if u<e else 1-v*(1-u)**2/(2*e) if u>1-e else v*(u-e/2)

# ------------------------------------------------ bloques didacticos
def foto(n,l,ruta,esc,vec,caja=.25,color=True):
    t=n.new("ShaderNodeTexImage");t.image=bpy.data.images.load(ruta,check_existing=True);t.projection='BOX';t.projection_blend=caja
    if not color: t.image.colorspace_settings.name='Non-Color'
    m=n.new("ShaderNodeMapping");m.inputs["Scale"].default_value=esc if isinstance(esc,tuple) else (esc,)*3;l.new(vec,m.inputs[0]);l.new(m.outputs[0],t.inputs[0]);return t
def rgbmix(n,l,f,a,b,modo='MIX'):
    m=n.new("ShaderNodeMix");m.data_type='RGBA';m.blend_type=modo;e=[i for i in m.inputs if i.type=='RGBA']
    if hasattr(f,'node'): l.new(f,m.inputs[0])
    else: m.inputs[0].default_value=f
    for q,v in ((e[0],a),(e[1],b)):
        if hasattr(v,'node'): l.new(v,q)
        else: q.default_value=v
    return [o for o in m.outputs if o.type=='RGBA'][0]
def mat_bloque(pasto=True):
    """roca y hierba fotograficas en proyeccion triple, estratos, oclusion ambiental en grietas"""
    m=bpy.data.materials.new("bloque");n,l=nodos(m);b=n["Principled BSDF"];b.inputs["Roughness"].default_value=.92;b.inputs["Specular IOR Level"].default_value=.2
    g=n.new("ShaderNodeNewGeometry");P=g.outputs["Position"];sx=n.new("ShaderNodeSeparateXYZ");l.new(g.outputs["Normal"],sx.inputs[0])
    ns=n.new("ShaderNodeTexNoise");ns.inputs["Scale"].default_value=2.2;ns.inputs["Detail"].default_value=8;l.new(P,ns.inputs["Vector"])
    ro=foto(n,l,S+"/tx/roca.jpg",.62,P);ro2=foto(n,l,S+"/tx/roca.jpg",.17,P);pa=foto(n,l,S+"/tx/pasto.jpg",1.5,P)
    roca=rgbmix(n,l,.55,ro.outputs[0],ro2.outputs[0],'OVERLAY')
    mp=n.new("ShaderNodeMapping");mp.inputs["Scale"].default_value=(.10,.10,3.4);l.new(P,mp.inputs[0]);es=n.new("ShaderNodeTexNoise");es.inputs["Scale"].default_value=2.4;es.inputs["Detail"].default_value=6;l.new(mp.outputs[0],es.inputs["Vector"])
    ce=n.new("ShaderNodeValToRGB");e=ce.color_ramp.elements;e[0].position=.34;e[0].color=(.42,.36,.32,1);e[1].position=.60;e[1].color=(1.75,1.58,1.38,1);l.new(es.outputs[0],ce.inputs[0])
    roca=rgbmix(n,l,.8,roca,ce.outputs[0],'MULTIPLY')
    cv=n.new("ShaderNodeValToRGB");e=cv.color_ramp.elements;e[0].position=.36;e[0].color=(.17,.36,.12,1);e[1].position=.66;e[1].color=(.46,.50,.24,1);l.new(ns.outputs[0],cv.inputs[0])
    verde=rgbmix(n,l,.85,pa.outputs[0],cv.outputs[0],'MULTIPLY')
    su=n.new("ShaderNodeMath");su.operation='MULTIPLY_ADD';su.inputs[1].default_value=.35;l.new(ns.outputs[0],su.inputs[0]);l.new(sx.outputs["Z"],su.inputs[2])
    mr=n.new("ShaderNodeMapRange");mr.inputs["From Min"].default_value=.90;mr.inputs["From Max"].default_value=1.03;l.new(su.outputs[0],mr.inputs[0])
    col=rgbmix(n,l,mr.outputs[0],roca,verde) if pasto else roca
    ao=n.new("ShaderNodeAmbientOcclusion");ao.samples=4;ao.inputs["Distance"].default_value=.45;gm=n.new("ShaderNodeMath");gm.operation='POWER';gm.inputs[1].default_value=1.3;l.new(ao.outputs["AO"],gm.inputs[0])
    vv=n.new("ShaderNodeVectorMath");vv.operation='SCALE';l.new(col,vv.inputs[0]);l.new(gm.outputs[0],vv.inputs["Scale"]);l.new(vv.outputs[0],b.inputs["Base Color"])
    bw=n.new("ShaderNodeRGBToBW");l.new(ro.outputs[0],bw.inputs[0]);bp=n.new("ShaderNodeBump");bp.inputs["Strength"].default_value=.85;bp.inputs["Distance"].default_value=.045;l.new(bw.outputs[0],bp.inputs["Height"]);l.new(bp.outputs[0],b.inputs["Normal"]);return m
class Bloque:
    """solido con tapa zt(y,x) y base zb: la cara frontal (y minima) es el corte"""
    def __init__(s,nombre,xs,ys,m,relieve=0):
        s.h,s.w=len(ys),len(xs);h,w=s.h,s.w;X,Y=np.meshgrid(xs,ys);i=np.arange(h*w).reshape(h,w);k=h*w
        s.bord=[i[0,:],i[-1,::-1],i[::-1,0],i[:,-1]]
        F=[np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)];V=[np.stack([X.ravel(),Y.ravel()],1)];s.par=[]
        s.K=K=46 if relieve else 2;s.rel=relieve;s.des=[]
        for q,(b,nr) in enumerate(zip(s.bord,((0,-1),(0,1),(-1,0),(1,0)))):
            n=len(b);xy=np.stack([X.ravel()[b],Y.ravel()[b]],1);V+=[xy]*K;i0=np.arange(n)+k
            for j in range(K-1): a=i0+j*n;c=a+n;F.append(np.stack([c[:-1],c[1:],a[1:],a[:-1]],-1))
            s.par.append((k,n,b,xy,nr));k+=K*n
        if relieve:   # estratos: escalones horizontales + bloques + grano, fijos en el espacio
            r=np.random.default_rng(12);H_=700;W_=900;est=np.repeat(r.uniform(0,1,60),12)[:H_];est=nd.gaussian_filter1d(est,1.3)[:,None];q1=ruido(H_,W_,60,21,5);q2=ruido(H_,W_,14,22,3);q3=np.abs(ruido(H_,W_,110,23,3))
            s.tab=np.clip(.55*est+.16*q1+.07*q2-.20*np.exp(-(q3/.10)**2)+.12,0,1.2)*relieve
        s.xy=np.concatenate(V).astype(np.float32);f=np.concatenate(F);me=bpy.data.meshes.new(nombre);me.vertices.add(k);me.loops.add(f.size);me.loops.foreach_set("vertex_index",f.ravel().astype(np.int32));me.polygons.add(len(f));me.polygons.foreach_set("loop_start",np.arange(0,f.size,4,dtype=np.int32));me.update(calc_edges=True)
        sm=np.zeros(len(f),bool);sm[:(h-1)*(w-1)]=True;sm[(h-1)*(w-1):]=bool(relieve);me.polygons.foreach_set("use_smooth",sm)
        s.o=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(s.o);me.materials.append(m);s.me=me
    def pon(s,zt,zb):
        zb=np.broadcast_to(np.asarray(zb,np.float32),zt.shape);z=[zt.ravel()];
        xy=s.xy
        if s.rel: xy=s.xy.copy()
        for k,n,b,p,nr in s.par:
            t,q=zt.ravel()[b],zb.ravel()[b]
            for j in range(s.K):
                f=j/(s.K-1);zz=t+(q-t)*f;z.append(zz)
                if s.rel:
                    D=lambda q_,m_,z_,t_:nd.map_coordinates(s.tab,[np.clip((z_+4)*85,0,699),((q_[:,0]*abs(m_[1])+q_[:,1]*abs(m_[0]))*75+300)%899],order=1)*np.clip((t_-z_)/.10,0,1)
                    r_=p+D(p,nr,zz,t)[:,None]*np.array(nr)
                    for e in (0,-1):   # esquina comun a las dos paredes
                        ot=(0,0)
                        if nr[0]==0: ot=(1,0) if p[e,0]>s.xy[:,0].mean() else (-1,0)
                        else: ot=(0,1) if p[e,1]>s.xy[:,1].mean() else (0,-1)
                        ee=slice(e,None) if e else slice(0,1);r_[ee]+=D(p[ee],ot,zz[ee],t[ee])[:,None]*np.array(ot)
                    xy[k+j*n:k+j*n+n]=r_
        co=np.concatenate([xy,np.concatenate(z)[:,None]],1).astype(np.float32);s.me.vertices.foreach_set("co",co.ravel());s.me.update()
def piso(z,fondo,cx=0,cy=2):
    m=bpy.data.materials.new("piso");n,l=nodos(m);b=n["Principled BSDF"];b.inputs["Base Color"].default_value=(.045,.070,.095,1);b.inputs["Roughness"].default_value=.42;b.inputs["Specular IOR Level"].default_value=.35;o=n["Material Output"]
    g=n.new("ShaderNodeNewGeometry");d=n.new("ShaderNodeVectorMath");d.operation='DISTANCE';d.inputs[1].default_value=(cx,cy,z);l.new(g.outputs["Position"],d.inputs[0]);mr=n.new("ShaderNodeMapRange");mr.interpolation_type='SMOOTHERSTEP';mr.inputs["From Min"].default_value=4;mr.inputs["From Max"].default_value=15;l.new(d.outputs["Value"],mr.inputs[0])
    e=n.new("ShaderNodeEmission");e.inputs[0].default_value=(*fondo,1);mx=n.new("ShaderNodeMixShader");l.new(mr.outputs[0],mx.inputs[0]);l.new(b.outputs[0],mx.inputs[1]);l.new(e.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o.inputs[0]);plano("piso",cx,cy,400,400,z,m)
def estudio(fondo=(.030,.052,.075),suelo=None,cx=0):
    if suelo is not None: piso(suelo,fondo,cx)
    w=bpy.data.worlds.new("w");bpy.context.scene.world=w;n,l=nodos(w);bg=n.get("Background") or n.new("ShaderNodeBackground");ou=n.get("World Output") or n.new("ShaderNodeOutputWorld");l.new(bg.outputs[0],ou.inputs[0])
    lp=n.new("ShaderNodeLightPath");l.new(rgbmix(n,l,lp.outputs["Is Camera Ray"],(.36,.48,.62,1),(*fondo,1)),bg.inputs[0]);bg.inputs[1].default_value=.62
    for d,e,c,an in (((-.62,-.55,.62),4.9,(1,.90,.76),2.6),((.9,.35,.35),2.0,(.55,.78,1),9)):
        s=bpy.data.lights.new("sol",'SUN');s.energy=e;s.angle=math.radians(an);s.color=c;o=bpy.data.objects.new("sol",s);bpy.context.collection.objects.link(o);o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
def mat_mar_corte(col=(.03,.22,.30),alfa=.80):
    m=mat("marcorte",col,.12,0,alfa);return m

def crestas(h,w,esc,sem):
    r=np.zeros((h,w),np.float32);a=1
    for k in range(5): q=ruido(h,w,max(esc/2**k,2),sem+k*31,1);r+=a*(1-np.minimum(np.abs(q)*1.3,1.6));a*=.52
    return r-r.mean()
ESC={}
def esc(dur):
    def d(f): ESC[f.__name__]=(f,dur);return f
    return d
# cada escena prepara y devuelve cuadro(u,t): u 0..1, t segundos
@esc(9)
def noruega():
    z=np.load(S+"/nor_z.npy");m=mat_terreno(S+"/nor_texm.png",ext=(0,-160,120,160),bump=False)
    malla("nor",z*.42,0,0,.08,m);w=mat_agua((.008,.035,.055),3,.03);plano("mar",60,-80,900,900,0,w);cielo(34,300,5.5,.9);cam=camara(30)
    for mm in (m,w):
        for n in mm.node_tree.nodes:
            if n.type=='MAP_RANGE' and n.interpolation_type=='SMOOTHERSTEP': n.inputs["From Min"].default_value=60;n.inputs["From Max"].default_value=900
    g=Vector((54.95,-106.12,0))   # Geiranger en el mapa: (E+150000)/10000, (N-7950000)/10000
    def f(u,t):
        k=suave(u);h=84*(21/84)**k;o=Vector((58,-103,0)).lerp(g,min(1,k*1.25));mira(cam,o+Vector((0,-h*(.12+.55*k),h)),o)
    return f
@esc(14)
def vuelo():
    Z,w=geiranger(cielo_kw=dict(elev=34,az=205),cerca=(1850,2650,560,2350),k=2,arb=[(6.6+i*.45,-20.3-2.2*math.sin(i*.12)) for i in range(34)],radio=2.0);cam=camara(23);lb=Libre(Z);dd=nd.distance_transform_edt(np.load(S+'/mar.npy')[::2,::2])
    E_=[(6.6,-20.3),(8.7,-21.4),(10.8,-23.0),(12.6,-23.9),(14.7,-23.2),(16.2,-22.0),(17.4,-21.0),(19.2,-21.1),(20.7,-22.6)]
    def centro(x,y):
        r,c=int(-y*50),int(x*50);v=dd[r-55:r+55,c-55:c+55];i,j=np.unravel_index(np.argmax(v-.10*np.hypot(*np.mgrid[-55:55,-55:55])),v.shape);return ((c-55+j)/50,-(r-55+i)/50)
    E_=[centro(*e) for e in E_]
    P=[(x,y,h) for (x,y),h in zip(E_[:7],(1.5,1.25,1.05,.95,.92,.98,1.1))];Q=[(x,y,h) for (x,y),h in zip(E_[2:],(.05,.10,.16,.22,.25,.25,.20))]
    def f(u,t): k=lineal(u);mira(cam,lb(tray(P,k)),tray(Q,k));olas(w,t)
    return f
@esc(26)
def hielo():
    # malla de hielo de 100 m sobre toda la zona (x -45..90, y 45..-77); la superficie copia suavemente el relieve de debajo
    Z,_=geiranger("z_seco.npy",agua=False,k=1,cerca=(1780,2830,820,2180),cielo_kw=dict(elev=24,az=215));gz=np.load(S+"/geix_z.npy");PX=.15;gz=nd.zoom(gz,.1/PX,order=1);h,wd=gz.shape;PX=(135/(wd-1)+122/(h-1))/2;X,Y=np.meshgrid(np.arange(wd)*PX-45,45-np.arange(h)*PX)
    bed=nd.gaussian_filter(np.maximum(gz,0),4.7);bed=bed-nd.gaussian_filter(bed,40);dom=ruido(h,wd,36,3,5);fi=ruido(h,wd,6,8,4);m=mat_hielo((1,1,.3),esc=3.2);I=malla("hielo",gz*0,-45,45,PX,m);wa=mat_agua((.02,.13,.15));mar=plano("mar",22,-18,900,900,-1,wa);cam=camara(24)
    for q in m.node_tree.nodes:
        if q.type=='MAP_RANGE':
            if abs(q.inputs["From Max"].default_value-.016)<1e-4: q.inputs["To Min"].default_value=.62   # grietas suaves
            if q.interpolation_type=='SMOOTHERSTEP': q.inputs["From Min"].default_value=1.2;q.inputs["From Max"].default_value=62
    def f(u,t):
        if u<.12: v=min(1,u/.12);niv=900+1270*suave(v/.97);k=.02
        else: k=suave((u-.08)/.24);niv=2300-1640*k-150*min(1,max(0,(u-.30)/.2))-960*suave((u-.48)/.24);niv=min(niv,2170)
        g=niv+dom*45+fi*9+bed*.16+(X-20).clip(-20,25)*9*(1-k);setz(I,g);I.hide_render=u>.725
        mar.location.z=1+(-.300+.300*suave((u-.74)/.22) if u>.6 else -.6);olas(wa,t)
        q=suave(u*.96);a=Vector((8.6,-27.6,4.9)).lerp(Vector((10.8,-26.3,2.55)),q);b=Vector((16,-19.5,1.1)).lerp(Vector((15.6,-21.9,.15)),q)
        if u<.12: e=1-lineal(u/.12);a=a+Vector((-1.6,-1.4,.7))*e;b=b+Vector((-.4,.3,0))*e
        mira(cam,a,b)
    return f
@esc(16)
def lija():
    estudio(suelo=-1.26);cam=camara(34);xs=np.linspace(-3,3,640);ys=np.linspace(0,7,700);X,Y=np.meshgrid(xs,ys);r1=crestas(700,640,200,1)*.10+ruido(700,640,22,9,4)*.012;r2=ruido(700,640,150,2,4)
    val=mat_bloque();B=Bloque("roca",xs,ys,val,.09);mi=mat_hielo((1,1,1),False,2.4);H=Bloque("hielo",xs,ys,mi);mr=mat("piedra",(.06,.05,.045),.9)
    P=[(rng.uniform(-1,1),rng.uniform(0,7),rng.uniform(.03,.085)) for _ in range(70)];R=[esfera("p",(0,0,0),r,mr,1) for _,_,r in P]
    for o in R: o.scale=(1,1.3,.8)
    def f(u,t):
        e=suave((u-.2)/.62);cx=.35*np.sin(Y*.9)*(1-.75*e);x=X-cx
        V=np.minimum(1.55,.30+np.abs(x)*.78);U=np.minimum(1.62,-.62+2.25*np.clip(np.abs(x)/1.75,0,1)**3.6);z=(1-e)*V+e*U+r1*(1+np.clip(np.abs(x),0,2)*.8);B.pon(z,-1.25)
        n=suave((u-.05)/.2);niv=(.05+1.32*n)+.05*(1-(x/1.6)**2)+r2*.012;fu=suave((u-.9)/.1);H.pon(np.maximum(niv,z-.02),z-.03);H.o.hide_render=n<.02
        mi.node_tree.nodes["flujo"].inputs["Location"].default_value=(0,t*.16,0)
        for (px,py,r),o in zip(P,R):
            y=(py-t*.28)%7;cc=.35*math.sin(y*.9)*(1-.75*e);w_=(.55*(1-e)+1.35*e)*px;b=(1-e)*(.30+abs(w_)*.78)+e*(-.62+2.25*min(abs(w_)/1.75,1)**3.6);o.location=(cc+w_,y,b+r*1.2);o.hide_render=bool(n<.6 or b+r>niv.max())
        a=math.radians(-24+16*suave(u));d=9.6;mira(cam,(d*math.sin(a),-d*math.cos(a)+1.4,4.6-.6*u),(0,1.7,.05))
    return f
@esc(13)
def sogne_mapa():
    z=np.load(S+"/sog_z.npy");m=mat_terreno(S+"/sog_tex_m.png",ext=(0,-98,184,98),bump=False,ao=S+"/sog_ao_m.png");mf=mat_terreno(S+"/sogx_tex.png",ext=(-90,-143,384,273),bump=False);malla("sogx",np.load(S+"/sogx_z.npy")[::2,::2]*1.35,-90,130,.2,mf);zz=z[:2300:2,::2]*1.35;zz=zz+ruido(*zz.shape,7,33,3)*np.clip(np.hypot(*np.gradient(zz,80)),0,1)*22*(zz>12);malla("sog",zz,0,0,.08,m);ru=np.load(S+"/ruta_sogne.npy");lm=mat("ruta",(1,.40,.03),.5,1.5);RU=tubo("ruta",[Vector((x,y,.12)) for x,y in ru],.16,lm);RU.hide_render=True;w=mat_agua((.008,.05,.07),5,.05);plano("mar",92,-49,700,700,0,w);cielo(36,215,6.3,1.05);cam=camara(26)
    NB=[n for mm in (m,mf,w) for n in mm.node_tree.nodes if n.type=='MAP_RANGE' and n.interpolation_type=='SMOOTHERSTEP']
    P=[(14,-98,34),(38,-98,36),(64,-100,44),(84,-108,60),(93,-121,84)];Q=[(30,-66,0),(52,-65,0),(78,-63,0),(90,-59,0),(92,-54,0)]
    def f(u,t):
        k=lineal(u);mira(cam,tray(P,k),tray(Q,k));olas(w,t);d=(cam.location-tray(Q,k)).length
        for n in NB: n.inputs["From Min"].default_value=d*1.0;n.inputs["From Max"].default_value=d*4.2+90
    return f
def perfil_sogne(x):   # km desde la boca -> profundidad m (forma simplificada: umbral ~150, fondo 1300)
    return np.interp(x,[-25,-8,0,6,16,28,45,80,115,140,165,190,205],[-260,-210,-150,-170,-620,-1090,-1230,-1300,-1240,-1030,-820,-420,0])
@esc(34)
def sogne_corte():
    # x: 1 u = 20 km; z: 1 u = 0.55 km -> vertical exagerada ~36x
    estudio(suelo=-3.06,cx=4);cam=camara(34);xs=np.linspace(-1.25,10.6,1400);ys=np.linspace(0,3.2,380);X,Y=np.meshgrid(xs,ys);km=xs*20;esz=1/.55
    fo=nd.gaussian_filter1d(perfil_sogne(km),20)/1000*esz;r=crestas(380,1400,120,5)*1.25+ruido(380,1400,16,8,3)*.10
    lad=np.interp(km,[-25,-6,10,60,120,212],[-.35,-.12,.55,1.0,1.45,1.75]);k=np.clip((ys-1.05)/1.15,0,1)[:,None];k=k*k*(3-2*k)
    z=fo[None]*(1-k)+(lad[None]*esz*.72)*k+r*(.02+.10*k);z0=np.maximum(z,-.10*(1-k)+z*k*1.0)   # antes: valle de rio
    z0=np.where(z<-.1,-.1*(1-k)+z*k,z);z0=np.maximum(z0,z)
    B=Bloque("roca",xs,ys,mat_bloque(),.10);mi=mat_hielo((1,1,1),False,2.6,'y');H=Bloque("hielo",xs,ys,mi);wm=mat_mar_corte();ya=ys.copy();ya[0]=.012;W=Bloque('mar',xs,ya,wm)
    sup=np.interp(km,[-25,-14,-4,15,60,130,212],[-.5,.02,.20,.75,1.35,1.75,1.95])*esz*.72
    def f(u,t):
        # 0-.34 fiordo con agua, .34-.44 vuelve el hielo y rellena, .44-.80 excava, .80-1 se retira y entra el mar
        if u<.34: zz=z;hi=0;ag=1
        elif u<.44: a=suave((u-.34)/.10);zz=z*(1-a)+z0*a;hi=a;ag=1-a
        elif u<.82: a=suave((u-.46)/.34);zz=z0*(1-a)+z*a;hi=1;ag=0
        else: a=lineal(min(1,(u-.82)/.16));zz=z;hi=1-a;ag=a
        B.pon(zz,-3.05)
        if hi>.01:
            su=np.broadcast_to(sup[None],zz.shape)+r*.015
            if u<.5: ho=-3.2+(su+3.2)*hi
            else:
                fr=-1.5+12.6*(1-hi);ho=su*np.clip((X-fr)/1.3,0,1)**.45-3.4*(X<fr)
            H.pon(np.maximum(ho,zz-.02),zz-.03)
        H.o.hide_render=hi<=.01
        nivel=-2.75+2.75*ag if u<.5 else (0. if ag>.02 else -9);tapa=np.full_like(zz,nivel)
        if u>.5: tapa=np.where(X<-1.5+12.6*ag+1.5,nivel,-9)
        W.pon(np.maximum(tapa,zz-.02),zz-.03);W.o.hide_render=ag<.03
        mi.node_tree.nodes["flujo"].inputs["Location"].default_value=(t*.22,0,0)
        q=lineal(min(1,u/.34)) if u<.34 else 1
        # recorrido: tierra adentro -> boca; luego plano general
        if u<.36: a=lineal(min(1,u/.36));c=Vector((7.3,0,0)).lerp(Vector((.7,0,0)),a);d=7.6
        elif u<.48: a=suave((u-.36)/.12);c=Vector((.7,0,0)).lerp(Vector((3.6,0,0)),a);d=7.6+3.0*a
        else: a=suave((u-.48)/.3);c=Vector((3.6,0,0)).lerp(Vector((1.8,0,0)),a);d=10.6-2.0*a
        mira(cam,c+Vector((-.9,-d,2.6)),c+Vector((0,.8,-.55)))
    return f
@esc(20)
def colgados():
    estudio(suelo=-1.76);cam=camara(32);n=720;xs=np.linspace(-3.4,3.4,n);ys=np.linspace(0,6.4,n);X,Y=np.meshgrid(xs,ys);r=crestas(n,n,200,11)*.085+ruido(n,n,24,9,4)*.012
    tr=-1.15+2.95*np.clip(np.abs(X+.75)/1.45,0,1)**3.4;tr=np.minimum(tr,1.8+.16*np.abs(X))
    yc=2.7+.18*np.sin(X*1.6);tb=.55+.17*np.clip(X-.6,0,3)+1.9*np.clip(np.abs(Y-yc)/1.0,0,1)**3.0;z=np.where(X>-.2,np.minimum(tr,np.maximum(tb,np.minimum(tr,tb))),tr)+r*(1+.6*(tr>1))
    z=nd.gaussian_filter(z,1.2);B=Bloque("roca",xs,ys,mat_bloque(),.10);B.pon(z,-1.75);mi=mat_hielo((1,1,1),False,2.4);H=Bloque("hielo",xs,ys,mi);W=Bloque("mar",xs,ys,mat_mar_corte((.02,.24,.29),.85))
    # cascada: cinta que sale del valle colgado
    mc=mat("agua",(.85,.94,1),.4,.55);nn,ll=nodos(mc);ns=nn.new("ShaderNodeTexNoise");ns.inputs["Scale"].default_value=9;mp=nn.new("ShaderNodeMapping");mp.name="cae";mp.inputs["Scale"].default_value=(2.6,2.6,.5);g=nn.new("ShaderNodeNewGeometry");ll.new(g.outputs["Position"],mp.inputs[0]);ll.new(mp.outputs[0],ns.inputs["Vector"]);cr=nn.new("ShaderNodeValToRGB");cr.color_ramp.elements[0].position=.33;cr.color_ramp.elements[1].position=.52;ll.new(ns.outputs[0],cr.inputs[0]);ll.new(cr.outputs[0],nn["Principled BSDF"].inputs["Alpha"])
    j=int(np.argmin(np.abs(ys-2.72)));lab=[i for i in range(n) if xs[i]>-.2 and z[j,i]>.50];i0=lab[0];x0=xs[i0]
    rio=[(xs[i],2.7+.18*math.sin(xs[i]*1.6),z[int(np.argmin(np.abs(ys-(2.7+.18*math.sin(xs[i]*1.6))))),i]+.035) for i in range(n-1,i0,-12)]
    def cinta(nombre,pts,an):
        v=[];
        for x,y,q in pts: v+=[(x,y-an,q),(x,y+an,q)]
        return objeto(nombre,v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pts)-1)],mc)
    R=cinta("rio",rio,.075);R.data.materials.clear();R.data.materials.append(mat_mar_corte((.12,.44,.48),.92));xi,yi,zi=rio[-1];jf=int(np.argmin(np.abs(ys-yi)));fi=[i for i in range(i0+1,0,-1) if xs[i]>-.75 and z[jf,i]>-.5];Cs=[]
    for q in range(22):
        dy=rng.normal(0,.075);an=rng.uniform(.006,.020);fa_=rng.uniform(0,6);L_=len(fi);Cs.append(cinta("cascada",[(xs[i]-.05-.05*math.sin(3.1*a/L_)-rng.uniform(0,.012),yi+dy*(.45+1.1*a/L_)+.012*math.sin(fa_+a*.35),z[jf,i]+.045) for a,i in enumerate(fi)],an))
    C=Cs[0];xi=xs[fi[-1]]+.15
    esp=mat("espuma",(.9,.97,1),.8,0,.75);E=[esfera("e",(xi-.25+rng.normal(0,.08),yi+rng.normal(0,.15),-.45+rng.uniform(0,.05)),rng.uniform(.02,.05),esp,1) for _ in range(70)]
    def f(u,t):
        k=suave((u-.30)/.36);g1=1.45-2.7*k;g2=1.55-1.35*suave((u-.34)/.34);
        mY=np.clip((1.12-np.abs(Y-yc))/.22,0,1);mY=mY*mY*(3-2*mY);tp_=np.clip((X+.32)/.70,0,1);tp_=tp_*tp_*(3-2*tp_)
        lat=np.minimum(g2+.10*np.maximum(X-.35,0),z+(g2-.50)*tp_);lat=np.where(X>-.45,lat,-9);niv=np.maximum(g1,lat*mY-9*(1-mY));niv=nd.gaussian_filter(niv,(3,5))+r*.25;ok=niv>z
        H.pon(np.maximum(niv,z-.03),z-.04);H.o.hide_render=k>.99;mi.node_tree.nodes["flujo"].inputs["Location"].default_value=(0,t*.12,0)
        a=suave((u-.66)/.12);W.pon(np.maximum(np.where(X<.95,-1.3+.85*a,-9),z-.03),z-.04);W.o.hide_render=a<.03
        for o in [R]+Cs+E: o.hide_render=u<.72
        mp.inputs["Location"].default_value=(0,0,t*.55)
        an=math.radians(-34+8*u);d=10.4-3.4*suave((u-.6)/.35);c=Vector((.1,2.2,.15)).lerp(Vector((.35,2.35,.35)),suave((u-.6)/.35));mira(cam,c+Vector((d*math.sin(an),-d*math.cos(an),4.3-.2*u)),c)
    return f
@esc(15)
def harina():
    estudio((.010,.022,.032),suelo=-1.77);cam=camara(36);m=mat("tq",(.03,.42,.43),.05,0,.42);cubo=Bloque("agua",np.linspace(-1.5,1.5,60),np.linspace(-1.5,1.5,60),m);X,Y=np.meshgrid(np.linspace(-1.5,1.5,60),np.linspace(-1.5,1.5,60))
    mp=mat("polvo",(.62,.86,.82),.6,.45);N=620;P=rng.uniform(-1.42,1.42,(N,3));P[:,2]=rng.uniform(-1.6,1.0,N);R=rng.uniform(.006,.017,N);O=[esfera("g",p,r,mp,1) for p,r in zip(P,R)];fa=rng.uniform(0,6.28,(N,3))
    luz=[mat("l%d"%i,c,.5,(2.2,1.15,.85,2.4)[i]) for i,c in enumerate([(1,.96,.88),(.0,.22,1),(.0,.85,.22),(1,.05,.01)])]
    for q in luz: q.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1)
    def rayo(a,b,m,r=.013): return tubo("rayo",[a,b],r,m)
    ent=[];sal=[]
    for i in range(4):
        x=-.95+.62*i;y=rng.uniform(-.9,.6);p=Vector((x,y,rng.uniform(-.7,.45)));a=p+Vector((-.9,.7,2.7));ent.append((rayo(a,p,luz[0]),))
        for c in (1,2):
            q=p+Vector((-.55+1.0*(c-1)+.1*i,-3.0,1.5+.25*c));sal.append(rayo(p,q,luz[c],.010))
        sal.append(rayo(p,p+Vector((rng.uniform(-.1,.2),.1,-.55)),luz[3],.008))
    for (o,) in ent: o.data.bevel_factor_mapping_end='SPLINE'
    def f(u,t):
        cubo.pon(1.15+.025*np.sin(X*4+t*1.6)+.02*np.sin(Y*5-t*1.2),-1.75)
        q=P+.05*np.sin(fa+t*np.array([.5,.4,.3]))
        for o,p in zip(O,q): o.location=p
        e=suave((u-.28)/.2);s=suave((u-.48)/.22)
        for (o,) in ent: o.data.bevel_factor_end=max(e,.0001);o.hide_render=e<=0
        for o in sal: o.data.bevel_factor_end=max(s,.0001);o.hide_render=s<=0
        a=math.radians(-28+40*u);d=8.4-1.6*suave(u/.4);mira(cam,(d*math.sin(a),-d*math.cos(a),2.2),(0,0,-.05))
    return f
@esc(10)
def dalsnibba():
    Z,w=geiranger(cerca=(2100,3000,1650,2650),arb=[(22.6-.25*i,-27+.5*i) for i in range(9)],radio=1.7,cielo_kw=dict(elev=38,az=215));cam=camara(23);lb=Libre(Z)
    def f(u,t): k=lineal(u);mira(cam,lb(Vector((24.35,-28.95,1.62)).lerp(Vector((23.4,-27.4,1.5)),k),.08),Vector((21.0,-22.8,.35)).lerp(Vector((20.2,-21.6,.15)),k));olas(w,t)
    return f
@esc(12)
def skagefla():
    Z,w=geiranger(cerca=(2050,2520,1180,1880),k=3,arb=[(14.7,-22.6),(15.3,-22.9),(14.1,-22.8)],radio=1.5,cielo_kw=dict(elev=36,az=98,fuerza=7.6,ambiente=1.15));cam=camara(26);r,c=2267,1505
    for mm in bpy.data.materials:
        if mm.use_nodes:
            for q in mm.node_tree.nodes:
                if q.type=='MAP_RANGE' and q.interpolation_type=='SMOOTHERSTEP': q.inputs["From Min"].default_value=1.5;q.inputs["From Max"].default_value=60
    # repisa real a ~250 m: buscar la celda de menor pendiente entre 230 y 270 m cerca del punto
    g=np.hypot(*np.gradient(nd.gaussian_filter(Z,1.2),10));s=np.where((Z>225)&(Z<275),g,9);sub=s[r-25:r+45,c-45:c+45];i,j=np.unravel_index(np.argmin(sub),sub.shape);r,c=r-25+i,c-45+j;print("repisa",r,c,Z[r,c],flush=True)
    orilla=c;M=np.load(S+"/mar.npy");rr,cc=np.nonzero(M[r-120:r+120,c-120:c+120]);q=np.argmin((rr-120)**2+(cc-120)**2);ro,co=r-120+rr[q],c-120+cc[q];p=rc(r,c,Z[r,c]);o=rc(ro,co,2);n=(o-p);n.z=0;n.normalize()
    am=mat("marca",(1,.62,.12),.5,5);base=o+n*.05;V=tubo("alto",[base,Vector((base.x,base.y,p.z))],.0035,am);Hh=tubo("lado",[Vector((base.x,base.y,p.z)),p],.0025,am);V.hide_render=Hh.hide_render=True
    rojo=mat("casa",(.42,.07,.045),.7);tej=mat("tejado",(.10,.10,.10),.8)
    for k,(dx,dy,s) in enumerate([(0,0,1),(.035,.012,.8),(-.03,.022,.7)]):
        L,A,H_=.017*s,.011*s,.010*s;b=p+Vector((dx,dy,.0));b.z=Z[int(-b.y*100),int(b.x*100)]*.001-.002
        objeto("casa",[tuple(b+Vector(v)) for v in [(-L,-A,0),(L,-A,0),(L,A,0),(-L,A,0),(-L,-A,H_),(L,-A,H_),(L,A,H_),(-L,A,H_)]],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],rojo)
        objeto("techo",[tuple(b+Vector(v)) for v in [(-L*1.1,-A*1.2,H_),(L*1.1,-A*1.2,H_),(L*1.1,A*1.2,H_),(-L*1.1,A*1.2,H_),(-L*1.1,0,H_*1.9),(L*1.1,0,H_*1.9)]],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],tej)
    t_=Vector((-n.y,n.x,0))
    def f(u,t):
        k=suave(u);mira(cam,(p+n*(1.55-.60*k)+t_*(.95-.65*k)+Vector((0,0,.52-.24*k))),p+Vector((0,0,.06-.10*(1-k))));olas(w,t);pass
    return f
def ladera_aknes(Z):
    r,c=1415,1061;R,C=np.mgrid[0:Z.shape[0],0:Z.shape[1]];return R,C
@esc(18)
def aknes():
    Z,w=geiranger(cerca=(1130,1690,860,1470),k=3,arb=[(10.6,-14.1),(11.0,-13.2),(10.9,-15.0),(9.9,-14.1)],radio=1.25,cielo_kw=dict(elev=34,az=128));cam=camara(26)
    # zona inestable: franja de ladera de ~700 m entre 100 y 900 m, ladera que baja al oeste
    r0,r1=1375,1450;sub=Z;am=mat("grieta",(1,.30,.06),.5,6);pts=[]
    for r in range(r0,r1+1,2):
        fila=Z[r,930:1170];k=np.nonzero(fila>840)[0]
        if len(k): c=930+k[-1];pts.append(rc(r,c,Z[r,c]+14+6*math.sin(r*.9)))
    zp=np.array([p.x for p in pts]);zp=nd.gaussian_filter1d(zp,1.2)
    for p,x in zip(pts,zp): p.x=x;p.z=Z[int(round(-p.y*100)),int(round(p.x*100))]*.001+.022
    G=tubo("grieta",pts,.010,am);cen=sum(pts,Vector())/len(pts)
    rs=np.arange(r0,r1+1,1);cs=np.arange(930,1190);sup=Z[r0:r1+1,930:1190].copy()
    lim=np.interp(rs,[-p.y*100 for p in pts],[p.x*100 for p in pts]);CC,RR=np.meshgrid(cs,rs);den=np.clip((CC-lim[:,None])/6,0,1)*np.clip((sup-60)/60,0,1)*np.clip(np.minimum(RR-r0,r1-RR)/8,0,1)
    ms=mat("zona",(1,.30,.05),.8,.12,.13);o=malla("zona",np.where(den>.05,sup+24*den,sup-40),9.30,-r0*.01,.01,ms)
    pulso=[];o.hide_render=G.hide_render=True
    for q in range(9):
        i=8+q*7;zz=[(j,sup[i,j]) for j in range(sup.shape[1]) if den[i,j]>.8]
        if zz: j,h=zz[int(len(zz)*((q*5)%9+1)/11)];pulso.append(esfera("sensor",rc(r0+i,930+j,h+26),.020,mat("s%d"%q,(.25,.9,1),.4,6),2));pulso[-1].hide_render=True
    c0=cen+Vector((.45,0,-.38));SENS=ESC["_sens"]
    def f(u,t):
        k=suave(u);a=math.radians(48+34*k) if not SENS else math.radians(104-22*k);d=3.7-1.0*k if not SENS else 2.7-.5*k;mira(cam,c0+Vector((d*math.sin(a),d*-math.cos(a)*1.0,.75-.15*k)),c0);olas(w,t)
    return f
ESC["_sens"]=False
@esc(12)
def sensores():
    ESC["_sens"]=True;return aknes()
def _ola(nombre,cam_ini,cam_fin,mir_ini,mir_fin,vel,amp,t0=.14,cerca=(1200,2500,250,2300)):
    Z=np.load(S+"/z.npy");m=mat_terreno(S+"/tex_h.png",ao=S+"/ao_h.png");L=np.where(np.load(S+"/mar.npy"),-14,Z)[:2900:2,::2].copy();nr=ruido(*L.shape,9,31,3);gs=np.hypot(*np.gradient(nd.gaussian_filter(L,1),20));L=L+nr*np.clip(gs,0,1.4)*9*(L>4);malla("tierra",L,0,0,.02,m);mx_=anillo(fin=289)
    D=np.load(S+f"/dist_{nombre}.npy");M=np.isfinite(D);idx=nd.distance_transform_edt(~M,return_distances=False,return_indices=True);D=D[tuple(idx)];D=nd.gaussian_filter(D,1.0)
    fuera=nd.distance_transform_edt(~M)*40;w=mat_agua((.010,.075,.085),18,.06);A=malla("agua",Z[::4,::4]*0,0,0,.04,w)
    # la cresta brilla: mezcla por altura
    n,l=nodos(w);g=n.new("ShaderNodeNewGeometry");sx=n.new("ShaderNodeSeparateXYZ");l.new(g.outputs["Position"],sx.inputs[0]);mr=n.new("ShaderNodeMapRange");mr.inputs["From Min"].default_value=.03;mr.inputs["From Max"].default_value=amp*.00085;l.new(sx.outputs["Z"],mr.inputs[0]);cr=n.new("ShaderNodeValToRGB");cr.color_ramp.elements[0].color=(.010,.075,.085,1);cr.color_ramp.elements[1].color=(.86,.96,1,1);qe=cr.color_ramp.elements.new(.45);qe.color=(.03,.24,.27,1);qe=cr.color_ramp.elements.new(.80);qe.color=(.16,.52,.56,1);l.new(mr.outputs[0],cr.inputs[0]);l.new(cr.outputs[0],n["Principled BSDF"].inputs["Base Color"])
    fw=mat_agua();plano('lejos',22,-18,900,900,-.045,fw);cielo(32,215,5.2,.95);cam=camara(26);dx=D/1000
    if 1:   # vista muy alta: menos bruma
        for mm in (m,mx_,w,fw):
            for q in mm.node_tree.nodes:
                if q.type=='MAP_RANGE' and q.interpolation_type=='SMOOTHERSTEP': q.inputs["From Min"].default_value=9 if nombre=="aknes" else 5;q.inputs["From Max"].default_value=90 if nombre=="aknes" else 60
    def f(u,t):
        fr=max(0,(u-t0)/(1-t0))*vel;s=dx-fr;am=amp*(1/(1+fr*.05));h=am*np.exp(-(np.where(s>0,s/.17,s/.42))**2)-am*.35*np.exp(-((s+.85)/.4)**2)+am*.38*np.exp(-((s+1.5)/.30)**2)+am*.20*np.exp(-((s+2.5)/.34)**2);h=h*(u>t0)*np.where(dx<fr+1.2,1,0);h=np.where(h<0,-9*np.tanh(-h/9),h);h[fuera>260]=-40;setz(A,h.astype(np.float32));olas(w,t)
        k=suave(u);mira(cam,Vector(cam_ini).lerp(Vector(cam_fin),k),Vector(mir_ini).lerp(Vector(mir_fin),k))
    return f
@esc(14)
def ola(): return _ola("aknes",(4.5,-28.0,9.0),(17.5,-32.5,8.0),(9.6,-15.6,0),(18.2,-22.6,0),21.5,250)
@esc(13)
def tafjord(): return _ola("tafjord",(27.6,-11.6,7.0),(30.6,-13.0,6.2),(30.2,-5.9,0),(32.0,-8.0,0),6.2,120,.24)
@esc(13)
def cierre():
    Z,w=geiranger(cerca=(1880,2680,1000,2450),arb=[(14+.55*i,-22.3+.03*i-(.12*max(0,i-9)**1.4)) for i in range(18)],radio=1.7,cielo_kw=dict(elev=21,az=238,fuerza=6.6,ambiente=1.35));cam=camara(23)
    for mm in bpy.data.materials:
        if mm.use_nodes:
            for q in mm.node_tree.nodes:
                if q.type=='EMISSION': q.inputs[0].default_value=(.90,.89,.86,1);q.inputs[1].default_value=1.85
    def f(u,t): k=lineal(u);mira(cam,Vector((18.9,-21.0,1.05)).lerp(Vector((23.2,-25.4,4.6)),k),Vector((15.2,-22.4,.15)).lerp(Vector((13.5,-21.2,.2)),k));olas(w,t)
    return f
def horizonte():
    """el cielo se funde con la bruma cerca del horizonte (solo lo que ve la camara)"""
    o=bpy.data.objects.get("lejos");w=bpy.context.scene.world
    if not o or not w: return
    em=[q for q in o.data.materials[0].node_tree.nodes if q.type=='EMISSION']
    if not em: return
    n,l=w.node_tree.nodes,w.node_tree.links;ou=[q for q in n if q.type=='OUTPUT_WORLD'][0];bg=ou.inputs[0].links[0].from_node
    b=n.new("ShaderNodeBackground");b.inputs[0].default_value=em[0].inputs[0].default_value;b.inputs[1].default_value=em[0].inputs[1].default_value
    tc=n.new("ShaderNodeTexCoord");sx=n.new("ShaderNodeSeparateXYZ");l.new(tc.outputs["Generated"],sx.inputs[0]);mr=n.new("ShaderNodeMapRange");mr.interpolation_type='SMOOTHERSTEP'
    for k,v in(("From Min",-.004),("From Max",.17),("To Min",1),("To Max",0)): mr.inputs[k].default_value=v
    l.new(sx.outputs["Z"],mr.inputs["Value"]);lp=n.new("ShaderNodeLightPath");mu=n.new("ShaderNodeMath");mu.operation='MULTIPLY';l.new(mr.outputs[0],mu.inputs[0]);l.new(lp.outputs["Is Camera Ray"],mu.inputs[1]);mx=n.new("ShaderNodeMixShader");l.new(mu.outputs[0],mx.inputs[0]);l.new(bg.outputs[0],mx.inputs[1]);l.new(b.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],ou.inputs[0])
if __name__=="__main__":
    import time
    nom,f0,f1,fps=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]);sc=limpia();fn,dur=ESC[nom]
    if len(sys.argv)>5: sc.render.resolution_x=int(sys.argv[5]);sc.render.resolution_y=int(sys.argv[5])*9//16
    cuadro=fn();horizonte();N=int(dur*fps);os.makedirs(f"{S}/f/{nom}",exist_ok=True)
    if len(sys.argv)>6:
        import json as js;L_=js.load(open(sys.argv[6]));us=[x[0] for x in L_];sal=[x[1] for x in L_];fps=1
        for q in sal: os.makedirs(os.path.dirname(q),exist_ok=True)
    elif fps<0:   # prueba: -k = k fotogramas repartidos
        k=int(-fps);us=[(i+.5)/k for i in range(k)];sal=[f"{S}/p/{nom}_{i}.jpg" for i in range(k)]
    else: rg=range(int(f0*N),min(N,int(f1*N)));us=[i/(N-1) for i in rg];sal=[f"{S}/f/{nom}/{i:05d}.jpg" for i in rg]
    for u,p in zip(us,sal):
        if fps>0 and os.path.exists(p): continue
        a=time.time();cuadro(u,u*dur);sc.render.filepath=p;bpy.ops.render.render(write_still=True);print("OK",os.path.basename(p),round(time.time()-a,1),flush=True)
