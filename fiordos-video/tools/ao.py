import numpy as np;from PIL import Image;from scipy import ndimage as nd
def ao(z,px,salida,esc=(2,5,12,30)):
    a=np.ones_like(z)
    for s in esc:
        d=(z-nd.gaussian_filter(z,s))/(s*px);a*=np.clip(1+1.15*d,.45,1.22)
    # detalle: nitidez del satelite en luminancia
    Image.fromarray((np.clip(a/1.25,0,1)*255).astype(np.uint8)).save(salida);print(salida,a.min(),a.mean(),a.max())
ao(np.maximum(np.load("geir_dem.npy"),0),10,"ao.png");ao(np.maximum(np.load("sog_dem.npy"),0),40,"sog_ao.png",(1.5,4,10))
from PIL import ImageFilter
Image.MAX_IMAGE_PIXELS=None
for f in ("tex","sog_tex"):
    im=Image.open(f+".png");im.filter(ImageFilter.UnsharpMask(1.6,70,0)).filter(ImageFilter.UnsharpMask(30,18,0)).save(f+"_n.png")
