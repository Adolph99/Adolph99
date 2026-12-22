"""satelite real alrededor del mapa (mismas pasadas de g3/g5) + union suave; el modelo por altura solo rellena huecos"""
exec(open("prep3.py").read().split("# --- anillo")[0].split("l=np.load")[0])
import re
src=open("prep3.py").read();cuerpo="B0="+src.split("B0=",1)[1]
cuerpo=cuerpo.replace("2500),g)]","1500),g)]").split("# junto al mapa bueno")[0];exec(cuerpo)
def rd(u):
    try:
        with rasterio.open("/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/32/V/"+u+"/TCI.tif") as f: return f.read(window=from_bounds(*B,f.transform),boundless=True,fill_value=0,out_shape=(3,H,W)).transpose(1,2,0).astype(np.float32)/255
    except Exception as e: return None
L=[]
for T_ in ["LN","MN","KN","LP","KP","MP"]:
    for sat in "BA":
        for v in (1,0): L.append(f"{T_}/2021/7/S2{sat}_32V{T_}_20210725_{v}_L2A")
L+=["MN/2025/8/S2B_32VMN_20250817_0_L2A","MP/2025/8/S2C_32VMP_20250825_0_L2A"]
with cf.ThreadPoolExecutor(8) as ex: A=[a for a in ex.map(rd,L) if a is not None]
print("escenas",len(A));S=np.zeros((H,W,3),np.float32);pes=np.zeros((H,W),np.float32)
ref=np.zeros((H,W,3),np.float32);ref[r0:r0+h,c0:c0+w]=np.asarray(Image.open("sog_tci.npy".replace("_tci.npy","_tex.png")).convert("RGB").resize((w,h),Image.BOX))/255.
for a in A:
    v=nd.binary_erosion(a.max(2)>0,iterations=4);u=v&(pes<.5)
    for k in range(3):
        ok=v&(ref[...,k]>0)&(d>5);
        if ok.sum()>5000: a[...,k]*=np.clip(np.median(ref[...,k][ok])/max(.01,np.median(a[...,k][ok])),.6,1.6)
    q=np.clip(nd.distance_transform_edt(v)/30,0,1)*(1-pes);S+=a*q[...,None];pes+=q
Lu=(S@[.3,.59,.11])[...,None];S=np.clip(Lu+(S-Lu)*.85,0,1);S=np.where(S>.72,.72+(S-.72)*.55,S)
o=np.clip(o,0,.72)*(1-pes[...,None])+S
# lagos: tono de agua sin orilla clara
Lm=o@[.3,.59,.11];lago=(d>5)&(g<.02)&(Lm<.10);lago=nd.binary_opening(lago);o[nd.binary_dilation(lago)]=[.06,.12,.14]
mar=d<=1.5;o[mar]=[.02,.06,.09];o=np.clip(o,0,.95).astype(np.float32);Image.fromarray((o*255).astype(np.uint8)).save("sogx_tex.png")
# el mapa bueno funde su borde (4 km) con lo de fuera
G=np.asarray(Image.open("sog_tex_n.png").convert("RGB")).astype(np.float32)/255;hh,ww=G.shape[:2];ex_=np.asarray(Image.fromarray((o[r0:r0+h,c0:c0+w]*255).astype(np.uint8)).resize((ww,hh),Image.BICUBIC))/255.
yy,xx=np.mgrid[0:hh,0:ww];e=np.minimum(np.minimum(xx,ww-1-xx),np.minimum(yy,np.maximum(2299-yy,0)))/(4000/40);e=np.clip(e+nd.gaussian_filter(rng.normal(size=(hh,ww)),12)*6,0,1);e=(e*e*(3-2*e))[...,None]
dd=np.load("sog_dem.npy");LG=G@[.3,.59,.11];gg=np.hypot(*np.gradient(nd.gaussian_filter(dd,1),40));lg=(dd>5)&(gg<.03)&(LG<.09);lg=nd.binary_opening(lg,iterations=2);qq=nd.gaussian_filter(nd.binary_dilation(lg,iterations=3).astype(np.float32),1)[...,None]
G=G*e+ex_*(1-e);G=G*(1-qq)+np.array([.06,.12,.14])*qq;Image.fromarray((np.clip(G,0,1)*255).astype(np.uint8)).save("sog_tex_m.png")
ao=np.asarray(Image.open("sog_ao.png").convert("L")).astype(np.float32)/255;q2=qq[...,0];Image.fromarray(((ao*e[...,0]+(1-e[...,0])*.95)*(1-q2)*255+q2*255).clip(0,255).astype(np.uint8)).save("sog_ao_m.png")
z=np.where(mar,-25,np.maximum(d,4)).astype(np.float32);z[r0+4:r0+920-4,c0+4:c0+w-4]=-400;np.save("sogx_z.npy",z)
v=o.copy();v[r0:r0+h,c0:c0+w]=np.asarray(Image.fromarray((np.clip(G,0,1)*255).astype(np.uint8)).resize((w,h),Image.BOX))/255.;Image.fromarray((v*255).astype(np.uint8)).resize((W//3,H//3)).save("h_x.jpg",quality=90)
