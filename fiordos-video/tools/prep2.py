"""textura y oclusion sin orilla negra, lagos con color de agua, fondo seco rocoso"""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
M=np.load("mar.npy");Z=np.load("geir_dem.npy");t=np.asarray(Image.open("tex_n.png").convert("RGB")).astype(np.float32)/255;a=np.asarray(Image.open("ao.png")).astype(np.float32)/255
malo=nd.binary_dilation(M,iterations=3);d,idx=nd.distance_transform_edt(malo,return_indices=True);r=t[tuple(idx)]
r=np.stack([nd.gaussian_filter(r[...,k],2) for k in range(3)],2)
rng=np.random.default_rng(1);n=nd.gaussian_filter(rng.standard_normal(M.shape),3)*8;roca=np.array([.25,.225,.19])[None,None]*(1+.22*np.clip(n,-2,2))[...,None]
w=np.clip((d-6)/10,0,1)[...,None];t=np.where(malo[...,None],r*(1-w)+roca*w,t)
L=t@[.3,.59,.11];g=np.hypot(*np.gradient(nd.gaussian_filter(Z,1),10))
lago=(~nd.binary_dilation(M,iterations=8))&(L<.085)&(g<.035);lago=nd.binary_opening(lago,iterations=2);lab,k=nd.label(lago);sz=nd.sum_labels(np.ones_like(L),lab,range(1,k+1));lago=np.isin(lab,1+np.nonzero(sz>40)[0]);lago=nd.binary_dilation(lago,iterations=1);print("lagos",lago.mean())
q=nd.gaussian_filter(lago.astype(np.float32),1)[...,None];t=t*(1-q)+np.array([.045,.20,.27])*q
a=np.where(nd.binary_dilation(M,iterations=6),np.maximum(a,.62),a);a=np.where(M,.75,a);a=np.maximum(a,.42);a=a*(1-q[...,0])+.8*q[...,0]
Image.fromarray((np.clip(t,0,1)*255).astype(np.uint8)).save("tex_h.png");Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save("ao_h.png")
np.save("lago.npy",lago)
# bosque: verde, no muy empinado, por debajo del limite del arbolado, sin prados claros
R,G,B=t[...,0],t[...,1],t[...,2];L=t@[.3,.59,.11];verde=np.clip((G-R*.98)/.05,0,1)*np.clip((G-B)/.03,0,1);b=verde*np.clip((.34-L)/.10,0,1)*np.clip((950-Z)/250,0,1)*np.clip((1.75-g)/.5,0,1)*(~nd.binary_dilation(M,iterations=1))*(~lago)
b=nd.gaussian_filter(b,.8);np.save("bosque.npy",b.astype(np.float32));print("bosque",(b>.4).mean())
Image.fromarray((np.clip(t[1900:2700,900:2300],0,1)*255).astype(np.uint8)).save("chk.jpg");Image.fromarray((b[1900:2700,900:2300]*255).clip(0,255).astype(np.uint8)).save("chk2.jpg")
