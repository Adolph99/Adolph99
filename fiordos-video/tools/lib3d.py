import bpy, numpy as np, math, os
from mathutils import Vector
S=os.path.dirname(os.path.abspath(__file__))
E0,N1=385000,6910000
def rc(r,c,z=0): return Vector((c*.01, -r*.01, z*.001))   # km
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.cycles.samples=int(os.environ.get('SPP','8'));sc.cycles.use_adaptive_sampling=False
    sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.denoising_prefilter='NONE'
    sc.cycles.max_bounces=int(os.environ.get('REB','4'));sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2;sc.cycles.transmission_bounces=2
    sc.render.use_persistent_data=os.environ.get("PERS","1")=="1";sc.cycles.debug_use_compact_bvh=True
    if os.environ.get('RAPIDO'):
        sc.cycles.use_fast_gi=True;sc.cycles.fast_gi_method='REPLACE';sc.cycles.ao_bounces=1;sc.cycles.ao_bounces_render=1
    sc.render.resolution_x,sc.render.resolution_y=960,540
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.28
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95
    return sc
def malla(nombre,z,x0,y0,px,mat,tex=None):
    """z en m; x0,y0 km de la esquina NO; px km"""
    h,w=z.shape;X,Y=np.meshgrid(np.arange(w)*px+x0,y0-np.arange(h)*px)
    co=np.stack([X,Y,z*.001],-1).astype(np.float32).reshape(-1,3)
    i=np.arange(h*w).reshape(h,w);f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    me=bpy.data.meshes.new(nombre);me.vertices.add(len(co));me.vertices.foreach_set("co",co.ravel())
    me.loops.add(f.size);me.loops.foreach_set("vertex_index",f.ravel().astype(np.int32))
    me.polygons.add(len(f));me.polygons.foreach_set("loop_start",np.arange(0,f.size,4,dtype=np.int32))
    me.update(calc_edges=True);me.shade_smooth()
    o=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(o);me.materials.append(mat);return o
def nodos(m):
    try: m.use_nodes=True
    except Exception: pass
    return m.node_tree.nodes,m.node_tree.links
