"""tapa el borde del suelo del decorado que asoma arriba: el color del vacio se iguala al del suelo contiguo"""
import sys,glob,os;sys.path.insert(0,'pylib')
import cv2,numpy as np
cv2.setNumThreads(1);V=np.array([54,41,25])   # BGR del vacio
def arregla(I):
    d=np.abs(I.astype(int)-V).max(2)<=6;d=cv2.morphologyEx(d.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8));n,et,st,_=cv2.connectedComponentsWithStats(d);m=np.zeros_like(d)
    for i in range(1,n):
        if st[i,1]<=2 and st[i,2]>150: m[et==i]=1
    if not m.any(): return I,0
    b=int(np.percentile(np.nonzero(m)[0],99.5));f=I[min(b+6,1070):b+16].astype(int);s=np.abs(f-np.array([74,60,37])).max(2)<14
    c=np.median(f[s],0) if s.sum()>200 else np.array([74,60,37.])
    w=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),1.1);M=cv2.dilate(m,np.ones((5,5),np.uint8))>0
    o=I.astype(np.float32);k=(np.abs(I.astype(int)-V).max(2)<=17)&M;o[k]=c+np.random.default_rng(0).normal(0,.6,(int(k.sum()),1));return np.clip(o,0,255).astype(np.uint8),int(k.sum())
def una(p):
    I=cv2.imread(p);o,k=arregla(I);q=p.replace("f1080/","f1080l/")
    if k: os.makedirs(os.path.dirname(q),exist_ok=True);cv2.imwrite(q+".t.jpg",o,[1,96]);os.replace(q+".t.jpg",q)
    return k
if __name__=="__main__":
    from multiprocessing import Pool
    with Pool(2) as P:
        for d in sys.argv[1:]: L=sorted(glob.glob(f"f1080/{d}/*.jpg"));K=P.map(una,L);print(d,len(L),"con franja",sum(k>0 for k in K),[k for k in K][::12],flush=True)
