import bpy,sys,numpy as np,json,time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
S,out,W,H,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
HM=15.0; DM=46200.; ELEV=50; t0=time.time()
z=np.load(S+'/data/cells.npz'); m=z['d']>1.0
v=z['v'][m]/100; d=z['d'][m]; h=d/DM*HM
n=len(d); tall=np.where(d>60)[0]; q=len(tall)
co=np.zeros((n*6+q*6,3),'f4')
co[:n*6,:2]=v.reshape(-1,2); co[:n*6,2]=np.repeat(h,6)
co[n*6:,:2]=v[tall].reshape(-1,2)
top=np.arange(n*6).reshape(n,6)
a=np.arange(6); b=(a+1)%6
B=n*6+np.arange(q)[:,None]*6; T=tall[:,None]*6
wall=np.stack([B+a,B+b,T+b,T+a],-1).reshape(-1,4)
bpy.ops.wm.read_factory_settings(use_empty=True)
me=bpy.data.meshes.new('p'); me.vertices.add(len(co)); me.vertices.foreach_set('co',co.ravel())
loops=np.concatenate([top.ravel(),wall.ravel()]).astype('i4')
st=np.concatenate([np.arange(n)*6,n*6+np.arange(len(wall))*4]).astype('i4')
me.loops.add(len(loops)); me.loops.foreach_set('vertex_index',loops)
me.polygons.add(len(st)); me.polygons.foreach_set('loop_start',st)
me.update(calc_edges=True); me.shade_flat()
sc=bpy.context.scene
ob=bpy.data.objects.new('p',me); sc.collection.objects.link(ob)
lin=lambda hx:[((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(hx[i:i+2],16)/255 for i in(0,2,4))]+[1]
def mat(name): 
    M=bpy.data.materials.new(name); M.use_nodes=True; nt=M.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); s=nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(s.outputs[0],o.inputs[0]); return M,nt,s
M,nt,s=mat('pop')
g=nt.nodes.new('ShaderNodeNewGeometry'); x=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'],x.inputs[0])
dv=nt.nodes.new('ShaderNodeMath'); dv.operation='DIVIDE'; dv.inputs[1].default_value=HM; nt.links.new(x.outputs['Z'],dv.inputs[0])
pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=.35; pw.use_clamp=True; nt.links.new(dv.outputs[0],pw.inputs[0])
cr=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(pw.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],s.inputs[0])
ramp=[(0.02,'FBF1EE'),(.06,'E9E3F1'),(.13,'C6C1EA'),(.24,'A9A0E0'),(.38,'C48FDC'),(.55,'F08FCB'),(.75,'FF5FA8'),(1,'E8206F')]
e=cr.color_ramp.elements
while len(e)<len(ramp): e.new(.5)
for i,(p,c) in enumerate(ramp): e[i].position=p; e[i].color=lin(c)
me.materials.append(M)
bpy.ops.mesh.primitive_plane_add(size=1500,location=(0,0,-.01)); pl=bpy.context.object
P,_,s=mat('pl'); s.inputs[0].default_value=lin('FFF6F0'); pl.data.materials.append(P)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
su=bpy.data.lights.new('s','SUN'); su.energy=1.6; su.angle=np.radians(6); so=bpy.data.objects.new('s',su); sc.collection.objects.link(so)
so.rotation_euler=Vector((-.62,-.38,.9)).to_track_quat('Z','Y').to_euler()  # sol del noroeste
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=177; cam.clip_end=2000
c=bpy.data.objects.new('c',cam); sc.collection.objects.link(c); sc.camera=c
el=np.radians(ELEV); dr=Vector((0,-np.cos(el),np.sin(el))); c.location=Vector((6.6,7.5,0))+dr*400; c.rotation_euler=dr.to_track_quat('Z','Y').to_euler()
r=sc.render; r.engine='CYCLES'; r.resolution_x=W; r.resolution_y=H
cy=sc.cycles; cy.samples=spp; cy.use_denoising=True; cy.max_bounces=3; cy.diffuse_bounces=2; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03
r.use_persistent_data=False; sc.view_settings.view_transform='Raw'
r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='32'; r.filepath=out
bpy.context.view_layer.update()
C=json.load(open(S+'/src/cities.json')); L={}
R=6371.007;l0,p0=np.radians(55),np.radians(28)
for k,(lon,lat) in C.items():
    j=np.where((abs(z['lon']-lon)<.5)&(abs(z['lat']-lat)<.45))[0]; j=j[np.argmax(z['d'][j])]
    x,y=z['v'][j].mean(0)/100; hh=float(z['d'][j])/DM*HM
    a=w2c(sc,c,Vector((x,y,hh)));b=w2c(sc,c,Vector((x,y,0)))
    L[k]=[a.x,1-a.y,b.x,1-b.y,float(z['d'][j])]
json.dump(L,open(out+'.json','w'))
print('malla',time.time()-t0,flush=True)
bpy.ops.render.render(write_still=True); print('total',time.time()-t0)