def mat_terreno(img,ext=(0,-37,45,37),bump=True,ao=None):
    """ext: x0,y0(sur),ancho,alto km del mapa de textura, proyeccion cenital"""
    m=bpy.data.materials.new("terreno");n,l=nodos(m);b=n["Principled BSDF"]
    b.inputs["Roughness"].default_value=.95;b.inputs["Specular IOR Level"].default_value=.1
    g=n.new("ShaderNodeNewGeometry");mp=n.new("ShaderNodeMapping");im=n.new("ShaderNodeTexImage")
    im.image=bpy.data.images.load(img);im.interpolation='Cubic';im.extension='EXTEND'
    mp.inputs["Scale"].default_value=(1/ext[2],1/ext[3],0);mp.inputs["Location"].default_value=(-ext[0]/ext[2],-ext[1]/ext[3],0)
    l.new(g.outputs["Position"],mp.inputs["Vector"]);l.new(mp.outputs[0],im.inputs["Vector"])
    # roca procedural en las paredes: detalle que el satelite (10 m) no tiene
    ns=n.new("ShaderNodeTexNoise");ns.inputs["Scale"].default_value=16;ns.inputs["Detail"].default_value=9;ns.inputs["Roughness"].default_value=.68
    st=n.new("ShaderNodeMapping");st.inputs["Scale"].default_value=(1,1,.45);l.new(g.outputs["Position"],st.inputs["Vector"]);l.new(st.outputs[0],ns.inputs["Vector"])
    rr=n.new("ShaderNodeMapRange");rr.inputs["From Min"].default_value=.3;rr.inputs["From Max"].default_value=.7;rr.inputs["To Min"].default_value=.95;rr.inputs["To Max"].default_value=2.0;l.new(ns.outputs[0],rr.inputs[0])
    vm=n.new("ShaderNodeVectorMath");vm.operation='SCALE';BR=1.55;l.new(im.outputs["Color"],vm.inputs[0]);
    fb=n.new("ShaderNodeTexImage");fb.image=bpy.data.images.load(S+"/tx/bosque.jpg",check_existing=True);fb.projection='BOX';fb.projection_blend=.3;fq=n.new("ShaderNodeMapping");fq.inputs["Scale"].default_value=(4.5 if bump else .05,)*3;l.new(g.outputs["Position"],fq.inputs[0]);l.new(fq.outputs[0],fb.inputs[0]);fw=n.new("ShaderNodeRGBToBW");l.new(fb.outputs[0],fw.inputs[0])
    fr=n.new("ShaderNodeMapRange");fr.inputs["From Min"].default_value=.02;fr.inputs["From Max"].default_value=.20;fr.inputs["To Min"].default_value=.55 if bump else 1;fr.inputs["To Max"].default_value=1.45 if bump else 1;l.new(fw.outputs[0],fr.inputs[0]);fx=n.new("ShaderNodeMath");fx.operation='MULTIPLY';l.new(fr.outputs[0],fx.inputs[0]);l.new(rr.outputs[0],fx.inputs[1]);l.new(fx.outputs[0],vm.inputs["Scale"])
    sx=n.new("ShaderNodeSeparateXYZ");l.new(g.outputs["Normal"],sx.inputs[0])
    sl=n.new("ShaderNodeMapRange");sl.inputs["From Min"].default_value=.84;sl.inputs["From Max"].default_value=.60;l.new(sx.outputs["Z"],sl.inputs[0])
    rk=n.new("ShaderNodeVectorMath");rk.operation='SCALE';
    def foto(ruta,esc):
        t=n.new("ShaderNodeTexImage");t.image=bpy.data.images.load(S+ruta,check_existing=True);t.projection='BOX';t.projection_blend=.3;q=n.new("ShaderNodeMapping");q.inputs["Scale"].default_value=(esc,)*3;l.new(g.outputs["Position"],q.inputs[0]);l.new(q.outputs[0],t.inputs[0]);return t
    f1=foto('/tx/roca.jpg',2.6);f2=foto('/tx/roca.jpg',.61);fm=n.new("ShaderNodeVectorMath");fm.operation='MULTIPLY';l.new(f1.outputs[0],fm.inputs[0]);l.new(f2.outputs[0],fm.inputs[1]);fk=n.new("ShaderNodeVectorMath");fk.operation='MULTIPLY';fk.inputs[1].default_value=(.98,.92,.84);l.new(fm.outputs[0],fk.inputs[0]);
    lu=n.new("ShaderNodeVectorMath");lu.operation='MULTIPLY_ADD';lu.inputs[1].default_value=(1.9,1.8,1.7);lu.inputs[2].default_value=(.30,.30,.30);l.new(im.outputs["Color"],lu.inputs[0]);fz=n.new("ShaderNodeVectorMath");fz.operation='MULTIPLY';l.new(fk.outputs[0],fz.inputs[0]);l.new(lu.outputs[0],fz.inputs[1]);l.new(fz.outputs[0],rk.inputs[0])
    l.new(rr.outputs[0],rk.inputs["Scale"])
    if ao:
        ai=n.new("ShaderNodeTexImage");ai.image=bpy.data.images.load(ao);ai.image.colorspace_settings.name='Non-Color';ai.extension='EXTEND';l.new(mp.outputs[0],ai.inputs["Vector"])
    mx=n.new("ShaderNodeMix");mx.data_type='VECTOR';ml=n.new("ShaderNodeMath");ml.operation='MULTIPLY';ml.inputs[1].default_value=.80 if bump else .35;l.new(sl.outputs[0],ml.inputs[0]);l.new(ml.outputs[0],mx.inputs["Factor"])
    a=[i for i in mx.inputs if i.type=='VECTOR' and i.enabled];l.new(vm.outputs[0],a[0]);l.new(rk.outputs[0],a[1])
    fin=[o for o in mx.outputs if o.type=='VECTOR' and o.enabled][0]
    if ao:
        vv=n.new("ShaderNodeVectorMath");vv.operation='SCALE';l.new(fin,vv.inputs[0]);l.new(ai.outputs[0],vv.inputs["Scale"]);fin=vv.outputs[0]
    l.new(fin,b.inputs["Base Color"])
    if bump:
        bp=n.new("ShaderNodeBump");bp.inputs["Strength"].default_value=.55;bp.inputs["Distance"].default_value=.02;l.new(ns.outputs[0],bp.inputs["Height"]);l.new(bp.outputs[0],b.inputs["Normal"])
    niebla(m);return m
def niebla(m,ini=5,fin=105,maxi=.985,col=(.55,.68,.80)):
    """perspectiva aerea dentro del material: mezcla con emision segun distancia a camara"""
    n,l=nodos(m);b=n["Principled BSDF"];o=n["Material Output"]
    cd=n.new("ShaderNodeCameraData");mr=n.new("ShaderNodeMapRange");mr.interpolation_type='SMOOTHERSTEP'
    mr.inputs["From Min"].default_value=ini-fin*.35;mr.inputs["From Max"].default_value=fin;mr.inputs["To Max"].default_value=maxi
    em=n.new("ShaderNodeEmission");em.inputs[0].default_value=(*col,1);em.inputs[1].default_value=.98
    mx=n.new("ShaderNodeMixShader");l.new(cd.outputs["View Distance"],mr.inputs[0]);l.new(mr.outputs[0],mx.inputs[0]);l.new(b.outputs[0],mx.inputs[1]);l.new(em.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o.inputs[0])
