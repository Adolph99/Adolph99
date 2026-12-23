import sys,numpy as np
from PIL import Image
import bpy
im=bpy.data.images.load(sys.argv[1]); w,h=im.size; a=np.empty(w*h*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3]
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
bg=np.median(a[:h//40].reshape(-1,3),0); print('fondo',bg)
a=a/bg*lin(np.array([255,246,240])/255); a=np.clip(a,0,1)
s=np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
Image.fromarray((s*255+.5).astype('u1')).save(sys.argv[2])
