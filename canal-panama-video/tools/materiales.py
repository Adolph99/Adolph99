# Texturas CC0 de opengameart.org (ver CREDITOS.md) → materiales de public/tex con el tono del canal. Uso: materiales.py <carpeta de descargas> public/tex/
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
D,O=sys.argv[1:3]
def L(p,s=1024): return np.asarray(Image.open(D+'/'+p).convert('RGB').resize((s,s),Image.LANCZOS)).astype(np.float32)/255
def plano(a,s,k=.8): f=np.stack([nd.gaussian_filter(a[...,i],s,mode='wrap') for i in range(3)],-1); return a*((1-k)+k*a.mean((0,1))/(f+1e-3))
def G(n,a,q=88): Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(O+n,quality=q); print(n,a.mean((0,1)))
def tono(a,rgb,sat=.6):  # conserva el dibujo, impone el color
    l=a.mean(-1,keepdims=True); c=l+(a-l)*sat; return c*np.array(rgb)/c.mean((0,1))
G('roca.jpg',tono(plano(L('x/rock/rock/0.png'),60,.75),(.40,.33,.255),.55))
G('suelo.jpg',tono(plano(L('z/muddy_ground.jpg'),90,.9),(.30,.235,.17),.6))
h=.55*L('z/concrete1_seamless_diffuse_1k.png')+.45*L('z/concrete2_seamless_diffuse_1k.png'); G('hormigon.jpg',tono(plano(h,120,.7),(.66,.645,.60),1))
G('hierba.jpg',tono(plano(L('z/g_grass01.jpg'),80,.9),(.30,.32,.17),.7))
G('hojas.jpg',tono(plano(L('z/g_grasshedge.png',512),60,.8),(.34,.40,.17),.8))
