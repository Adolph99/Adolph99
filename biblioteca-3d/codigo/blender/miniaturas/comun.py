"""Piezas comunes: materiales, formas, cámara y «la nada» (un hueco plano que se come la imagen)."""
import bpy,math,os,json,re,numpy as np
from mathutils import Vector,Matrix,Quaternion
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=json.load(open(R+'/datos/palabras.json'))
nz=lambda s:re.sub(r'\W','',s.lower())
def T(frase,fin=False,n=0):
    """segundo en que empieza (o acaba) una frase del guion"""
    q=[nz(x) for x in frase.split()];w=[nz(p['p']) for p in P];r=[i for i in range(len(w)-len(q)+1) if w[i:i+len(q)]==q]
    assert r,frase;i=r[n];return P[i+len(q)-1]['b'] if fin else P[i]['a']
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def ss(t,a,b): x=cl((t-a)/(b-a));return x*x*x*(x*(6*x-15)+10)
def sal(t,a,b): x=cl((t-a)/(b-a));return 1-(1-x)**3
mix=lambda a,b,k:a+(b-a)*k
D=bpy.data;C=bpy.context
def hexa(h): return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/3294.6 for i in (1,3,5))+(1,)
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w=D.worlds.new('W');C.scene.world=w;w.use_nodes=True;return C.scene
def mundo(col,f=1.):
    b=C.scene.world.node_tree.nodes.get('Background') or C.scene.world.node_tree.nodes.new('ShaderNodeBackground')
    b.inputs[0].default_value=hexa(col) if isinstance(col,str) else col;b.inputs[1].default_value=f
# --- la nada: esfera (centro, radio) y campo de visión (cabeza, dirección, coseno) -----------------
def grupo_nada():
    g=D.node_groups.get('NADA')
    if g: return g
    g=D.node_groups.new('NADA','ShaderNodeTree');g.interface.new_socket('Fac',in_out='OUTPUT',socket_type='NodeSocketFloat')
    N=g.nodes;L=g.links;n=lambda t,**k:[N.new('ShaderNode'+t)][0]
    geo=n('NewGeometry');out=N.new('NodeGroupOutput')
    def vec(nm,v):
        q=n('CombineXYZ');q.name=nm
        for i in range(3): q.inputs[i].default_value=v[i]
        return q
    def val(nm,v): q=n('Value');q.name=nm;q.outputs[0].default_value=v;return q
    def m(op,a,b=None):
        q=n('Math');q.operation=op;L.new(a,q.inputs[0])
        if b is not None: L.new(b,q.inputs[1]) if not isinstance(b,(int,float)) else setattr(q.inputs[1],'default_value',b)
        return q.outputs[0]
    def vm(op,a,b=None):
        q=n('VectorMath');q.operation=op;L.new(a,q.inputs[0])
        if b is not None: L.new(b,q.inputs[1])
        return q.outputs['Value'] if op in('LENGTH','DOT_PRODUCT','DISTANCE') else q.outputs[0]
    c=vec('C',(0,0,0));r=val('R',-1.);h=vec('H',(0,0,0));f=vec('F',(1,0,0));k=val('K',-2.)
    no=n('TexNoise');no.inputs['Scale'].default_value=2.2;no.inputs['Detail'].default_value=1.;L.new(geo.outputs['Position'],no.inputs['Vector'])
    d=vm('DISTANCE',geo.outputs['Position'],c.outputs[0]);dn=m('ADD',d,m('MULTIPLY',m('SUBTRACT',no.outputs[0],.5),m('MULTIPLY',r.outputs[0],.34)))
    e=m('LESS_THAN',dn,r.outputs[0])
    co=vm('DOT_PRODUCT',vm('NORMALIZE',vm('SUBTRACT',geo.outputs['Position'],h.outputs[0])),f.outputs[0])
    L.new(m('MAXIMUM',e,m('LESS_THAN',co,k.outputs[0])),out.inputs[0]);return g
