import sys,io
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
from PIL import Image
G="https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&SRS=EPSG:4326&STYLES=&LAYERS=BlueMarble_ShadedRelief_Bathymetry&FORMAT=image/jpeg"
def reg(n,lo0,lo1,la0,la1,W,H,mx=1024):
    o=Image.new('RGB',(W,H));C=[(x,y,min(mx,W-x),min(mx,H-y)) for y in range(0,H,mx) for x in range(0,W,mx)]
    X=lambda p:lo0+(lo1-lo0)*p/W;Y=lambda p:la1-(la1-la0)*p/H
    def una(c):
        x,y,w,h=c
        for k in range(4):
            try:return c,Image.open(io.BytesIO(urlopen(f"{G}&WIDTH={w}&HEIGHT={h}&BBOX={X(x)},{Y(y+h)},{X(x+w)},{Y(y)}",timeout=40).read())).convert('RGB')
            except Exception as e: err=e
        raise err
    with ThreadPoolExecutor(8) as ex:
        for (x,y,w,h),i in ex.map(una,C): o.paste(i,(x,y))
    o.save(n); print(n,o.size)
d=sys.argv[1]
reg(d+'/bm.png',-180,180,-90,90,8192,4096); reg(d+'/peru.png',-86,-64,-20,2,4096,4096)
