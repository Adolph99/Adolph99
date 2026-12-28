"""Prepara las imágenes reales: python recursos.py carpeta_con_xdf_m31_m83 -> recursos/*.npz"""
import sys,os,numpy as np,cv2
from scipy import ndimage as N
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));E=sys.argv[1];O=R+'/recursos';os.makedirs(O,exist_ok=True)
rd=lambda f:(cv2.imread(f'{E}/{f}')[...,::-1].astype(np.float32)/255)**2.2
x=rd('xdf.jpg');l=x.max(-1);bg=cv2.GaussianBlur(np.stack([N.median_filter(x[::6,::6,c],15) for c in range(3)],-1),(0,0),3);bg=cv2.resize(bg,(x.shape[1],x.shape[0]));d=np.clip(x-bg,0,None);dl=cv2.GaussianBlur(d.max(-1),(0,0),1.1)
lb,n=N.label(dl>.012);ob=N.find_objects(lb);ar=N.sum(np.ones_like(lb),lb,range(1,n+1));fl=N.sum(d.max(-1),lb,range(1,n+1));S=[]
for i in np.argsort(-fl):
    if ar[i]<14: continue
    a,b=ob[i];p=int(6+.35*max(a.stop-a.start,b.stop-b.start));y0,y1,x0,x1=max(a.start-p,0),min(a.stop+p,x.shape[0]),max(b.start-p,0),min(b.stop+p,x.shape[1])
    m=(lb[y0:y1,x0:x1]==i+1).astype(np.float32);k=max(1.5,.12*max(m.shape));m=np.clip(cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))),(0,0),k*.5)*1.5,0,1);S.append((x0,y0,d[y0:y1,x0:x1]*m[...,None],float(ar[i])))
print(n,'fuentes;',len(S),'recortes; mayores',[int(s[3]) for s in S[:12]])
re=np.zeros_like(x)
for a,b,c,_ in S: re[b:b+c.shape[0],a:a+c.shape[1]]+=c
re=np.minimum(re,d);np.savez(O+'/xdf.npz',resto=np.clip(x-re,0,1).astype(np.float16),pos=np.array([(a,b) for a,b,_,_ in S]),area=np.array([s[3] for s in S]),tam=np.array([s[2].shape[:2] for s in S]),datos=np.concatenate([s[2].ravel() for s in S]).astype(np.float16))
g=rd('m83.jpg');g=cv2.resize(g,(1400,1400),interpolation=cv2.INTER_AREA);yy,xx=np.mgrid[:1400,:1400];c=(690,690);r=np.hypot(xx-c[0],yy-c[1])/700;b=np.median(g[(r>.88)&(r<1)],0);g=np.clip(g-b*1.25,0,None)
s=cv2.medianBlur((np.clip(g,0,1)**.4545*255).astype(np.uint8),21).astype(np.float32)/255;s=s**2.2;w=np.clip((r-.42)/.2,0,1)[...,None];g=g*(1-w)+np.minimum(g,s*1.4)*w;g*=np.clip((.99-r)/.4,0,1)[...,None]**1.2;np.savez(O+'/m83.npz',a=g[-10+0:].astype(np.float16) if 0 else g.astype(np.float16))
m=rd('m31.jpg');m=cv2.resize(m,(3000,702),interpolation=cv2.INTER_AREA);v=cv2.erode((m.max(-1)>.0006).astype(np.float32),np.ones((25,25)));v=cv2.GaussianBlur(v,(0,0),24);v=np.clip((v-.45)/.55,0,1);np.savez(O+'/m31.npz',a=(m*v[...,None]).astype(np.float16))
def vis(a): return (np.clip(a,0,1)**.4545*255).astype(np.uint8)[...,::-1]
cv2.imwrite('/tmp/claude-0/s/130271020834/scratchpad/r1.png',np.hstack([cv2.resize(vis(np.clip(x-re,0,1)),(700,611)),cv2.resize(vis(g),(611,611)),cv2.resize(vis(m*v[...,None]),(900,211)).__class__(0) if 0 else cv2.copyMakeBorder(cv2.resize(vis(m*v[...,None]),(900,211)),200,200,0,0,cv2.BORDER_CONSTANT)]))
B=[s for s in S if s[3]>150][:120];T=np.zeros((10*64,12*64,3),np.float32)
for i,q in enumerate(B): c=q[2];k=62/max(c.shape[:2]);z=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);y,x_=i//12*64,i%12*64;T[y:y+z.shape[0],x_:x_+z.shape[1]]=z[:64,:64]
cv2.imwrite('/tmp/claude-0/s/130271020834/scratchpad/r2.png',vis(T*1.6))