def nada(c=None,r=None,h=None,f=None,k=None):
    N=grupo_nada().nodes
    for nm,v in(('C',c),('H',h),('F',f)):
        if v is not None:
            for i in range(3): N[nm].inputs[i].default_value=v[i]
    if r is not None: N['R'].outputs[0].default_value=r
    if k is not None: N['K'].outputs[0].default_value=k
def _mat(nm,come):
    m=D.materials.new(nm);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial')
    def fin(sh):
        if not come: nt.links.new(sh,o.inputs[0]);return m
        x=nt.nodes.new('ShaderNodeMixShader');g=nt.nodes.new('ShaderNodeGroup');g.node_tree=grupo_nada();h=nt.nodes.new('ShaderNodeHoldout')
        nt.links.new(g.outputs[0],x.inputs[0]);nt.links.new(sh,x.inputs[1]);nt.links.new(h.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0]);return m
    return m,nt,fin
def pbr(nm,col,rug=.5,met=0.,come=True,emi=0.,capa=0.,grano=0.,esc=8.,veta=None,bump=0.,img=None,tela=0.):
    m,nt,fin=_mat(nm,come);b=nt.nodes.new('ShaderNodeBsdfPrincipled');I=b.inputs;N=nt.nodes;L=nt.links
    c=hexa(col);I['Base Color'].default_value=c;I['Roughness'].default_value=rug;I['Metallic'].default_value=met;I['Coat Weight'].default_value=capa;I['Coat Roughness'].default_value=.08
    if tela: I['Sheen Weight'].default_value=tela
    if emi: I['Emission Color'].default_value=c;I['Emission Strength'].default_value=emi
    if veta or grano or bump:
        co=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');L.new(co.outputs['Object'],mp.inputs[0]);no=N.new('ShaderNodeTexNoise');no.inputs['Detail'].default_value=5.
        L.new(mp.outputs[0],no.inputs['Vector']);no.inputs['Scale'].default_value=esc
        if veta: mp.inputs['Scale'].default_value=veta[1]
        ra=N.new('ShaderNodeValToRGB');L.new(no.outputs[0],ra.inputs[0]);ra.color_ramp.elements[0].position=.32;ra.color_ramp.elements[1].position=.68
        c2=hexa(veta[0]) if veta else tuple(v*(1-grano) for v in c[:3])+(1,)
        ra.color_ramp.elements[0].color=c2;ra.color_ramp.elements[1].color=c;L.new(ra.outputs[0],I['Base Color'])
        if bump: bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=bump;bu.inputs['Distance'].default_value=.02;L.new(no.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],I['Normal'])
    return fin(b.outputs[0])
def vidrio(nm='vidrio',come=True,tinte='#dff1f0',f=1.35):
    """vidrio fino: transparente de frente y brillante en los bordes, sin refracción (sin ruido)"""
    m,nt,fin=_mat(nm,come);N=nt.nodes;L=nt.links;t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=hexa(tinte);g=N.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.03
    fr=N.new('ShaderNodeFresnel');fr.inputs[0].default_value=f;x=N.new('ShaderNodeMixShader');L.new(fr.outputs[0],x.inputs[0]);L.new(t.outputs[0],x.inputs[1]);L.new(g.outputs[0],x.inputs[2]);return fin(x.outputs[0])
def luz_mat(nm,col,f,come=False,attr=None,muestra=False):
    m,nt,fin=_mat(nm,come);e=nt.nodes.new('ShaderNodeEmission');e.name='E';e.inputs[0].default_value=hexa(col);e.inputs[1].default_value=f
    if attr: a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name=attr;nt.links.new(a.outputs['Color'],e.inputs[0])
    if not muestra: m.cycles.emission_sampling='NONE'
    return fin(e.outputs[0])
