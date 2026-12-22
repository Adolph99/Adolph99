import sys,math,io,numpy as np,urllib.request,ssl
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
name,w,s,e,n,z,W,H=sys.argv[1],*map(float,sys.argv[2:6]),*map(int,sys.argv[6:9])
N=2**z; X=lambda lo:(lo+180)/360*N; Y=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*N
x0,x1,y0,y1=int(X(w)),min(N-1,int(X(e))),max(0,int(Y(n))),min(N-1,int(Y(s)))
M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
def g(p):
    x,y=p
    for k in range(3):
        try:
            a=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=25).read())).convert('RGB')).astype(np.float32); break
        except Exception as ex:
            if k==2: print(x,y,ex); return
    M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
P=[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]
with ThreadPoolExecutor(12) as p: list(p.map(g,P))
lo=w+(np.arange(W)+.5)/W*(e-w); la=n-(np.arange(H)+.5)/H*(n-s)
px=np.clip(((lo+180)/360*N-x0)*256-.5,0,M.shape[1]-1.01); py=np.clip(((1-np.arcsinh(np.tan(np.radians(np.clip(la,-85,85))))/math.pi)/2*N-y0)*256-.5,0,M.shape[0]-1.01)
ix,iy=px.astype(int),py.astype(int); fx,fy=px-ix,(py-iy)[:,None]
o=(M[iy][:,ix]*(1-fx)+M[iy][:,ix+1]*fx)*(1-fy)+(M[iy+1][:,ix]*(1-fx)+M[iy+1][:,ix+1]*fx)*fy
np.save(name+'.npy',o.astype(np.float32)); print(name,len(P),o.min(),o.max())
