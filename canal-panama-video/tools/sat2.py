# Escenas sueltas de Sentinel-2 L2A (COG públicos) recortadas a lat/lon: rojo, verde, azul e infrarrojo. Uso: sat2.py nombre w s e n W H
import os,sys,numpy as np,rasterio
from rasterio.vrt import WarpedVRT
from rasterio.transform import from_bounds as fb
from rasterio.enums import Resampling as Rs
from concurrent.futures import ThreadPoolExecutor as X
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_MERGE_CONSECUTIVE_RANGES='YES',GDAL_CACHEMAX='512')
n0,w,s,e,n,W,H=sys.argv[1],*map(float,sys.argv[2:6]),int(sys.argv[6]),int(sys.argv[7]); solo=sys.argv[8].split(',') if len(sys.argv)>8 else None
ES={'PK':['2024/2/S2A_17PPK_20240223_0','2018/3/S2B_17PPK_20180301_0','2020/1/S2B_17PPK_20200130_0','2018/2/S2B_17PPK_20180209_0','2019/2/S2B_17PPK_20190204_0'],'PL':['2025/1/S2C_17PPL_20250121_0','2018/2/S2B_17PPL_20180222_0','2021/1/S2A_17PPL_20210102_0','2023/1/S2A_17PPL_20230122_0','2018/3/S2B_17PPL_20180301_0']}
J=[(q,x,b) for q in (solo or ES) for x in ES[q] for b in ('B04','B03','B02','B08')]
def job(a):
    q,x,b=a; m=x.split('/')[-1]
    try:
        with rasterio.open(f'/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/P/{q}/{x}_L2A/{b}.tif') as r, WarpedVRT(r,crs='EPSG:4326',transform=fb(w,s,e,n,W,H),width=W,height=H,resampling=Rs.cubic,src_nodata=0,nodata=0) as v: return a,v.read(1).astype(np.uint16)
    except Exception as ex: print(m,b,str(ex)[:100],flush=True); return a,None
O={}
with X(10) as p:
    for (q,x,b),v in p.map(job,J):
        if v is not None: O.setdefault((q,x),{})[b]=v
A=[np.stack([d[b] for b in ('B04','B03','B02','B08')]) for k,d in O.items() if len(d)==4 and (d['B04']>0).mean()>.02]
np.save(n0+'_s.npy',np.stack(A)); print(n0,len(A),[round(float((a[0]>0).mean()),2) for a in A])