def borde_mat(nm,col,f,pot=5.):
    """halo: transparente de frente, luz solo en el contorno"""
    m,nt,fin=_mat(nm,False);N=nt.nodes;L=nt.links;t=N.new('ShaderNodeBsdfTransparent');e=N.new('ShaderNodeEmission');e.name='E';e.inputs[0].default_value=hexa(col);lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5
    p=N.new('ShaderNodeMath');p.operation='POWER';L.new(lw.outputs['Facing'],p.inputs[0]);p.inputs[1].default_value=pot;q=N.new('ShaderNodeMath');q.operation='MULTIPLY';q.name='F';L.new(p.outputs[0],q.inputs[0]);q.inputs[1].default_value=f;L.new(q.outputs[0],e.inputs[1])
    a=N.new('ShaderNodeAddShader');L.new(t.outputs[0],a.inputs[0]);L.new(e.outputs[0],a.inputs[1]);m.cycles.emission_sampling='NONE';return fin(a.outputs[0])
def imagen(nm,arr):
    h,w=arr.shape[:2];i=D.images.new(nm,w,h,alpha=True,float_buffer=True);a=np.ones((h,w,4),np.float32);a[...,:arr.shape[2]]=arr;i.pixels.foreach_set(a[::-1].ravel());i.pack();return i
def lamina_mat(nm,img,f,come=False):
    """lámina de luz (galaxias): suma su color a lo que hay detrás"""
    m,nt,fin=_mat(nm,come);N=nt.nodes;L=nt.links;i=N.new('ShaderNodeTexImage');i.image=img;i.extension='CLIP';e=N.new('ShaderNodeEmission');e.name='E';e.inputs[1].default_value=f;t=N.new('ShaderNodeBsdfTransparent');a=N.new('ShaderNodeAddShader')
    L.new(i.outputs[0],e.inputs[0]);L.new(t.outputs[0],a.inputs[0]);L.new(e.outputs[0],a.inputs[1]);m.cycles.emission_sampling='NONE';return fin(a.outputs[0])
# --- formas -----------------------------------------------------------------------------------
def obj(nm,v,f,mat,liso=True,loc=(0,0,0)):
    me=D.meshes.new(nm);me.from_pydata([tuple(map(float,x)) for x in v],[],[tuple(map(int,q)) for q in f]);me.update()
    if liso: me.shade_smooth()
    o=D.objects.new(nm,me);C.scene.collection.objects.link(o);o.location=loc
    if mat: me.materials.append(mat)
    return o
def caja(nm,c,t,mat,bis=.01,rot=0.,seg=3):
    x,y,z=(q/2 for q in t);v=[(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=obj(nm,v,f,mat,False,c);o.rotation_euler[2]=rot
    if bis: b=o.modifiers.new('b','BEVEL');b.width=bis;b.segments=seg;b.harden_normals=True;o.data.shade_smooth()
    return o
def torno(nm,perfil,mat,loc=(0,0,0),n=48,cierra=True):
    """perfil [(radio,z)] girado alrededor de z"""
    a=np.linspace(0,2*np.pi,n,endpoint=False);v=[(r*math.cos(t),r*math.sin(t),z) for r,z in perfil for t in a];f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(perfil)-1) for j in range(n)]
    o=obj(nm,v,f,mat,True,loc);return o
def redondea(pts,r=.01,k=4):
    """perfil con esquinas redondeadas"""
    o=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        a,b,c=map(np.array,(a,b,c));u=a-b;w=c-b;lu,lw=np.linalg.norm(u),np.linalg.norm(w);q=min(r,lu*.45,lw*.45);p0=b+u/lu*q;p1=b+w/lw*q
        o+=[tuple((1-s)**2*p0+2*s*(1-s)*b+s*s*p1) for s in np.linspace(0,1,k)]
    return o+[pts[-1]]
