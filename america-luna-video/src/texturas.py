"""Texturas equirectangulares de la Tierra (color real + relieve) y de la Luna -> cache/*.npy"""
import os,json,numpy as np,cv2,urllib.request
from concurrent.futures import ThreadPoolExecutor
C=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cache','');os.makedirs(C,exist_ok=True);W,H=8192,4096
def baja(u,p):
    if not os.path.exists(C+p):
        for i in range(4):
            try: b=urllib.request.urlopen(u,timeout=60).read();open(C+p,'wb').write(b);break
            except Exception as e: err=e
        else: raise err
    return C+p
def tierra():
    G='https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&STYLES=&FORMAT=image/jpeg&SRS=EPSG:4326&WIDTH=2048&HEIGHT=2048&LAYERS=BlueMarble_NextGeneration&BBOX={},{},{},{}'
    B=[(i,j) for j in range(2) for i in range(4)];col=np.zeros((H,W,3),np.uint8)
    def uno(a):
        i,j=a;im=cv2.imread(baja(G.format(-180+90*i,0-90*j,-90+90*i,90-90*j),f'ng_{i}_{j}.jpg'));col[j*2048:j*2048+2048,i*2048:i*2048+2048]=im[...,::-1]
    Z=5;n=1<<Z;M=np.zeros((256*n,256*n),np.float32)
    def dos(a):
        x,y=a;f=cv2.imread(baja(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',f'te_{x}_{y}.png')).astype(np.float32);M[y*256:y*256+256,x*256:x*256+256]=f[...,2]*256+f[...,1]+f[...,0]/256-32768
    with ThreadPoolExecutor(24) as ex: list(ex.map(uno,B));list(ex.map(dos,[(x,y) for x in range(n) for y in range(n)]))
    la=np.radians(90-(np.arange(H)+.5)*180/H);y=(.5-np.log(np.tan(np.pi/4+np.clip(la,-1.484,1.484)/2))/(2*np.pi))*256*n-.5
    h=cv2.remap(M,np.tile(((np.arange(W)+.5)/W*256*n-.5).astype(np.float32),(H,1)),np.tile(y.astype(np.float32)[:,None],(1,W)),cv2.INTER_LINEAR)
    f=col.astype(np.float32);G_=lambda a,r:cv2.GaussianBlur(a,(0,0),r)
    mar=G_(cv2.dilate(np.clip((34-np.abs(f-np.array([2,5,20],np.float32)).sum(2))/14,0,1),np.ones((3,3))),.7)
    # cerca de los polos el color engaña (hielo, lecho rocoso bajo el nivel del mar): manda el contorno
    t=np.zeros((H,W),np.uint8)
    for q in json.load(open(C+'ne10.json'))['features']:
        g=q['geometry'];
        for p in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]): cv2.fillPoly(t,[np.round((np.array(r)[:,:2]*[1,-1]+[180,90])*W/360*16).astype(np.int32) for r in p],255,cv2.LINE_AA,4)
    t=1-t.astype(np.float32)/255;a=np.clip((np.abs(np.degrees(la))-58)/3,0,1)[:,None].astype(np.float32);mar=mar*(1-a)+t*a;h=np.where((mar<.5)&(a>0),np.maximum(h,1),h).astype(np.float32)
    px=(40075016/W*np.maximum(np.cos(la),.12))[:,None].astype(np.float32);py=40075016/W
    def luz(a,e):
        gx=cv2.Sobel(a,cv2.CV_32F,1,0,scale=e/8)/px;gy=cv2.Sobel(a,cv2.CV_32F,0,1,scale=e/8)/py;l=np.array([-.55,-.55,.63]);return np.clip((-gx*l[0]-gy*l[1]+l[2])/np.sqrt(gx*gx+gy*gy+1)/l[2],0,1.9)
    hp=np.maximum(h,0);st=.7*luz(hp,16)+.3*luz(G_(hp,4),26);ao=sum(w*np.clip((G_(hp,r)-hp)/(r*4900)*22,-.4,1.2) for r,w in((2,.3),(6,.35),(18,.35)));st=np.clip((.2+.8*st)*np.exp(-.9*ao),.25,1.7)
    sm=np.clip(.35+.65*luz(np.minimum(h,0),13),.55,1.45)
    P=np.array([-8000,-5500,-4200,-3000,-1500,-400,-120,0],np.float32);K=np.array([[2,17,30],[4,28,43],[6,38,54],[9,48,64],[14,62,78],[22,84,98],[32,104,114],[40,116,124]],np.float32)
    c=np.dstack([np.interp(np.minimum(h,0),P,K[:,i]) for i in range(3)]).astype(np.float32);f=255*np.clip(f/255,0,1)**.80
    o=f*(1-mar[...,None])+c*mar[...,None];s=st*(1-mar)+sm*mar;np.save(C+'tierra.npy',np.clip(np.dstack([o,s*128]),0,255).astype(np.uint8))
    return o,s
if __name__=='__main__':
    o,s=tierra();cv2.imwrite(C+'ver.jpg',cv2.resize(np.clip(o*s[...,None],0,255)[...,::-1],(2048,1024),interpolation=cv2.INTER_AREA))
    a=cv2.resize(cv2.imread(C+'ce_hi.jpg'),(1024,512),interpolation=cv2.INTER_AREA);b=cv2.resize(cv2.imread(C+'st_moon_normals.png'),(1024,512),interpolation=cv2.INTER_AREA);cv2.imwrite(C+'luna.jpg',np.vstack([a,b]))
