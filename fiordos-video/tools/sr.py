import subprocess,os
from PIL import Image
import m16
for p in m16.P:
    if p[2]!="a": continue
    d,(x,y,z)=p[3];q=f"px/o2x/f{d}.png"
    if os.path.exists(q): continue
    im=Image.open(f"px/o/f{d}.jpg").convert("RGB");w,h=im.size;cw=min(w,h*16/9)/z;ch=cw*9/16;X=int(min(max(x*w-cw/2,0),w-cw));Y=int(min(max(y*h-ch/2,0),h-ch));B=(max(0,X-8),max(0,Y-8),min(w,int(X+cw)+8),min(h,int(Y+ch)+8))
    c=im.crop(B);open("srjs/a.raw","wb").write(c.tobytes());subprocess.run(["node","sr.js","a.raw","b.raw",str(c.size[0]),str(c.size[1])],cwd="srjs",check=True)
    o=im.resize((w*2,h*2),3);o.paste(Image.frombytes("RGB",(c.size[0]*2,c.size[1]*2),open("srjs/b.raw","rb").read()),(B[0]*2,B[1]*2));o.save(q+".t.png");os.replace(q+".t.png",q);print("OK",d,flush=True)
