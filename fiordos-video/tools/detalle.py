"""malla fina con relieve de roca y arboles instanciados"""
from lib3d import *
from scipy import ndimage as nd
def _ruido(h,w,esc,sem,cresta=False,oct=4):
    o=np.zeros((h,w),np.float32);a=1;r=np.random.default_rng(sem)
    for k in range(oct):
        s=esc/2**k
        if s<1.2: break
        q=r.standard_normal((int(h/s)+5,int(w/s)+5)).astype(np.float32);n=nd.map_coordinates(q,np.meshgrid(np.arange(h)/s+1,np.arange(w)/s+1,indexing='ij'),order=3,mode='nearest').astype(np.float32) if h*w<1.5e6 else nd.zoom(q,s,order=3)[:h,:w].astype(np.float32)
        if cresta: n=1.2-2*np.abs(n)
        o+=a*n;a*=.55
    return o
def terreno_fino(nombre,Z,M,r0,r1,c0,c1,k,mat,fuerza=1.35,cam=None):
    """remuestrea a 10/k m, suaviza la orilla y desplaza la roca a lo largo de la normal"""
    z=Z[r0:r1,c0:c1].astype(np.float32);sea=M[r0:r1,c0:c1]
    z=np.where(sea,np.maximum(z,-14),z);z=np.where(nd.binary_dilation(sea,iterations=2),nd.gaussian_filter(z,.9),z)
    h,w=((r1-r0-1)*k+1,(c1-c0-1)*k+1);f=nd.zoom(z,((h)/z.shape[0],(w)/z.shape[1]),order=3,grid_mode=False)[:h,:w];px=10/k
    gy,gx=np.gradient(nd.gaussian_filter(f,k*1.0),px);s=np.hypot(gx,gy);emp=np.clip((s-.45)/.9,0,1)
    n1=_ruido(h,w,130/px,3,True,5);n2=_ruido(h,w,34/px,5,False,4)
    # canales de erosion: ruido estirado ladera abajo mediante deformacion por la altura
    des=(1.2+9*emp)*n1*.55+(.5+2.6*emp)*n2;des*=fuerza*np.clip((f-1)/25,0,1)
    nz=1/np.sqrt(1+s*s);nx,ny=-gx*nz,gy*nz
    X,Y=np.meshgrid(np.arange(w)*px*.001+c0*.01,-r0*.01-np.arange(h)*px*.001)
    co=np.stack([X+nx*des*.001,Y+ny*des*.001,(f+nz*des)*.001],-1).astype(np.float32)
    o=malla(nombre,f*0,0,0,1,mat);o.data.vertices.foreach_set("co",co.ravel());o.data.update();return o,co,s
def _arbol(nombre,tipo,sem,mt):
    import bmesh
    r=np.random.default_rng(sem);b=bmesh.new()
    if tipo=="hoja":
        for q in range(3):
            a=bmesh.ops.create_icosphere(b,subdivisions=2,radius=1);c=np.array([r.normal(0,.28),r.normal(0,.28),1.15+r.uniform(-.25,.45)]) if q else np.array([0,0,1.15]);e=1 if q==0 else r.uniform(.5,.75)
            for v in a["verts"]:
                p=np.array(v.co);p=p*(1+r.normal(0,.13))*np.array([.62,.62,.95])*e+c;v.co=p*[1.15,1.15,.92]
    else:
        for q in range(4):
            R=.62*(1-q*.21);z0=.25+q*.52;a=bmesh.ops.create_cone(b,segments=9,radius1=R,radius2=.03,depth=.95,cap_ends=False)
            for v in a["verts"]:
                p=np.array(v.co);k=1+r.normal(0,.12);v.co=(p[0]*k,p[1]*k,p[2]+z0+.47+r.normal(0,.04))
    me=bpy.data.meshes.new(nombre);b.to_mesh(me);b.free();me.shade_smooth() if tipo=="hoja" else None
    o=bpy.data.objects.new(nombre,me);me.materials.append(mt);return o
def mat_arbol():
    m=bpy.data.materials.new("arbol");n,l=nodos(m);b=n["Principled BSDF"];b.inputs["Roughness"].default_value=.8;b.inputs["Specular IOR Level"].default_value=.15
    at=n.new("ShaderNodeAttribute");at.attribute_type='INSTANCER';at.attribute_name="tono";g=n.new("ShaderNodeTexCoord");sx=n.new("ShaderNodeSeparateXYZ");l.new(g.outputs["Object"],sx.inputs[0])
    mr=n.new("ShaderNodeMapRange");mr.inputs["From Min"].default_value=.2;mr.inputs["From Max"].default_value=2.1;mr.inputs["To Min"].default_value=.55;mr.inputs["To Max"].default_value=1.35;l.new(sx.outputs["Z"],mr.inputs[0])
    v=n.new("ShaderNodeVectorMath");v.operation='SCALE';l.new(at.outputs["Vector"],v.inputs[0]);l.new(mr.outputs[0],v.inputs["Scale"]);l.new(v.outputs[0],b.inputs["Base Color"]);niebla(m);return m
