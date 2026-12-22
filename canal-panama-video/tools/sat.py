import os,sys,numpy as np,rasterio
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
from PIL import Image
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_MERGE_CONSECUTIVE_RANGES='YES')
name,w,s,e,n,W,H=sys.argv[1],*map(float,sys.argv[2:6]),int(sys.argv[6]),int(sys.argv[7])
out=np.zeros((4,H,W),np.float32)
from concurrent.futures import ThreadPoolExecutor
def job(ll):
    la,lo=ll
    t='%s%02d%s%03d'%('N' if la>=0 else 'S',abs(la),'E' if lo>=0 else 'W',abs(lo))
    lat='%s%02d'%('N' if la>=0 else 'S',abs(la))
    u=f'/vsicurl/https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/{lat}/ESA_WorldCover_10m_2021_v200_{t}_S2RGBNIR.tif'
    a,b,c,d=max(w,lo),max(s,la),min(e,lo+1),min(n,la+1)
    if a>=c or b>=d: return
    x0,x1=round((a-w)/(e-w)*W),round((c-w)/(e-w)*W); y0,y1=round((n-d)/(n-s)*H),round((n-b)/(n-s)*H)
    if x1<=x0 or y1<=y0: return
    try:
        with rasterio.open(u) as r: out[:,y0:y1,x0:x1]=r.read(window=from_bounds(a,b,c,d,r.transform),out_shape=(4,y1-y0,x1-x0),resampling=Resampling.average if (e-w)/W>1.5e-4 else Resampling.cubic)
    except Exception as ex: print(t,str(ex)[:120])
import math
L=[(la,lo) for la in range(math.floor(s),math.ceil(n)) for lo in range(math.floor(w),math.ceil(e))]
with ThreadPoolExecutor(8) as p: list(p.map(job,L))
np.save(name+'.npy',np.clip(out,0,65535).astype(np.uint16)); print(name,out.shape,[float(np.percentile(o[o>0],50)) for o in out],[float(np.percentile(o[o>0],98)) for o in out])
