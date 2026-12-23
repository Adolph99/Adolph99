"""terreno real alrededor de la zona de Geiranger (90 m) para que no se vea el borde del modelo"""
from geo import *
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
B0=(385000,6873000,430000,6910000);res=100;mg=(45000,40000,45000,45000);B=(B0[0]-mg[0],B0[1]-mg[1],B0[2]+mg[2],B0[3]+mg[3])
d=dem(9,B,"EPSG:32632",res);H,W=d.shape;r0,c0=mg[3]//res,mg[0]//res;h,w=370,450
Z=np.load("z.npy");M=np.load("mar.npy")
G=np.asarray(Image.open("tex_h.png").convert("RGB").resize((w,h),Image.BOX))/255.;mk=np.asarray(Image.fromarray((M*255).astype(np.uint8)).resize((w,h),Image.BOX))>20
g=np.hypot(*np.gradient(nd.gaussian_filter(d,.7),res));dn=d[r0:r0+h,c0:c0+w];ok_=~mk&(dn>8)
def ind(dd,gg): return np.clip(dd/60,0,31).astype(int)*6+np.clip(gg/.16,0,5).astype(int)
gi=g[r0:r0+h,c0:c0+w];T=np.zeros((192,3));I=ind(dn,gi)
for k in range(192):
    m=ok_&(I==k)
    if m.sum()>60: T[k]=np.median(G[m],0)
    elif k>=6: T[k]=T[k-6]
T=nd.gaussian_filter1d(T.reshape(32,6,3),1.0,axis=0).reshape(-1,3)
rng=np.random.default_rng(3);n=nd.gaussian_filter(rng.normal(size=(H,W)),2.2);n/=n.std()
o=T[ind(np.clip(d+n*80,0,1700),g)];o=nd.gaussian_filter(o,(.8,.8,0));lap=nd.gaussian_filter(d,1)-nd.gaussian_filter(d,6);o=o*np.clip(1+lap/260,.62,1.25)[...,None]
def rd(u):
    try:
        with rasterio.open("/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/32/V/"+u+"/TCI.tif") as f: return u,f.read(window=from_bounds(*B,f.transform),boundless=True,fill_value=0,out_shape=(3,H,W)).transpose(1,2,0).astype(np.float32)/255
    except Exception: return u,None
L=[f"{t}/2021/7/S2{s}_32V{t}_20210725_{v}_L2A" for t in ["LP","MP","LQ","MQ","KP","NP","NQ","KQ"] for s in "BA" for v in (1,0)]+["MP/2025/8/S2C_32VMP_20250825_0_L2A"]
S=np.zeros((H,W,3),np.float32);pes=np.zeros((H,W),np.float32);ref=np.zeros((H,W,3),np.float32);R=G.copy();R[mk]=0;ref[r0:r0+h,c0:c0+w]=R
fuera=np.ones((H,W),bool);fuera[r0:r0+h,c0:c0+w]=False
with cf.ThreadPoolExecutor(8) as ex: A=[(u,a) for u,a in ex.map(rd,L) if a is not None]
for u,a in A:
    v=nd.binary_erosion(a.max(2)>0,iterations=4);nub=(a.min(2)>.75)&(d<1100);print(u,round(float(v.mean()),3),"nubes",round(float((nub&v).sum()/max(1,v.sum())),3))
    if (nub&v).sum()/max(1,v.sum())>.06: continue
    v&=~nd.binary_dilation(nub,iterations=3)
    for k in range(3):
        ok=v&(ref[...,k]>0)&(d>8)
        if ok.sum()>2000: a[...,k]*=np.clip(np.median(ref[...,k][ok])/max(.01,np.median(a[...,k][ok])),.6,1.6)
    q=np.clip(nd.distance_transform_edt(v)/25,0,1)*(1-pes);S+=a*q[...,None];pes+=q
o=np.clip(o,0,.8)*(1-pes[...,None])+np.clip(S,0,.9)
Lm=o@[.3,.59,.11];lago=nd.binary_opening((d>5)&(g<.02)&(Lm<.10));o[nd.binary_dilation(lago)]=[.13,.20,.22]
mar=d<=1.5;o[mar]=[.02,.06,.09];v=o.copy();v[r0:r0+h,c0:c0+w]=np.where(mk[...,None],[.02,.06,.09],G)
Image.fromarray((np.clip(v,0,1)*255).astype(np.uint8)).save("geix_tex.png");np.save("geix_z.npy",np.where(mar,-45,np.maximum(d,4)).astype(np.float32))
print(d.shape,"cubierto",pes.mean());Image.fromarray((np.clip(v,0,1)*255).astype(np.uint8)).save("h_x.jpg",quality=88)
# diferencia de altura en la union
zz=nd.zoom(Z[::10,::10],1,order=1)[:h,:w];e=np.r_[(zz-dn)[2,:],(zz-dn)[:,2],(zz-dn)[-3,:]];print("union m",np.percentile(e,[5,50,95]))
