# prepara los planos ya calculados, de uno en uno, sin ahogar el render del hielo
import json,hashlib,os,m16
os.makedirs("seg16",exist_ok=True)
for i,(p,k0,k1) in enumerate(m16.planos()):
    if p[2]=="3" and p[3][0]=="hielo": continue
    q=f"seg16/{i:02d}_{hashlib.md5(json.dumps([p[2:4],k0,k1,m16.W,m16.FRE.get(p[3][0],m16.FR),m16.DIR]).encode()).hexdigest()[:8]}.mp4"
    if not os.path.exists(q): print(i,p[2],p[3][0],m16.hace(i,p,k0,k1,q),flush=True)
