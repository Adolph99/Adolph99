"""posicion en pantalla de cada etiqueta 3D, sin renderizar: etq/<escena>.json = [ [texto,dx,dy,[[u,x,y]...]] ]"""
import sys;esc_=sys.argv[1];sys.argv=['x'];exec(open('escenas.py').read().split('if __name__')[0])
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
R=1/.55
# texto, punto 3D, u inicial, u final, desplazamiento del texto en px (540x960); '|' = salto de linea
ET=dict(
 noruega=[("Geirangerfjord",(54.95,-106.12,0),.72,1,70,-90)],
 lija=[("Valle de río:|forma de V",(0,0,.32),.02,.20,40,-200),("Hielo",(-.55,0,.75),.32,.62,-90,-190),("El hielo raspa|el fondo",(.35,0,-.40),.50,.80,95,-265),("Valle en|forma de U",(-.2,0,-.60),.84,1,-60,-270)],
 sogne_mapa=[("Salida al mar",(21.72,-69.60,0),.0,.35,40,-110),("Tierra adentro",(163.5,-27.6,0),.72,1,-70,-90)],
 sogne_corte=[("Fondo: unos|1.300 m",(4,0,-1.30*R),.10,.225,-30,-300),("Umbral: 100–200 m|de agua",(.18,0,-.165*R),.255,.335,60,-215),("Hielo grueso",(3.5,0,.1),.52,.80,30,-190),("Más delgado|en la costa",(.75,0,.25),.60,.80,0,-200),("Más de 1 km|bajo el mar",(3.2,0,-1.25*R),.90,1,20,-290)],
 colgados=[("Glaciar principal",(-.75,0,1.15),.05,.30,-40,-170),("Glaciar pequeño",(2.0,2.7,1.62),.09,.32,-20,-190),("Valle principal",(-.75,0,-1.0),.54,.665,-20,-330),("Valle colgado",(.50,2.72,.66),.70,.98,20,-200)],
 aknes=[("Grieta","grieta",.40,.98,-60,-120),("Ladera inestable","zona",.60,.98,90,-200)],
 ola=[("Åknes",(10.0,-14.3,.35),.02,.40,-40,-110),("Geiranger",(21.35,-23.27,.03),.45,1,-30,-120)],
 tafjord=[("Derrumbe",(30.6,-5.2,.25),.02,.42,40,-110)],
 dalsnibba=[("Geiranger",(21.35,-23.27,.05),.25,1,60,-110)],
 harina=[("Polvo de roca|en el agua",(.2,-1.5,.2),.03,.27,60,-260),("Luz del sol","rayo:8:.35",.40,1,60,-90),("Azules y verdes|vuelven a tus ojos","rayo:14:.42",.62,1,-10,-130),("Los rojos|se absorben","rayo:7:.9",.68,1,20,110)],
 skagefla=[("250 m","alto",.60,1,110,-70),("Skageflå","casa",.12,.98,60,-120)],
)[esc_]
sc=limpia();sc.render.resolution_x,sc.render.resolution_y=540,960
setz=lambda *a,**k:None
f,d=ESC[esc_];f=f();Bloque.pon=lambda *a,**k:None
def ancla(p):
    if not isinstance(p,str): return Vector(p)
    if p.startswith("rayo:"):
        _,k,q=p.split(":");c=[o for o in bpy.data.objects if o.type=='CURVE'][int(k)].data.splines[0];c=c.points if len(c.points) else c.bezier_points;return Vector(c[0].co[:3]).lerp(Vector(c[-1].co[:3]),float(q))
    o=[o for o in bpy.data.objects if o.name.startswith(p)][0]
    if o.type=='CURVE': q=[Vector(x.co[:3]) for x in o.data.splines[0].points] or [x.co for x in o.data.splines[0].bezier_points];return sum(q,Vector())/len(q)
    n=len(o.data.vertices);co=np.empty(n*3,np.float32);o.data.vertices.foreach_get("co",co);co=co.reshape(-1,3)
    if p=="zona":
        X0=co[co[:,2]>0.05];c=np.median(X0,0);return Vector([float(v) for v in co[np.argmin(((co-c)**2).sum(1))]])
    return Vector([float(v) for v in co.mean(0)])
sal=[];A=[ancla(e[1]) for e in ET];cam=sc.camera;L=[[] for _ in ET]
for k in range(301):
    u=k/300;f(u,u*d);bpy.context.view_layer.update()
    for e,p,l in zip(ET,A,L):
        if e[2]-.01<=u<=e[3]+.01: v=w2c(sc,cam,p);l.append([u,round(v.x*540,2),round((1-v.y)*960,2),round(v.z,3)])
for e,l in zip(ET,L):
    print(esc_,e[0],"ini",l[0][1:],"mitad",l[len(l)//2][1:3],"fin",l[-1][1:]);sal.append([e[0],e[4],e[5],[x[:3] for x in l]])
os.makedirs("etq",exist_ok=True);json.dump(sal,open(f"etq/{esc_}.json","w"),ensure_ascii=False)
