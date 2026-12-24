"""quita el grano del agua en los planos 3D finales (lagos y sombras del fiordo) sin tocar roca ni bosque. python3 lagos.py plano..."""
import os,sys,glob;sys.path.insert(0,'pylib')
import numpy as np,cv2
cv2.setNumThreads(1)
def limpia(I,ver=False):
    F=cv2.GaussianBlur(I,(0,0),3.2).astype(np.float32);b,g,r=cv2.split(F)
    m=((b-r>48)&(b>g*1.17)&(b>62)&(g<175)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8));n,et,st,_=cv2.connectedComponentsWithStats(m);ok=np.r_[0,(st[1:,4]>900)].astype(np.uint8);m=ok[et]
    m=cv2.erode(m,np.ones((3,3),np.uint8));w=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.6)*m
    q=I
    for _ in range(2): q=cv2.bilateralFilter(q,0,34,5)
    o=I*(1-w[...,None])+q*w[...,None];return (o.astype(np.uint8),m) if ver else o.astype(np.uint8)
def una(p):
    o=p.replace("f1080/","f1080l/").replace("29_cierre_c","29_cierre")
    if os.path.exists(o): return
    os.makedirs(os.path.dirname(o),exist_ok=True);cv2.imwrite(o+".t.jpg",limpia(cv2.imread(p)),[1,96]);os.replace(o+".t.jpg",o)
if __name__=="__main__":
    from multiprocessing import Pool
    L=[p for d in sys.argv[1:] for p in sorted(glob.glob(f"f1080/{d}/*.jpg"))]
    with Pool(2) as P: P.map(una,L,chunksize=4)
    print(len(L))
