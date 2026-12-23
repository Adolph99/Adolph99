import subprocess,numpy as np,m16,sys
V=sys.argv[1]
from concurrent.futures import ThreadPoolExecutor
def mov(j):
    i,(p,a,b)=j;w,h=240,135
    d=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a/24+.05),"-i",V,"-frames:v",str(b-a-3),"-vf",f"scale={w}:{h},format=gray","-f","rawvideo","-"],capture_output=True).stdout,np.uint8).reshape(-1,h,w)[:,:110].astype(float)
    H=np.outer(np.hanning(110),np.hanning(w));o=[]
    for x,y in zip(d,d[1:]):
        F=np.fft.fft2((x-x.mean())*H)*np.conj(np.fft.fft2((y-y.mean())*H));c=np.fft.fftshift(np.fft.ifft2(F/(abs(F)**.5+1e-6)).real);k=np.unravel_index(c.argmax(),c.shape)
        def sub(l,m,r): q=l-2*m+r;return 0 if q==0 else .5*(l-r)/q
        y0,x0=k
        if 0<y0<109 and 0<x0<w-1: o.append((x0-w/2+sub(c[y0,x0-1],c[y0,x0],c[y0,x0+1]),y0-55+sub(c[y0-1,x0],c[y0,x0],c[y0+1,x0])))
    o=np.array(o)*4;t=np.abs(np.diff(o,axis=0)).mean();return f"{i} {p[2]} {p[3][0]} paneo px/s {np.hypot(*o.mean(0))*24:.0f} temblor {t:.2f}"
with ThreadPoolExecutor(4) as ex: print("\n".join(ex.map(mov,[(i,q) for i,q in enumerate(m16.planos()) if q[0][2]!="3"])))
rd=lambda f:np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-f","f32le","-ac","1","-ar","8000","-"],capture_output=True).stdout,np.float32)
x,o=rd(V),rd("voz/voz_orig.wav")
for t in (.5,5,8.6,11.2,60,150,220):
    s=o[int(t*8000):int((t+1.5)*8000)];z=x[int(t*8000):int((t+6)*8000)];c=np.correlate(z,s,"valid");print("voz",t,"retraso",round(c.argmax()/8000,3))