def bosque(co,s,r0,c0,k,centros,radio,sep=.0062,maxn=600000,sem=4,vista=None):
    """arboles donde el satelite ve bosque, cerca del recorrido de la camara (centros en km)"""
    from PIL import Image
    Image.MAX_IMAGE_PIXELS=None
    B=np.load(S+"/bosque.npy");T=np.asarray(Image.open(S+"/tex_h.png").convert("RGB")).astype(np.float32)/255
    h,w=co.shape[:2];r=np.random.default_rng(sem);x0,y0=c0*.01,-r0*.01;An,Al=(w-1)*.01/k,(h-1)*.01/k;nn=int(An*Al/sep**2)
    P=r.uniform(0,1,(nn,2))*[An,Al];C=np.array([(c[0],c[1]) for c in centros]);Q=np.stack([P[:,0]+x0,y0-P[:,1]],1);d=np.full(nn,9.)
    for c in C: d=np.minimum(d,np.hypot(*(Q-c).T))
    ok=d<radio*r.uniform(.7,1,nn);P=P[ok];d=d[ok];fi=np.clip((P[:,1]/.01).astype(int)+r0,0,B.shape[0]-1);cj=np.clip((P[:,0]/.01).astype(int)+c0,0,B.shape[1]-1);u=B[fi,cj]>r.uniform(.15,.75,len(P));P,fi,cj,d=P[u],fi[u],cj[u],d[u]
    if len(P)>maxn: q=r.permutation(len(P))[:maxn];P,fi,cj,d=P[q],fi[q],cj[q],d[q]
    i=np.clip((P[:,1]*100*k).astype(int),0,h-1);j=np.clip((P[:,0]*100*k).astype(int),0,w-1);p=co[i,j];alt=p[:,2]*1000
    con0=r.uniform(0,1,len(p))<.30;tam=r.uniform(.0036,.0066,len(p))*np.clip(1.25-alt/1100,.45,1.1);col=T[fi,cj]*1.35*r.uniform(.72,1.35,len(p))[:,None]*np.stack([r.uniform(.85,1.25,len(p)),np.ones(len(p)),r.uniform(.7,1,len(p))],1)
    col=np.clip(col,0,1)**2.2;lu=col@np.array([.3,.59,.11]);meta=np.array([.030,.062,.014])*(.55+1.1*np.clip(lu/.05,0,1.6))[:,None]*np.stack([r.uniform(.8,1.45,len(p)),np.ones(len(p)),np.ones(len(p))],1)*r.uniform(.7,1.25,len(p))[:,None];col=.35*col*.7+.65*meta;col[con0]*=[.55,.68,.75]
    me=bpy.data.meshes.new("puntos");me.vertices.add(len(p));p=p.copy();p[:,2]-=tam*.15;me.vertices.foreach_set("co",p.astype(np.float32).ravel())
    a=me.attributes.new("tono","FLOAT_VECTOR","POINT");a.data.foreach_set("vector",col.astype(np.float32).ravel());a=me.attributes.new("tam","FLOAT","POINT");a.data.foreach_set("value",tam.astype(np.float32))
    a=me.attributes.new("giro","FLOAT","POINT");a.data.foreach_set("value",r.uniform(0,6.28,len(p)).astype(np.float32));a=me.attributes.new("cual","INT","POINT");con=con0.astype(np.int32);a.data.foreach_set("value",(con*3+r.integers(0,3,len(p))).astype(np.int32));me.update()
    o=bpy.data.objects.new("bosque",me);bpy.context.collection.objects.link(o);mt=mat_arbol();col_=bpy.data.collections.new("modelos")
    for q in range(6): col_.objects.link(_arbol("a%d"%q,"hoja" if q<3 else "pino",q,mt))
    g=bpy.data.node_groups.new("siembra","GeometryNodeTree");g.interface.new_socket("G",in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket("G",in_out='OUTPUT',socket_type='NodeSocketGeometry');N=g.nodes;L=g.links
    I=N.new("NodeGroupInput");O=N.new("NodeGroupOutput");ip=N.new("GeometryNodeInstanceOnPoints");ci=N.new("GeometryNodeCollectionInfo");ci.inputs["Collection"].default_value=col_;ci.inputs["Separate Children"].default_value=True;ci.inputs["Reset Children"].default_value=True
    def attr(nom,t):
        a=N.new("GeometryNodeInputNamedAttribute");a.data_type=t;a.inputs["Name"].default_value=nom;return [x for x in a.outputs if x.enabled and x.name=="Attribute"][0]
    cv=N.new("ShaderNodeCombineXYZ");L.new(attr("giro","FLOAT"),cv.inputs[2]);er=N.new("FunctionNodeEulerToRotation");L.new(cv.outputs[0],er.inputs[0])
    L.new(I.outputs[0],ip.inputs["Points"]);L.new(ci.outputs[0],ip.inputs["Instance"]);ip.inputs["Pick Instance"].default_value=True;L.new(attr("cual","INT"),ip.inputs["Instance Index"]);L.new(er.outputs[0],ip.inputs["Rotation"]);L.new(attr("tam","FLOAT"),ip.inputs["Scale"]);L.new(ip.outputs[0],O.inputs[0])
    o.modifiers.new("s","NODES").node_group=g;print("arboles",len(p),flush=True);return o