def bola(nm,loc,r,mat,n=40,esc=(1,1,1)):
    z=np.linspace(-np.pi/2,np.pi/2,n//2+1);o=torno(nm,[(max(math.cos(q),1e-5)*r,math.sin(q)*r) for q in z],mat,loc,n);o.scale=esc;return o
def tramo(nm,a,b,perfil,mat,n=28):
    """pieza torneada entre dos puntos; perfil [(radio, posición 0..1)]"""
    a,b=Vector(a),Vector(b);d=b-a;o=torno(nm,[(r,z*d.length) for r,z in perfil],mat,a,n);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d);return o
def tubo(nm,pts,r,mat,cic=False,res=3):
    cu=D.curves.new(nm,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=res;cu.use_fill_caps=True;s=cu.splines.new('POLY');s.points.add(len(pts)-1);s.use_cyclic_u=cic;s.use_smooth=True
    for q,p in zip(s.points,pts): q.co=(*p,1)
    o=D.objects.new(nm,cu);C.scene.collection.objects.link(o);cu.materials.append(mat);return o
def puntos(nm,pos,rad,col,mat):
    pc=D.pointclouds.new(nm);pc.resize(len(pos)) if hasattr(pc,'resize') else pc.points.add(len(pos))
    A=pc.attributes
    for k,t in(('position','FLOAT_VECTOR'),('radius','FLOAT'),('col','FLOAT_COLOR')):
        if k not in A: A.new(k,t,'POINT')
    o=D.objects.new(nm,pc);C.scene.collection.objects.link(o);pc.materials.append(mat);mueve(o,pos,rad)
    c=np.ones((len(pos),4),np.float32);c[:,:3]=col;A['col'].data.foreach_set('color',c.ravel());return o
def mueve(o,pos=None,rad=None):
    A=o.data.attributes
    if pos is not None: A['position'].data.foreach_set('vector',np.asarray(pos,np.float32).ravel())
    if rad is not None: A['radius'].data.foreach_set('value',np.asarray(rad,np.float32).ravel())
    o.data.update_tag()
def foco(loc,a,w,col='#ffffff',tam=1.,tam2=None):
    l=D.lights.new('foco','AREA');l.energy=w;l.color=hexa(col)[:3];l.size=tam
    if tam2: l.shape='RECTANGLE';l.size_y=tam2
    o=D.objects.new('foco',l);C.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(a)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
def punto(loc,w,col='#ffffff',r=.05):
    l=D.lights.new('punto','POINT');l.energy=w;l.color=hexa(col)[:3];l.shadow_soft_size=r;o=D.objects.new('punto',l);C.scene.collection.objects.link(o);o.location=loc;o.visible_camera=False;o.visible_glossy=False;return o
def camara(loc,a,lente=50,alto=.41,foco_en=None,f=2.8,giro=0.):
    """alto: a qué altura del cuadro cae el punto mirado (0 arriba)"""
    s=C.scene
    if not s.camera: c=D.objects.new('cam',D.cameras.new('cam'));s.collection.objects.link(c);s.camera=c
    c=s.camera;c.location=loc;c.rotation_mode='QUATERNION';c.rotation_quaternion=(Vector(a)-Vector(loc)).to_track_quat('-Z','Y')@Quaternion((0,0,1),giro);c.data.lens=lente;c.data.shift_y=alto-.5;c.data.clip_end=5000
    c.data.dof.use_dof=foco_en is not None
    if foco_en is not None: c.data.dof.focus_distance=(Vector(foco_en)-Vector(loc)).dot((Vector(a)-Vector(loc)).normalized());c.data.dof.aperture_fstop=f
# --- galaxia ----------------------------------------------------------------------------------
def tex_galaxia(sem=1,n=1024,brazos=2,vuelta=3.1,cal='#ffd9a8',fr='#6f9dff'):
    g=np.random.default_rng(sem);y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j];r=np.hypot(x,y)+1e-6;a=np.arctan2(y,x)
    def ruido(e):
        k=g.normal(size=(e,e));import PIL.Image as I;k=(k-k.min())/np.ptp(k);return np.asarray(I.fromarray((k*255).astype(np.uint8)).resize((n,n),I.BICUBIC),float)/255
    q=sum(ruido(e)*w for e,w in((12,.4),(28,.3),(64,.2),(150,.15)));q=(q-q.mean())/q.std()
    f=np.cos(brazos*(a-vuelta*np.log(r+.06))+q*.55);br=np.clip(.5+.5*f,0,1)**2.6
    disco=np.exp(-r*3.3)*np.clip((1-r)/.35,0,1)**1.5;nuc=np.exp(-(r/.085)**1.3)
    polvo=np.clip(1-.75*np.clip(.5+.5*np.cos(brazos*(a-vuelta*np.log(r+.06))+1.1+q*.8),0,1)**7*np.exp(-((r-.35)/.3)**2),.1,1)
    c,f_=np.array(hexa(cal)[:3]),np.array(hexa(fr)[:3]);m=np.clip(r*2.6-.12,0,1)[...,None];col=c*(1-m)+f_*m
    im=col*(disco*(.12+1.5*br)*(1+.3*q)*polvo).clip(0)[...,None]+c*nuc[...,None]*1.6
    hii=(ruido(90)>.70)*br*np.exp(-r*2.6)*np.clip((1-r)*3,0,1);im+=np.array([1.,.25,.35])*hii[...,None]*.35
    return im.astype(np.float32)
