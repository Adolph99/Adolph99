from geo import *
from scipy import ndimage as nd
B=(262000,6748000,446000,6846000);H,W=2450,4600
def rd(u):
    with rasterio.open("/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/32/V/"+u+"/TCI.tif") as s: return s.read(window=from_bounds(*B,s.transform),boundless=True,fill_value=0,out_shape=(3,H,W)).astype(np.float32)
with cf.ThreadPoolExecutor(3) as ex: a,b=ex.map(rd,["MN/2025/8/S2B_32VMN_20250817_0_L2A","MP/2025/8/S2C_32VMP_20250825_0_L2A"])
o=np.load("sog_tci.npy").astype(np.float32);n=np.where(a.max(0)>0,a,b);X=np.arange(W)
val=nd.binary_erosion(n.max(0)>0,iterations=3)
for k in range(3):
    ok=val&(o.max(0)>0)&(X>3500)&(X<3700);n[k]*=np.clip(np.median(o[k][ok])/max(1,np.median(n[k][ok])),.7,1.4)
w=np.clip((X-3480)/120,0,1)[None]*nd.gaussian_filter(val.astype(np.float32),6);w=np.where(o.max(0)==0,val*1.,w*val)
t=(o*(1-w)+n*w).transpose(1,2,0)/255
d=np.load("sog_dem.npy");lab,k=nd.label(d<1.5);sz=nd.sum_labels(np.ones_like(d),lab,range(1,k+1));mar=np.isin(lab,1+np.nonzero(sz>1500)[0])
L=t@[.3,.59,.11];m=np.clip(np.clip((t[...,1]-t[...,0]-.10)/.12,0,1)+np.clip((t[...,2]-t[...,0]-.08)/.12,0,1),0,1)*(L>.2)
u=t*(1-m[...,None])+m[...,None]*np.array([.085,.125,.055])*1.05;Lu=(u@[.3,.59,.11])[...,None];u=np.clip(Lu+(u-Lu)*.82,0,1);u=np.where(u>.72,.72+(u-.72)*.55,u);u[mar]=[.02,.06,.09]
Image.fromarray((u*255).astype(np.uint8)).save("sog_tex.png")
dist=nd.distance_transform_edt(mar)*40
np.save("sog_z.npy",np.where(mar,-8-np.minimum(dist,400)*.05,np.maximum(d,3)).astype(np.float32));np.save("sog_mar.npy",mar)
# Noruega
nz=np.load("nor_dem.npy");nt=np.load("nor_tex.npy").transpose(1,2,0)/255.;s=nz<=.5
nt=np.clip(nt*1.25+.01,0,1);nt[s]=[.02,.06,.09];nt[~s]=np.clip(nt[~s],.02,.8);Image.fromarray((nt*255).astype(np.uint8)).save("nor_texm.png")
np.save("nor_z.npy",np.where(s,-60,np.maximum(nz,15)).astype(np.float32))
# distancia por agua desde Aknes (malla 40 m) y desde Tafjord
import heapq
M=np.load("mar.npy")[::4,::4];h,wd=M.shape
def camino(r,c):
    dd=np.where(M)[0];rr,cc=np.nonzero(M);i=np.argmin((rr-r)**2+(cc-c)**2);D=np.full(M.shape,np.inf,np.float32);D[rr[i],cc[i]]=0;q=[(0.,rr[i],cc[i])]
    nb=[(a,b,(a*a+b*b)**.5*40) for a in range(-2,3) for b in range(-2,3) if (a,b)!=(0,0) and math.gcd(a,b)==1]
    while q:
        v,y,x=heapq.heappop(q)
        if v>D[y,x]: continue
        for a,b,s in nb:
            Y,X=y+a,x+b
            if 0<=Y<h and 0<=X<wd and M[Y,X] and v+s<D[Y,X]: D[Y,X]=v+s;heapq.heappush(q,(v+s,Y,X))
    return D
for nom,r,c in [("aknes",1440,990),("tafjord",560,2990)]:
    D=camino(r/4,c/4);np.save(f"dist_{nom}.npy",D)
    for g,(y,x) in dict(Geiranger=(2310,2110),Hellesylt=(2415,395),Tafjord=(860,3240)).items():
        w=D[y//4-12:y//4+12,x//4-12:x//4+12];print(nom,g,np.min(w)/1000)
