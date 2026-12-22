from geo import *
from rasterio.merge import merge
import sys
B=(385000,6873000,430000,6910000)
out=np.zeros((3,3700,4500),np.uint8)
for T in ["LP","MP","LQ","MQ"]:
  for v in (1,0):
    try:
      with rasterio.open(f"/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/32/V/{T}/2021/7/S2B_32V{T}_20210725_{v}_L2A/TCI.tif") as s:
        a=s.read(window=from_bounds(*B,s.transform),boundless=True,fill_value=0,out_shape=(3,3700,4500))
        m=(out.max(0)==0)&(a.max(0)>0);out[:,m]=a[:,m];print(T,v,m.mean(),flush=True)
        if (out.max(0)>0).all(): break
    except Exception as e: print(T,v,e)
np.save("geir_tci.npy",out);Image.fromarray(out.transpose(1,2,0)).resize((1500,1233)).save("chk.jpg")
