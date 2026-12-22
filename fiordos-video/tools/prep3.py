"""lagos menos saturados (tex_h.png) y terreno alrededor del Sognefjord para que no se vea el borde del mapa"""
from geo import *
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
l=np.load("lago.npy");t=np.asarray(Image.open("tex_h.png").convert("RGB")).astype(np.float32)
q=nd.gaussian_filter(l.astype(np.float32),1)[...,None];t=t*(1-q)+np.array([33,52,57])*q
Image.fromarray(np.clip(t,0,255).astype(np.uint8)).save("tex_h_.png");os.replace("tex_h_.png","tex_h.png")
# --- anillo exterior: 100 m, x 162..746? -> margen en km alrededor de (262000,6748000,446000,6846000)
B0=(262000,6748000,446000,6846000);mg=(90000,45000,110000,130000);B=(B0[0]-mg[0],B0[1]-mg[1],B0[2]+mg[2],B0[3]+mg[3]);res=100
d=dem(9,B,"EPSG:32632",res);H,W=d.shape;print(d.shape)
from rasterio.transform import from_bounds as fb
nt=np.load("nor_tex.npy");c=np.zeros((3,H,W),np.uint8)
reproject(nt,c,src_transform=from_origin(-150000,7950000,800,800),src_crs="EPSG:32632",dst_transform=from_origin(B[0],B[3],res,res),dst_crs="EPSG:32632",resampling=Resampling.cubic_spline)
c=c.transpose(1,2,0)/255.
s=np.asarray(Image.open("sog_tex_n.png").convert("RGB").resize((1840,980),Image.BOX))/255.
r0,c0=mg[3]//res,mg[0]//res;h,w=980,1840;din=d[r0:r0+h,c0:c0+w];cin=c[r0:r0+h,c0:c0+w]
tierra=din>5
# color por altura y pendiente aprendido del mapa bueno + tono del satelite grueso
g=np.hypot(*np.gradient(nd.gaussian_filter(d,.7),res));gi=g[r0:r0+h,c0:c0+w]
def ind(dd,gg): return np.clip(dd/60,0,31).astype(int)*6+np.clip(gg/.16,0,5).astype(int)
T=np.zeros((32*6,3))
for k in range(192):
    m=tierra&(ind(din,gi)==k)
    if m.sum()>200: T[k]=np.median(s[m],0)
    elif k>=6: T[k]=T[k-6]
T=nd.gaussian_filter1d(T.reshape(32,6,3),1.0,axis=0).reshape(-1,3)
rng=np.random.default_rng(3);n=nd.gaussian_filter(rng.normal(size=(H,W)),2.2);n/=n.std();n2=nd.gaussian_filter(rng.normal(size=(H,W)),9);n2/=n2.std()
o=T[ind(np.clip(d+n*70+n2*90,0,2500),g)];o=nd.gaussian_filter(o,(.8,.8,0))
lum=(c@[.3,.59,.11]);rel=np.clip(lum/np.median(lum[d>5]),.75,1.35);o=o*(nd.gaussian_filter(rel,4)**.4)[...,None]
o=o*(1+.10*n[...,None])
lap=nd.gaussian_filter(d,1)-nd.gaussian_filter(d,6);o=o*np.clip(1+lap/260,.62,1.25)[...,None]
# junto al mapa bueno, igualar el tono; dentro, copiarlo
dentro=np.zeros((H,W),bool);dentro[r0:r0+h,c0:c0+w]=True;o[r0:r0+h,c0:c0+w]=s
mar=d<=1.5;o[mar]=[.02,.06,.09];Image.fromarray((np.clip(o,0,.9)*255).astype(np.uint8)).save("sogx_tex.png")
z=np.where(mar,-25,np.maximum(d,4)).astype(np.float32);z[r0+2:r0+h-2,c0+2:c0+w-2]=-400;np.save("sogx_z.npy",z);np.save("sogx_B.npy",np.array(B))
Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).resize((W//3,H//3)).save("h_x.jpg",quality=90)
