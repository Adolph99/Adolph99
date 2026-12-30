"""Texturas del disco/globo. Uso: python3 tools/texturas.py CARPETA (con bm.png de tools/baja_nasa.py, package/ de world-atlas y ref_mundo.jpg)
mundo8.jpg (color, 8192×4096) · seco.jpg (planeta sin agua) · masc.png (R tierra, G Latinoamérica) · alturas.bin (int16 1024×512) · peru.json (frontera)"""
import sys,json,numpy as np,cv2
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None; T=sys.argv[1]; O='public/datos/'
bm=np.asarray(Image.open(T+'/bm.png')).astype(np.float32); W,H=8192,4096
m=np.asarray(Image.open(T+'/ref_mundo.jpg')).astype(np.float32); y0=round(5/180*H); m=cv2.resize(m,(W,H-2*y0),interpolation=cv2.INTER_AREA)
def topo(f,obj,ids=None):
    d=json.load(open(f'{T}/package/{f}')); s,t=d['transform']['scale'],d['transform']['translate']; A=[]
    for a in d['arcs']: c=np.cumsum(np.array(a),0); A.append(c*s+t)
    def anillo(r): return np.concatenate([(A[i] if i>=0 else A[~i][::-1])[(k>0):] for k,i in enumerate(r)])
    for g in d['objects'][obj].get('geometries',[d['objects'][obj]]):
        if ids and g.get('id') not in ids: continue
        for p in ([g['arcs']] if g['type']=='Polygon' else g.get('arcs',[])): yield g.get('id'),[anillo(r) for r in p]
def pinta(it,w,h):
    im=Image.new('L',(w*2,h*2)); d=ImageDraw.Draw(im); f=lambda r:[((x+180)/360*w*2,(90-y)/180*h*2) for x,y in r]
    def des(r):  # desenrolla los anillos que cruzan el antimeridiano; si rodean el polo sur, se cierran por él
        r=np.array(r); r[:,0]=np.degrees(np.unwrap(np.radians(r[:,0])))
        return np.vstack([r,[r[-1,0],-91],[r[0,0],-91]]) if abs(r[-1,0]-r[0,0])>180 else r
    for _,p in it:
        for q,v in [(p[0],255)]+[(q,0) for q in p[1:] if len(q)>3]:
            q=des(q)
            for o in (-360,0,360):
                if q[:,0].max()+o>-180 and q[:,0].min()+o<180: d.polygon(f(q+[o,0]),fill=v)
    return np.asarray(im.resize((w,h),Image.LANCZOS)).astype(np.float32)/255
tierra=pinta(topo('land-10m.json','land'),W,H); tierra[-int(H*5/180):]=np.maximum(tierra[-int(H*5/180):],1)
LA='484 320 084 340 222 558 188 591 170 862 328 740 076 218 604 068 600 858 032 152 192 214 332'.split()
lat=pinta(topo('countries-10m.json','countries',LA),4096,2048)
# casquetes: mar ártico con la misma paleta; Antártida igualada en color con el mapa ya tratado
L=bm@np.array([.3,.55,.15],np.float32); MAR=np.array([[3,15,35],[5,21,46],[8,30,60],[13,45,80],[20,62,98],[28,81,117],[44,108,138]],np.float32); LU=[2,8,18,32,50,68,110]
full=np.dstack([np.interp(L,LU,MAR[:,i]) for i in range(3)]).astype(np.float32); hielo=bm*np.array([1.0,1.0,1.02],np.float32)*.93
full[H//2:]=hielo[H//2:]; c=y0
g=full.copy(); g[c:H-c]=m
for a,b,s in ((c,c+60,1),(H-c-60,H-c,-1)):
    k=np.linspace(0,1,60,dtype=np.float32)[:,None,None]; k=k if s>0 else k[::-1]
    ref=full[a:b]+(m[(a-c):(b-c)].mean((0,1))-full[a:b].mean((0,1))); g[a:b]=ref*(1-k)+m[(a-c):(b-c)]*k
g[:c]+=(m[:60].mean((0,1))-full[c:c+60].mean((0,1))); g[H-c:]+=(m[-60:].mean((0,1))-full[H-c-60:H-c].mean((0,1)))
u=np.tile(g[:c+90,::4],(1,3,1)); u=cv2.blur(cv2.blur(u,(1201,9)),(1201,9))[:,W//4:W//2]; u=cv2.resize(u,(W,c+90)); k=np.clip((c+80-np.arange(c+90))/110,0,1).astype(np.float32)[:,None,None]; k=k*k*(3-2*k); g[:c+90]=g[:c+90]*(1-k)+u*k  # polo norte sin anillos
g[H-c:]=cv2.blur(g[H-c:],(301,5))
Image.fromarray(np.clip(g,0,255).astype(np.uint8)).save(O+'mundo8.jpg',quality=90,subsampling=0)
# sin agua: fondo marino en tonos de barro con el relieve de la batimetría; tierra reseca
g2=cv2.resize(g,(4096,2048),interpolation=cv2.INTER_AREA); t2=cv2.resize(tierra,(4096,2048),interpolation=cv2.INTER_AREA)[...,None]; l=g2@np.array([.3,.55,.15],np.float32)
ln=l-cv2.GaussianBlur(l,(0,0),12); SE=np.array([[52,42,36],[78,62,50],[108,87,68],[140,115,90],[172,146,116],[196,172,140]],np.float32)
base=np.clip(l+ln*1.2,0,140); fo=np.dstack([np.interp(base,[8,22,38,58,82,115],SE[:,i]) for i in range(3)])
ti=l[...,None]*.55+g2*.45; ti=ti*np.array([1.12,.98,.80],np.float32)+np.array([10,6,2],np.float32); hi=np.clip((l-140)/40,0,1)[...,None]; ti=ti*(1-hi)+g2*hi
Image.fromarray(np.clip(ti*t2+fo*(1-t2),0,255).astype(np.uint8)).save(O+'seco.jpg',quality=90,subsampling=0)
Image.fromarray(np.dstack([np.clip(t2[...,0]*255,0,255),np.clip(cv2.GaussianBlur(lat,(0,0),1)*255,0,255),np.zeros_like(lat)]).astype(np.uint8)).save(O+'masc.png')
h=np.fromfile(T+'/ref_h.bin','<i2').reshape(-1,1000).astype(np.float32); hh=np.zeros((512,1024),np.float32); a=round(5/180*512); hh[a:512-a]=cv2.resize(h,(1024,512-2*a)); hh[:a]=hh[a]; hh[512-a:]=2800; cv2.GaussianBlur(hh,(0,0),.7).astype('<i2').tofile(O+'alturas.bin')
P=max((p[0] for _,p in topo('countries-10m.json','countries',['604'])),key=len); json.dump([[round(float(x),3),round(float(y),3)] for x,y in P[::4]],open(O+'peru.json','w')); print('peru',len(P),P.min(0),P.max(0),'alturas',h.shape)
