"""posicion en pantalla de cada etiqueta 3D, sin renderizar: etq/<escena>.json = [ [texto,dx,dy,[[u,x,y]...]] ]"""
import sys;esc_=sys.argv[1];sys.argv=['x'];exec(open('escenas.py').read().split('if __name__')[0])
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
R=1/.55
# texto, punto 3D, u inicial, u final, desplazamiento del texto en px (540x960); '|' = salto de linea
ET=dict(
 noruega=[("Geirangerfjord",(54.95,-106.12,0),.55,1,120,-70)],
 lija=[("Valle de río: forma de V",(0,0,.32),.03,.21,190,-150),("Hielo",(-.3,0,.75),.24,.42,-190,-120),("El hielo raspa el fondo",(.55,0,-.42),.42,.74,300,-60),("Valle en forma de U",(-.2,0,-.60),.78,1,-330,-90)],
 sogne_mapa=[("Salida al mar",(19.1,-69.5,.1),.03,.36,30,-80),("Final del fiordo",(163.3,-27.6,.1),.80,1,-60,-70)],
 sogne_corte=[("Fondo: unos 1.300 m",(4,0,-1.30*R),.03,.21,60,-215),("Solo 100–200 m de agua",(.18,0,-.165*R),.27,.338,150,-190),("Hielo grueso",(4.4,0,.2),.53,.815,40,-175),("Más delgado en la costa",(.45,0,.12),.66,.815,-30,-190),("Más de 1 km bajo el mar",(3.6,0,-1.25*R),.90,1,60,-235)],
 colgados=[("Glaciar principal",(-.75,0,1.15),.13,.34,-250,-120),("Glaciar pequeño",(2.0,2.7,1.62),.25,.42,190,-80),("Valle principal",(-.75,0,-1.0),.52,.67,-290,-150),("Valle colgado",(.50,2.72,.66),.70,1,-150,-130)],
 aknes=[("Grieta","grieta",.36,1,-150,-70),("Ladera inestable","zona",.60,1,240,-60)],
 ola=[("Åknes",(10.0,-14.3,.35),.02,.40,-110,-60),("Geiranger",(21.35,-23.27,.03),.45,1,90,-90)],
 tafjord=[("Derrumbe",(30.2,-5.75,.05),.06,.44,90,-85)],
 dalsnibba=[("Geiranger",(21.35,-23.27,.05),.12,1,120,-100)],
 harina=[("Polvo de roca en el agua",(.9,-1.5,.2),.02,.27,250,-90),("Luz del sol","rayo:8:.35",.34,1,-190,-10),("Azules y verdes vuelven a tus ojos","rayo:14:.8",.66,1,140,-40),("Los rojos se absorben","rayo:15:.9",.70,1,260,40)],
 skagefla=[("250 m","alto",.62,1,-120,-20),("Skageflå","casa",.10,1,130,-80)],
).get(esc_,[])
sc=limpia();sc.render.resolution_x,sc.render.resolution_y=960,540
setz=lambda *a,**k:None;terreno_fino=lambda *a,**k:(None,np.zeros((2,2,3)),None);bosque=lambda *a,**k:None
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
cam=sc.camera
def pts(n): 
    o=[o for o in bpy.data.objects if o.name.split(".")[0]==n];return o
T_={}
if esc_=="sogne_mapa": T_["ruta"]=[Vector(x.co[:3]) for x in pts("ruta")[0].data.splines[0].points]
if esc_=="skagefla": T_["alto"]=[Vector(x.co[:3]) for x in pts("alto")[0].data.splines[0].points]+[Vector(pts("lado")[0].data.splines[0].points[1].co[:3])]
if esc_ in("aknes","sensores"):
    T_["grieta"]=[Vector(x.co[:3]) for x in pts("grieta")[0].data.splines[0].points]
    z=pts("zona")[0].data;n=len(z.vertices);co=np.empty(n*3,np.float32);z.vertices.foreach_get("co",co);co=co.reshape(-1,3);ys=np.unique(co[:,1]);w_=n//len(ys);co=co.reshape(-1,w_,3);co=co if co[0,0,1]>co[-1,0,1] else co[::-1];iz=[];de=[]
    for f_ in co[4:-4:3]:
        ok=np.nonzero(f_[:,2]>.06)[0]
        if len(ok): iz.append(Vector([float(v) for v in f_[ok[0]]]));de.append(Vector([float(v) for v in f_[ok[-1]]]))
    T_["zona"]=iz+de[::-1]
    T_["sensores"]=[o.location.copy() for o in pts("sensor")]
if esc_=="skagefla": T_["alto"]=T_["alto"]
sal=[];A=[ancla(e[1]) for e in ET];L=[[] for _ in ET];TR={k:[] for k in T_};pr=lambda p:(lambda v:[round(v.x*960,2),round((1-v.y)*540,2)])(w2c(sc,cam,p))
for k in range(301):
    u=k/300;f(u,u*d);bpy.context.view_layer.update()
    for e,p,l in zip(ET,A,L):
        if e[2]-.01<=u<=e[3]+.01: l.append([u]+pr(p))
    for q in T_: TR[q].append([pr(p) for p in T_[q]])
for e,l in zip(ET,L): print(esc_,e[0],"ini",l[0][1:],"mitad",l[len(l)//2][1:3],"fin",l[-1][1:]);sal.append([e[0],e[4],e[5],l])
os.makedirs("etq16",exist_ok=True);json.dump(dict(et=sal,tr=TR),open(f"etq16/{esc_}.json","w"),ensure_ascii=False);print({k:len(v[0]) for k,v in TR.items()})
