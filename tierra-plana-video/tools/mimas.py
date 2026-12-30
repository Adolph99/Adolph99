"""Mimas: cráteres por código (con Herschel, 139 km, en 1° N 112° O) → public/datos/mimas.png (R brillo, G altura). Si existe CARPETA/mimas_real.jpg (mapa de Cassini, NASA) se usa como brillo."""
import sys,os,numpy as np,cv2
from numpy.random import default_rng
REAL=(sys.argv+['x'])[1]+'/mimas_real.jpg'; HAY=os.path.exists(REAL); W,H=(4096,2048) if HAY else (2048,1024); r=default_rng(7); lo,la=np.meshgrid(np.radians((np.arange(W)+.5)/W*360-180),np.radians(90-(np.arange(H)+.5)/H*180)); P=np.dstack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]).astype(np.float32); h=np.zeros((H,W),np.float32); b=np.zeros_like(h)
def crater(c,R,pro,pico=0):
    y=np.degrees(np.arcsin(c[2])); m=np.degrees(R)*1.9; a,z=max(0,int((90-y-m)/180*H)),min(H,int((90-y+m)/180*H)+1); d=np.arccos(np.clip(P[a:z]@c.astype(np.float32),-1,1))/R
    q=np.where(d<1,(d**2.4-1)*pro,0)+.42*pro*np.exp(-((d-1.04)/.16)**2)+pico*np.exp(-(d/.16)**2); h[a:z]=np.where(d<1.05,h[a:z]*.25,h[a:z])+q; b[a:z]+=.10*np.exp(-((d-1)/.12)**2)
for R in [] if HAY else sorted(np.clip(.018*(r.pareto(1.5,1500)+1),.018,.13))[::-1]: v=r.normal(size=3); crater(v/np.linalg.norm(v),R,R*.9)
y,x=np.radians(1.4),np.radians(-111.8); crater(np.array([np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)]),.36,.20,.16)
if HAY: h=cv2.GaussianBlur(h,(0,0),6)*.7
n=sum(cv2.resize(r.normal(size=(8*2**k,16*2**k)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)/2**k for k in range(6)); a=.62+.03*n+b*.8
f=REAL
if HAY: a=cv2.resize(cv2.imread(f,0),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
h=np.clip((h+.3)/.6,0,1); cv2.imwrite('public/datos/mimas.png',np.dstack([h*0,h*255,np.clip(a,0,1)*255]).astype(np.uint8)); print('mimas',os.path.exists(f))
