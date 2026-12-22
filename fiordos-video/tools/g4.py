from geo import *
# Noruega sur: EPSG:32632, 1 km -> 700 m
B=(-150000,6350000,1050000,7950000);res=800
d=dem(7,B,"EPSG:32632",res);np.save("nor_dem.npy",d)
from rasterio.transform import from_bounds as fb
u="https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS=BlueMarble_NextGeneration&SRS=EPSG:4326&BBOX=-6,56,34,72.5&WIDTH=4000&HEIGHT=1650&FORMAT=image/jpeg"
j=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=50).read())).convert("RGB")).transpose(2,0,1)
o=np.zeros((3,)+d.shape,np.uint8);reproject(j,o,src_transform=fb(-6,56,34,72.5,4000,1650),src_crs="EPSG:4326",dst_transform=from_origin(B[0],B[3],res,res),dst_crs="EPSG:32632",resampling=Resampling.cubic)
np.save("nor_tex.npy",o);print(d.shape,j.shape);Image.fromarray(o.transpose(1,2,0)).resize((750,1000)).save("chk2.jpg")
