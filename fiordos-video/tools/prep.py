import numpy as np
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
d=np.load("geir_dem.npy");t=np.load("geir_tci.npy").transpose(1,2,0).astype(np.float32)/255
lab,n=nd.label(d<1.2);sz=nd.sum_labels(np.ones_like(d),lab,range(1,n+1))
mar=np.isin(lab,1+np.nonzero(sz>30000)[0]);mar=nd.binary_opening(nd.binary_fill_holes(mar),iterations=1)
z=nd.gaussian_filter(np.maximum(d,1.5),.7)
dist=nd.distance_transform_edt(mar)*10
fondo=-(270*(1-np.exp(-(dist/170)**1.3)))
np.save("mar.npy",mar);np.save("z_seco.npy",np.where(mar,fondo,z).astype(np.float32))
np.save("z.npy",np.where(mar,-6-np.minimum(dist,200)*.1,z).astype(np.float32))
# textura: quitar sobrecorreccion topografica (verdes neon / cian), curva suave
L=t@[.3,.59,.11];s=t.max(2)-t.min(2)
big=np.stack([nd.gaussian_filter(t[...,k],6) for k in range(3)],2)
neon=np.clip((t[...,1]-t[...,0]-.10)/.12,0,1)*(L>.22)
cian=np.clip((t[...,2]-t[...,0]-.08)/.12,0,1)*(L>.2)
m=np.clip(neon+cian,0,1)[...,None];m=nd.gaussian_filter(m,(1,1,0))
veg=np.array([.085,.125,.055])*(1+.9*(L[...,None]-.3))
u=t*(1-m)+m*veg*1.05
Lu=(u@[.3,.59,.11])[...,None];u=Lu+(u-Lu)*.82
u=np.clip(u,0,1);u=np.where(u>.72,.72+(u-.72)*.55,u);u[...,0]*=1.03;u[...,2]*=.97
u[mar]=[.03,.10,.13]
Image.fromarray((np.clip(u,0,1)*255).astype(np.uint8)).save("tex.png")
r,c=2239,1700;Image.fromarray((np.clip(u[r-450:r+450,c-600:c+600],0,1)*255).astype(np.uint8)).save("chk.jpg")
print(mar.mean())
