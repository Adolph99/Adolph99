"""montaje 16:9 sincronizado con la voz. FR = fotogramas 3D por segundo; FPS = video"""
import os,re,json,glob,sys,subprocess,hashlib
import numpy as np
from scipy.interpolate import PchipInterpolator
from PIL import Image
S=os.path.dirname(os.path.abspath(__file__));os.chdir(S)
W=int(os.environ.get("ANCHO","960"));H=W*9//16;FPS=24;FR=int(os.environ.get("FR","12"));DIR=os.environ.get("DIR3D","f16");LST="lst" if DIR=="f16" else "lst_"+DIR
FRE={} if os.environ.get("PLENO") else {"hielo":6,"ola":8,"tafjord":8,"vuelo":24,"dalsnibba":12}   # escenas con mallas pesadas a menos fps
from montaje import G as GV
RET=[2.0,2.5,3.25]+[4.0]*40   # retraso de la voz por grupo: entra a los 2 s y respira entre las primeras frases (multiplos de 1/24)
PAL=[[q[0],q[1],q[2],q[3]+RET[q[0]],q[4]+RET[q[0]]] for q in json.load(open("voz/palabras.json"))];COLA=2.6;FINV=226.05+RET[-1]
norm=lambda s:re.sub(r"[^\wáéíóúüñå]","",s.lower())
def tp(g,w,n=0):
    """instante en que empieza la palabra w (n-esima vez) del grupo g"""
    L=[q for q in PAL if q[0]==g and norm(q[2])==norm(w)];assert len(L)>n,(g,w);return L[n][3]
INI=[max(0,[q for q in PAL if q[0]==g][0][3]-.12) if g else 0. for g in range(len(GV))]+[FINV+COLA]
INI[2]-=.6   # la cascada entra en la pausa, antes de la frase
# planos: (grupo, desde_palabra|None, tipo, datos, rotulo)
# a: como f, pero con el agua y las nubes en movimiento (anim.py)
# f: id,(x,y,z) foto casi quieta (sin ningun movimiento)   v: id,t0,(x,y0),(x,y1),z   3: escena,[(palabra|"ini"|"fin",u)...]
P=[
(0,None,"v",(10345,1,(.5,.5),(.5,.5),1),""),
(2,None,"v",(365199,2,(.5,.5),(.5,.5),1),""),
(3,None,"3",("noruega",[("ini",20/49),("fin",1)],(20,49)),""),
(4,None,"3",("hielo",[("ini",0),("fin",.12)]),"Última glaciación"),
(5,None,"3",("lija",[("ini",0),("lija",.24),("Glaciación",.32),("trincheras",.74),("fin",1)]),"Esquema"),
(6,None,"3",("hielo",[("ini",.12),("retiró",.60),("entró",.76),("fin",.92)]),"Hace unos 10.000 años"),
(7,None,"v",(12020,4,(.5,.5),(.5,.5),1),""),
(8,None,"3",("sogne_mapa",[("ini",0),("Sognefjord",.10),("cinco",.72),("fin",1)]),"Sognefjord · unos 205 km"),
(9,None,"3",("sogne_corte",[("ini",0),("hondo",.13),("sube",.245),("entre",.28),("fin",.338)]),"Corte del fiordo · altura exagerada"),
(10,None,"3",("sogne_corte",[("ini",.345),("hielo",.44),("grueso",.55),("costa",.69),("fin",.818)]),"Corte del fiordo · altura exagerada"),
(11,None,"3",("sogne_corte",[("ini",.822),("Un",.83),("mar",.965),("fin",1)]),"Corte del fiordo · altura exagerada"),
(12,None,"3",("vuelo",[("ini",0),("fin",24/126)],(0,24)),"Geirangerfjord"),
(13,None,"a",(1760598,(.5,.40,1.0)),"Las Siete Hermanas"),
(14,None,"3",("colgados",[("ini",0),("glaciar",.15),("pequeños",.26),("Cuando",.38),("derritió",.50),("colgados",.70),("agua",.76),("fin",1)]),"Esquema"),
(15,None,"a",(2721378,(.60,.5,1.0)),"El Pretendiente"),
(16,None,"a",(3700371,(.42,.70,1.15)),"El Pretendiente"),
(17,None,"v",(165311,1,(.5,.6),(.5,.6),1),""),
(18,"Se","3",("harina",[("ini",0),("Flota",.16),("dispersa",.32),("ojos",.55),("azules",.70),("fin",1)]),"Harina glaciar"),
(19,None,"v",(218453,12,(.5,.5),(.5,.5),1),""),
(21,None,"a",(3691645,(.5,.27,1.0)),"Dalsnibba · 1.476 m"),
(22,None,"3",("skagefla",[("ini",0),("doscientos",.42),("agua",.64),("granja",.74),("fin",.84)]),""),
(23,None,"3",("skagefla",[("ini",.84),("Y",1)]),""),
(23,"Y","v",(10211,3,(.5,.5),(.5,.5),1.03),""),
(23,"granjero","v",(185226,4,(.5,.5),(.5,.5),1,1.55),""),
(25,None,"3",("aknes",[("ini",0),("Åknes",.20),("grieta",.36),("ladera",.58),("fin",1)]),"Åknes · zona aproximada"),
(26,None,"3",("ola",[("ini",.02),("cae",.14),("Geiranger",.62),("minutos",.97),("fin",1)]),"Simulación ilustrativa · ola exagerada"),
(27,None,"3",("tafjord",[("ini",0),("ladera",.22),("ola",.42),("fin",1)]),"Tafjord, 1934 · ola exagerada"),
(28,None,"3",("sensores",[("ini",0),("GPS",.08),("roca",.50),("fin",1)]),"Åknes · sensores ilustrativos"),
(29,None,"a",(4933256,(.5,.55,1.0)),"Geiranger"),
(30,None,"3",("cierre",[("ini",0),("fin",1)]),""),
(31,None,"v",(70462,2,(.5,.5),(.5,.5),1),""),
]
def planos():
    """-> lista con k0,k1 en fotogramas de video"""
    t=[INI[p[0]] if p[1] is None else tp(p[0],p[1])-.10 for p in P]+[INI[-1]];k=[round(x*FPS) for x in t]
    for i in range(len(P)): assert k[i+1]-k[i]>=18,(P[i],k[i+1]-k[i])
    return [(P[i],k[i],k[i+1]) for i in range(len(P))]
