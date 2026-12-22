import numpy as np, rasterio, os, math, io, urllib.request, concurrent.futures as cf
from rasterio.windows import from_bounds
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from PIL import Image
os.environ.update(CURL_CA_BUNDLE="/root/.ccr/ca-bundle.crt",GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",AWS_NO_SIGN_REQUEST="YES",GDAL_HTTP_MAX_RETRY="4")
def tile(z,x,y):
    os.makedirs("tiles",exist_ok=True);p=f"tiles/{z}_{x}_{y}.png"
    if not os.path.exists(p):
        for k in range(4):
            try:
                d=urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png",timeout=30).read();open(p,"wb").write(d);break
            except Exception as e: err=e
        else: raise err
    a=np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    return a[...,0]*256+a[...,1]+a[...,2]/256-32768
def dem(z,bounds,crs,res):
    """bounds en crs (w,s,e,n)"""
    from rasterio.warp import transform_bounds
    w,s,e,n=transform_bounds(crs,"EPSG:4326",*bounds,densify_pts=50)
    N=2**z
    fx=lambda lo:(lo+180)/360*N
    fy=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*N
    x0,x1,y0,y1=int(fx(w)),int(fx(e)),int(fy(n)),int(fy(s))
    ts=[(x,y) for y in range(y0,y1+1) for x in range(x0,x1+1)];print("tiles",len(ts))
    M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
    with cf.ThreadPoolExecutor(16) as ex:
        for (x,y),a in zip(ts,ex.map(lambda t:tile(z,*t),ts)): M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a
    R=20037508.342789244;px=2*R/N/256
    out=np.zeros((round((bounds[3]-bounds[1])/res),round((bounds[2]-bounds[0])/res)),np.float32)
    reproject(M,out,src_transform=from_origin(-R+x0*256*px,R-y0*256*px,px,px),src_crs="EPSG:3857",dst_transform=from_origin(bounds[0],bounds[3],res,res),dst_crs=crs,resampling=Resampling.cubic)
    return out
