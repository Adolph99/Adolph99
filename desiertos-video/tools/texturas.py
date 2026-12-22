"""Hornea las texturas del mapa: NASA Blue Marble + relieve (Terrain Tiles de AWS) + clima de Köppen (paquete kgc)."""
import numpy as np,sys,json
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,map_coordinates
from concurrent.futures import ThreadPoolExecutor
Image.MAX_IMAGE_PIXELS=None
D,K,O=sys.argv[1],sys.argv[2],sys.argv[3]   # datos, climatezones.rda, salida
N=8192
bm=Image.new('RGB',(N,N))
for y in range(4):
    for x in range(4): bm.paste(Image.open(f'{D}/bm/{x}_{y}.jpg'),(x*2048,y*2048))
def fila(y):
    r=np.zeros((256,N),np.float32)
    for x in range(32):
        a=np.asarray(Image.open(f'{D}/dem/{x}_{y}.png').convert('RGB')).astype(np.float32); r[:,x*256:x*256+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
    return r
with ThreadPoolExecutor(4) as e: H=np.concatenate(list(e.map(fila,range(32))))
# tierra
im=Image.new('L',(N,N),0);d=ImageDraw.Draw(im)
px=lambda c:[((lo+180)/360*N,(1-np.arcsinh(np.tan(np.radians(max(-85.05,min(85.05,la)))))/np.pi)/2*N) for lo,la in c]
for f in json.load(open(f'{D}/tierra.geojson'))['features']:
    g=f['geometry'];P=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
    for p in P:
        d.polygon(px(p[0]),fill=255)
        for h in p[1:]: d.polygon(px(h),fill=0)
land=gaussian_filter(np.asarray(im).astype(np.float32)/255,.7)
lat=np.degrees(np.arctan(np.sinh(np.pi*(1-2*(np.arange(N)+.5)/N))))
cos=np.maximum(np.cos(np.radians(lat)),.18)[:,None].astype(np.float32)
# sombreado de relieve a tres escalas
def hs(s,ex):
    h=gaussian_filter(H,s) if s else H
    gy,gx=np.gradient(h); m=40075016/N*cos; gx=gx/m*ex; gy=gy/m*ex
    n=np.sqrt(gx*gx+gy*gy+1); L=np.array([-.55,-.6,.58]);L/=np.linalg.norm(L)
    return ((-gx*L[0]-gy*L[1]+L[2])/n).astype(np.float32)
with ThreadPoolExecutor(3) as e: a,b,c=e.map(lambda t:hs(*t),[(.6,9),(3,22),(12,45)])
S=.5*a+.32*b+.18*c; S=np.clip((S-.58)*1.15+.5,0,1)
elev=np.where(H>=0,.5+.5*np.sqrt(np.clip(H,0,7000)/7000),.5-.5*np.clip(-H,0,8000)/8000)
aux=np.stack([S,elev,land],-1); Image.fromarray((aux*255).astype(np.uint8)).save(f'{O}/aux.jpg',quality=92,subsampling=0)
bm.save(f'{O}/satelite.jpg',quality=92,subsampling=0)
# relieve para desplazar la malla
M=2048; h=np.clip(H,0,7000).reshape(M,4,M,4).mean((1,3)); h=gaussian_filter(h,.8)
Image.fromarray((np.sqrt(h/7000)*255).astype(np.uint8)).save(f'{O}/altura.png')
# clima
import rdata
z=rdata.read_rda(K)['climatezones']; G=np.zeros((3,360,720),np.float32)
i=((z.Lat.values+89.75)*2).round().astype(int);j=((z.Lon.values+179.75)*2).round().astype(int);k=z.Cls.astype(str).values
known=np.zeros((360,720),np.float32);known[i,j]=1
LA,LO=z.Lat.values,z.Lon.values
# Patagonia y Gran Cuenca: desiertos reconocidos que Köppen deja como estepa fría (BSk)
fr=(k=='BSk')&(((LA>-50)&(LA<-39)&(LO>-70.6)&(LO<-65))|((LA>37)&(LA<42)&(LO>-119.5)&(LO<-113)))
G[0,i,j]=np.isin(k,['BWh','BWk']);G[1,i,j]=np.isin(k,['Af','Am'])+.55*(k=='Aw')
G[2,i,j]=(k=='EF')&(z.Lat.values<-60)
la=np.degrees(np.arctan(np.sinh(np.pi*(1-2*(np.arange(M)+.5)/M))));lo=(np.arange(M)+.5)/M*360-180
yy,xx=np.meshgrid((la+89.75)*2,(lo+179.75)*2,indexing='ij');m=[]
FR=np.zeros((360,720),np.float32);FR[i,j]=fr;FR=gaussian_filter(FR,1.5)*1.05
w=gaussian_filter(known,.6)+1e-3
rng=np.random.default_rng(3);ns=sum(gaussian_filter(rng.standard_normal((M,M)),s)*s for s in(2,5,11))*.05
for q in range(3):
    B=gaussian_filter(G[q],.6)/w
    if q==0: B=np.maximum(B,FR)
    g=map_coordinates(B,[yy+ns*4,xx+np.roll(ns,300)*4],order=1,mode='nearest')
    m.append(np.clip((g-.28)/.35,0,1) if q!=1 else np.clip((g-.2)/.6,0,1))
Image.fromarray((np.stack(m,-1)*255).astype(np.uint8)).save(f'{O}/clima.png')