def curva(p,k0,k1):
    g=p[0];A=p[3][1];X=[];U=[]
    for w,u in A:
        x=k0/FPS if w=="ini" else (k1-1)/FPS if w=="fin" else min(tp(g,w),(k1-1)/FPS)
        if X and x<=X[-1]+.05: continue
        X.append(x);U.append(u)
    f=PchipInterpolator(X,U,extrapolate=False);return lambda t:float(np.nan_to_num(f(min(max(t,X[0]),X[-1])),nan=U[-1]))
def listas():
    """json por plano 3D con (u,salida) a FR fps; cada json se pasa a escenas.py"""
    os.makedirs(LST,exist_ok=True);o=[]
    for i,(p,k0,k1) in enumerate(planos()):
        if p[2]!="3": continue
        f=curva(p,k0,k1);fr=FRE.get(p[3][0],FR);n=int(np.ceil((k1-k0)/FPS*fr))+1;L=[(f(k0/FPS+j/fr),f"{S}/{DIR}/{i:02d}_{p[3][0]}/{j:04d}.jpg") for j in range(n)];json.dump(L,open(f"{LST}/{i:02d}_{p[3][0]}.json","w"));o.append((i,p[3][0],n))
    return o
def salida(q): return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p",q],stdin=subprocess.PIPE)
def hace(i,p,k0,k1,out):
    n=k1-k0;su=lambda t:t*t*(3-2*t)*.5+t*.5;tmp=out+".t.mp4"
    if p[2]=="f":
        d,a=p[3];b=a;im=Image.open(f"px/o/f{d}.jpg").convert("RGB");w,h=im.size;o=salida(tmp)
        for k in range(n):
            t=su(k/max(1,n-1));x,y,z=[u+(v-u)*t for u,v in zip(a,b)];cw=min(w,h*W/H)/z;ch=cw*H/W;X=min(max(x*w-cw/2,0),w-cw);Y=min(max(y*h-ch/2,0),h-ch)
            o.stdin.write(im.transform((W,H),Image.Transform.EXTENT,(X,Y,X+cw,Y+ch),Image.Resampling.BICUBIC).tobytes())
        o.stdin.close();o.wait()
    elif p[2]=="a":
        import anim;o=salida(tmp)
        for q in anim.anima(p[3][0],p[3][1],W,H,n,FPS): o.stdin.write(q.tobytes())
        o.stdin.close();o.wait()
    elif p[2]=="v":
        d,t0,a,b,z,*gm=p[3];subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t0),"-i",f"px/o/v{d}.mp4","-an","-vf",f"fps={FPS},scale={round(W*z/2)*2}:{round(H*z/2)*2}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-ow)*{a[0]}:(ih-oh)*({a[1]}+({b[1]}-{a[1]})*(n/{n})),{f'eq=gamma={gm[0]}:contrast=1.08,' if gm else ''}tpad=stop_mode=clone:stop_duration=3","-frames:v",str(n),"-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p",tmp],check=True)
    else:
        L=[q for _,q in json.load(open(f"{LST}/{i:02d}_{p[3][0]}.json"))]
        if not all(os.path.exists(q) for q in L): return False
        L=[r if os.path.exists(r) else q for q in L for r in [q.replace("/f1080/","/f1080l/")]]   # version con el agua limpia (lagos.py)
        fr=FRE.get(p[3][0],FR);T=p[3][2] if len(p[3])>2 and not os.environ.get("PLENO") else None
        if T: L=L[T[0]:T[1]+1];fr=round((T[1]-T[0])*FPS/(n-1),4)   # solo un tramo, mas lento
        ls=out+".txt";open(ls,"w").write("".join(f"file '{q}'\n" for q in L+[L[-1]]*3));mi="" if fr==FPS else f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
        subprocess.run(["ffmpeg","-v","error","-y","-r",str(fr),"-f","concat","-safe","0","-i",ls,"-vf",f"setpts=N/({fr}*TB),{mi}scale={W}:{H}:flags=lanczos,tpad=stop_mode=clone:stop_duration=2","-frames:v",str(n),"-r",str(FPS),"-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p",tmp],check=True)
    os.replace(tmp,out);return True
def segs():
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs("seg16",exist_ok=True);J=[]
    for i,(p,k0,k1) in enumerate(planos()):
        J.append((i,p,k0,k1,f"seg16/{i:02d}_{hashlib.md5(json.dumps([p[2:4],k0,k1,W,FRE.get(p[3][0],FR),DIR]).encode()).hexdigest()[:8]}.mp4"))
    def g(j): return os.path.exists(j[4]) or hace(*j)
    with ThreadPoolExecutor(3) as ex: R=list(ex.map(g,J))
    return J,[j[1][3][0] for j,r in zip(J,R) if not r]
if __name__=="__main__":
    if sys.argv[1]=="listas": o=listas();print(o,"total",sum(x[2] for x in o))
    else: J,f=segs();print("planos",len(J),"faltan",f)