def mat_agua(col=(.010,.075,.085),escala=22,fuerza=.10):
    m=bpy.data.materials.new("agua");n,l=nodos(m);b=n["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1);b.inputs["Roughness"].default_value=.12;b.inputs["IOR"].default_value=1.33
    g=n.new("ShaderNodeNewGeometry");ns=n.new("ShaderNodeTexNoise");ns.noise_dimensions='4D';ns.inputs["Scale"].default_value=escala;ns.inputs["Detail"].default_value=6
    bp=n.new("ShaderNodeBump");bp.inputs["Strength"].default_value=fuerza;bp.inputs["Distance"].default_value=.01
    tc=n.new("ShaderNodeTexCoord");l.new(tc.outputs["Object"],ns.inputs["Vector"]);l.new(ns.outputs[0],bp.inputs["Height"]);l.new(bp.outputs[0],b.inputs["Normal"])
    m["ruido"]=ns.name;niebla(m);return m
def plano(nombre,cx,cy,w,h,z,mat):
    me=bpy.data.meshes.new(nombre);me.from_pydata([(cx-w/2,cy-h/2,z),(cx+w/2,cy-h/2,z),(cx+w/2,cy+h/2,z),(cx-w/2,cy+h/2,z)],[],[(0,1,2,3)])
    o=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(o);me.materials.append(mat);return o
def mat(nombre,col,rug=.7,em=0,alfa=1):
    m=bpy.data.materials.new(nombre);n,l=nodos(m);b=n["Principled BSDF"];b.inputs["Base Color"].default_value=(*col,1);b.inputs["Roughness"].default_value=rug;b.inputs["Alpha"].default_value=alfa
    if em: b.inputs["Emission Color"].default_value=(*col,1);b.inputs["Emission Strength"].default_value=em
    return m
def cielo(elev=28,az=215,fuerza=5.2,ambiente=.95,aerosol=1.0,relleno=2.9,**_):
    """cielo atmosferico fisico; el sol va aparte para tener sombra nitida"""
    w=bpy.data.worlds.new("w");bpy.context.scene.world=w
    n,l=nodos(w);bg=n.get("Background") or n.new("ShaderNodeBackground");ou=n.get("World Output") or n.new("ShaderNodeOutputWorld")
    sk=n.new("ShaderNodeTexSky");sk.sky_type='MULTIPLE_SCATTERING';sk.sun_disc=False;sk.sun_elevation=math.radians(elev);sk.sun_rotation=math.radians(az);sk.altitude=600;sk.aerosol_density=aerosol
    l.new(sk.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.115*ambiente/.95;
    lp=n.new("ShaderNodeLightPath");rl=n.new("ShaderNodeMapRange");base=.115*ambiente/.95;rl.inputs["To Min"].default_value=base*relleno;rl.inputs["To Max"].default_value=base;l.new(lp.outputs["Is Camera Ray"],rl.inputs[0]);l.new(rl.outputs[0],bg.inputs[1])   # relleno: mas luz de cielo en sombras sin quemar el fondo
    l.new(bg.outputs[0],ou.inputs[0])
    s=bpy.data.lights.new("sol",'SUN');s.energy=fuerza*.92;s.angle=math.radians(.9);s.color=(1,.90,.76) if elev>20 else (1,.72,.48);o=bpy.data.objects.new("sol",s);bpy.context.collection.objects.link(o)
    a,e=math.radians(az),math.radians(elev);d=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def camara(lente=28):
    c=bpy.data.cameras.new("cam");c.lens=lente;c.sensor_fit='HORIZONTAL';c.sensor_width=36;c.clip_start=.001;c.clip_end=500
    o=bpy.data.objects.new("cam",c);bpy.context.collection.objects.link(o);bpy.context.scene.camera=o;return o
def mira(cam,pos,obj):
    cam.location=pos;cam.rotation_euler=(Vector(obj)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def bruma(dist=60,col=(.62,.74,.84)):
    """niebla atmosferica en posproduccion: se guarda la profundidad aparte"""
    vl=bpy.context.view_layer;vl.use_pass_z=True
def suave(t): t=min(1,max(0,t));return t*t*t*(t*(6*t-15)+10)
def mezcla(a,b,t): return Vector(a).lerp(Vector(b),t)