def galaxia(nm,loc,rad,rot,sem=1,f=6.,pts=9000,come=False,**k):
    p=D.objects.new(nm,None);C.scene.collection.objects.link(p);p.location=loc;p.rotation_euler=rot
    img=imagen(nm,tex_galaxia(sem,**k));M=[]
    for i,(z,w) in enumerate(((0,1.),)):
        me=obj(nm+f'_l{i}',[(-rad,-rad,z*rad),(rad,-rad,z*rad),(rad,rad,z*rad),(-rad,rad,z*rad)],[(0,1,2,3)],lamina_mat(nm+f'_m{i}',img,f*w,come),False);u=me.data.uv_layers.new();u.data.foreach_set('uv',[0,0,1,0,1,1,0,1]);me.parent=p;M.append(me)
    g=np.random.default_rng(sem+7);r=np.minimum(g.exponential(.3,pts),1.)*rad;b=g.integers(0,2,pts)*np.pi;a=b+3.1*np.log(r/rad+.06)+g.normal(0,.42,pts);h=g.normal(0,.03,pts)*rad*np.exp(-r/rad)+g.normal(0,.008,pts)*rad
    c=np.where((r/rad)[:,None]<.28,np.array(hexa('#ffdcb0')[:3]),np.array(hexa('#a9c4ff')[:3]));c=c*g.uniform(.4,1.6,(pts,1))
    if pts: o=puntos(nm+'_p',np.c_[r*np.cos(a),r*np.sin(a),h],rad*.0015*g.lognormal(0,.45,pts),c,luz_mat(nm+'_pm','#ffffff',f*1.3,come,'col'));o.parent=p
    return p
def estrellas(n,r0,r1,tam,sem=3,f=5.,come=False):
    g=np.random.default_rng(sem);v=g.normal(size=(n,3));v/=np.linalg.norm(v,axis=1)[:,None];pos=v*(g.uniform(r0**3,r1**3,n)**(1/3))[:,None]
    t=g.random(n)[:,None];c=np.where(t<.3,np.array([1,.72,.45]),np.where(t<.65,np.array([1,.95,.9]),np.array([.6,.76,1])))*g.lognormal(-.4,.8,(n,1));rad=tam*np.linalg.norm(pos,axis=1)*g.lognormal(0,.35,n)
    o=puntos('estrellas',pos,rad,c,luz_mat('estrella','#ffffff',f,come,'col'));return o,pos,rad
