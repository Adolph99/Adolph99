import sys;sys.path.insert(0,'../pylib')
import cv2,numpy as np
def grad(I,luz,osc,sat,br=1.12):
    """luz: lista (x,y,rx,ry) de zonas iluminadas; el resto se oscurece y enfria"""
    H,W=I.shape[:2];y,x=np.mgrid[0:H,0:W].astype(np.float32);x/=W;y/=H
    m=np.zeros((H,W),np.float32)
    for a,b,r,s in luz: m=np.maximum(m,np.exp(-(((x-a)/r)**2+((y-b)/s)**2)))
    F=I.astype(np.float32)/255;d=F-cv2.GaussianBlur(F,(0,0),28);F=np.clip(F+.28*d,0,1)
    g=F.mean(2,keepdims=True);F=g+(F-g)*(sat+(1.12-sat)*m[...,None])
    k=osc+(br-osc)*m[...,None];F=F*k*(np.float32([1.12,1,.90])*(1-m[...,None])+np.float32([.95,1.02,1.08])*m[...,None])
    F=np.clip(F,0,1);u=cv2.GaussianBlur(F,(0,0),1.4);return (np.clip(F+.55*(F-u),0,1)*255).astype(np.uint8)
A=cv2.imread('../px/o2x/f4933256.png')[262:262+1035,90:90+1840];A=cv2.resize(A,(1920,1080),interpolation=cv2.INTER_LANCZOS4)
cv2.imwrite('a.jpg',grad(A,[(.655,.62,.25,.36),(.72,.18,.24,.16)],.56,.65,1.42),[1,95])
B=cv2.imread('../f1080/24_aknes/0095.jpg');
P=np.float32([(757,326),(790,321),(808,331),(828,322),(850,334),(868,326),(905,331),(943,327),(966,361),(1000,336),(1045,344),(1144,347)])
x0,y0,w=0,70,1440;k=1920/w;B=cv2.resize(B[y0:y0+810,x0:x0+w],(1920,1080),interpolation=cv2.INTER_LANCZOS4);B=grad(B,[(.665,.36,.24,.40)],.42,.55)
rg=np.random.default_rng(3);C=(P-[x0,y0])*k;t=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))];u=np.linspace(0,t[-1],90);cx=np.interp(u,t,C[:,0]);cy=np.interp(u,t,C[:,1])+rg.normal(0,2.6,90)
e=np.sin(np.linspace(0,np.pi,90))**.6;a1=e*(5+rg.uniform(0,4,90));a2=e*(5+rg.uniform(0,5,90));L=np.zeros((1080,1920),np.uint8)
cv2.fillPoly(L,[np.int32(np.r_[np.c_[cx,cy-a1],np.c_[cx,cy+a2][::-1]]*16)],255,cv2.LINE_AA,4);g=cv2.GaussianBlur(L,(0,0),26).astype(np.float32)/255;l=L.astype(np.float32)/255;s=cv2.GaussianBlur(cv2.dilate(L,np.ones((7,7))),(0,0),3).astype(np.float32)/255
F=B.astype(np.float32);F*=(1-.6*s[...,None]);F+=g[...,None]*np.float32([30,70,255])*1.3;F=F*(1-l[...,None])+l[...,None]*np.float32([52,78,255]);cv2.imwrite('b.jpg',np.clip(F,0,255).astype(np.uint8),[1,95])
