from geo import *
import urllib.parse
B=(262000,6748000,446000,6846000);H,W=2450,4600   # 40 m
def job(a):
    T,D=a
    for sat in "AB":
      for v in (1,0):
        n=f"S2{sat}_32V{T}_{D}_{v}_L2A"
        try:
          with rasterio.open(f"/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/32/V/{T}/{D[:4]}/{int(D[4:6])}/{n}/TCI.tif") as s:
            return T,s.read(window=from_bounds(*B,s.transform),boundless=True,fill_value=0,out_shape=(3,H,W))
        except Exception as e: pass
    return T,None
out=np.zeros((3,H,W),np.uint8)
with cf.ThreadPoolExecutor(7) as ex:
    fd=ex.submit(dem,10,B,"EPSG:32632",40)
    for T,a in ex.map(job,[(t,"20210725") for t in ["LN","MN","KN","LP","KP","MP"]]):
        if a is None: print(T,"no");continue
        m=(out.max(0)==0)&(a.max(0)>0);out[:,m]=a[:,m];print(T,m.mean())
    d=fd.result()
np.save("sog_dem.npy",d);np.save("sog_tci.npy",out);print(d.min(),d.max(),(out.max(0)==0).mean())
Image.fromarray(out.transpose(1,2,0)).resize((1380,735)).save("chk.jpg")
