"""Columnas de población (Kontur) sobre el mapa real, con la misma cámara del motor."""
import sys, os, sqlite3, numpy as np, cv2; sys.path.insert(0,'mapa-realista/src')
from PIL import Image
import geo; geo.countries=lambda:{}
from engine import Cam, Engine, Frame
import h3
LON,LAT,ANCHO,INCL,ALTO=81,16.5,33,48,.27
def datos():
    p='kontur/india.npy'
    if os.path.exists(p): return np.load(p)
    q=sqlite3.connect('kontur/kontur_population_20231101_r6.gpkg').execute("select h3,population from population where population>900"); r=[]
    for h,n in q:
        la,lo=h3.cell_to_latlng(h)
        if 40<lo<125 and -12<la<56: r.append((lo,la,n/h3.cell_area(h)))
    r=np.array(r); np.save(p,r); return r
def main():
    d=datos(); print(len(d),d[:,2].max()); cam=Cam([(0,LON,LAT,ANCHO,INCL,0),(1,LON,LAT,ANCHO,INCL,0,"l")]); e=Engine(1); e.load(cam,0,1); v=cam.at(.5); f=Frame(e,v); f.dim,f.desat=.8,.2
    im=e.frame(v,f,.5).astype(np.float32); l=im.mean(2,keepdims=True); mar=(im[...,2:]>im[...,:1]*1.25); im=np.where(mar,im*.62,(im*.4+l*.6)*np.array([.30,.33,.40])); cv2.imwrite('out/india_base.png',im[...,::-1])
    x,y=(geo.mx(d[:,0])-v.x)/v.w,(v.y-geo.my(d[:,1]))/v.w; den=np.minimum(d[:,2],46000); z=ALTO*den/46000; K=2
    pr=lambda zz:(lambda q:np.c_[(q[:,0]/q[:,3]*.5+.5)*1080*K,(.5-q[:,1]/q[:,3]*.5)*1920*K,q[:,3]])(np.c_[x,y,zz,np.ones_like(x)]@v.vp.T)
    a,b=pr(z*0),pr(z); ok=(a[:,2]>.05)&(a[:,0]>-40)&(a[:,0]<1080*K+40)&(b[:,1]<1920*K)&(a[:,1]>-200); o=np.where(ok)[0]; o=o[np.argsort(-a[o,2])]; print(len(o))
    big=cv2.resize(np.clip(im,0,255).astype(np.uint8),(1080*K,1920*K),interpolation=cv2.INTER_CUBIC); t=np.clip(np.log10(d[:,2]/60)/2.6,0,1); R=np.array([[70,48,30],[150,88,26],[236,150,36],[255,196,80],[255,222,140]],float); C=np.stack([np.interp(t,np.linspace(0,1,5),R[:,i]) for i in range(3)],1)
    w=.030/360/v.w*1080*K*1.15
    for i in o:
        s=max(1.2,w/a[i,2]*2.0); x0,x1=a[i,0]-s,a[i,0]+s; c=C[i]; P=lambda *q:np.round(np.array(q)*16).astype(np.int32)
        cv2.fillPoly(big,[P((x0,a[i,1]),(a[i,0],a[i,1]+s*.4),(b[i,0],b[i,1]+s*.4),(x0,b[i,1]))],tuple(c),cv2.LINE_AA,4); cv2.fillPoly(big,[P((x1,a[i,1]),(a[i,0],a[i,1]+s*.4),(b[i,0],b[i,1]+s*.4),(x1,b[i,1]))],tuple(c*.66),cv2.LINE_AA,4)
    im=cv2.resize(big,(1080,1920),interpolation=cv2.INTER_AREA); br=np.clip(im.astype(np.float32)-150,0,255); im=np.clip(im+cv2.GaussianBlur(br,(0,0),9)*.8+cv2.GaussianBlur(br,(0,0),30)*.6,0,255).astype(np.uint8); cv2.imwrite('out/india.png',im[...,::-1])
if __name__=="__main__": main()
