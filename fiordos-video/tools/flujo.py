import subprocess,numpy as np,m16,sys
from concurrent.futures import ProcessPoolExecutor
V=sys.argv[1]
def fl(j):
    import cv2;cv2.setNumThreads(1)
    i,(p,a,b)=j;w,h=320,180
    d=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a/24+.02),"-i",V,"-frames:v",str(b-a-2),"-vf",f"scale={w}:{h},format=gray","-f","rawvideo","-"],capture_output=True).stdout,np.uint8).reshape(-1,h,w)[::6,18:150]
    o=[np.hypot(*np.moveaxis(cv2.calcOpticalFlowFarneback(x,y,None,.5,4,21,3,5,1.1,0),2,0)).mean()*3*4 for x,y in zip(d,d[1:])]   # px/s a 960
    return f"{i:2d} {p[2]} {p[3][0]:<12} {(b-a)/24:5.1f}s  media {np.mean(o):5.0f} px/s  max {np.max(o):5.0f}"
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex: print("\n".join(ex.map(fl,[(i,q) for i,q in enumerate(m16.planos())])))
