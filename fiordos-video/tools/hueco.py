"""tapa agujeros negros del modelo de terreno: mancha casi negra, compacta y rodeada de roca clara"""
import sys,glob,os;sys.path.insert(0,'pylib')
import cv2,numpy as np
cv2.setNumThreads(1)
def tapa(I):
    m=(I.max(2)<34).astype(np.uint8);n,et,st,ce=cv2.connectedComponentsWithStats(m);M=np.zeros_like(m);k=0
    g=I.mean(2)
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if not(60<a<2600 and max(w,h)<90 and a>w*h*.25): continue
        c=(et==i).astype(np.uint8) if False else None
        x0,y0,x1,y1=max(0,x-22),max(0,y-22),min(I.shape[1],x+w+22),min(I.shape[0],y+h+22);s=et[y0:y1,x0:x1]==i;ring=cv2.dilate(s.astype(np.uint8),np.ones((37,37)))>0;ring&=~(cv2.dilate(s.astype(np.uint8),np.ones((9,9)))>0)
        if g[y0:y1,x0:x1][ring].mean()<112: continue
        M[y0:y1,x0:x1]|=cv2.dilate(s.astype(np.uint8),np.ones((9,9),np.uint8));k+=1
    if not k: return I,0
    o=cv2.inpaint(I,M,7,cv2.INPAINT_TELEA);r=np.random.default_rng(1).normal(0,6,I.shape[:2]);o=np.where(M[...,None]>0,np.clip(o+cv2.GaussianBlur(r,(0,0),1)[...,None]*2,0,255),o).astype(np.uint8);return o,k
def una(p):
    I=cv2.imread(p);o,k=tapa(I)
    if k: cv2.imwrite(p+".t.jpg",o,[1,96]);os.replace(p+".t.jpg",p)
    return k
if __name__=="__main__":
    from multiprocessing import Pool
    with Pool(2) as P: K=P.map(una,sorted(glob.glob(sys.argv[1])));print(len(K),"huecos por fotograma:",K[::10])
