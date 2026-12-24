"""dibuja etiquetas/lineas ancladas sobre cada plano 3D, une, subtitula y mezcla la voz.  python3 final16.py salida.mp4 [crf]"""
import os,sys,json,subprocess,hashlib
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw,ImageFont
import m16
W,H,FPS=m16.W,m16.H,m16.FPS;E=W/960;SS=2;K=E*SS
FN="/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"
su=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
OR=(255,186,56)
def tramo(P,e):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];L=d[-1]*e
    if e<=0: return None
    j=np.searchsorted(d,L);Q=P[:max(1,j)];q=[np.interp(L,d,P[:,0]),np.interp(L,d,P[:,1])];return np.vstack([Q,q])
def linea(g,P,col,w,a=255):
    if P is None or len(P)<2: return
    q=[(float(x)*K,float(y)*K) for x,y in P];g.line(q,fill=(10,20,32,int(a*.55)),width=int((w+2.4)*K),joint="curve");g.line(q,fill=col+(a,),width=max(1,int(w*K)),joint="curve")
    for x,y in (q[0],q[-1]): r=w*K/2;g.ellipse((x-r,y-r,x+r,y+r),fill=col+(a,))
def etiqueta(g,tx,x,y,dx,dy,al,F):
    b=g.textbbox((0,0),tx,font=F);tw=(b[2]-b[0])/K;an=tw/2+13;X=min(max(x+dx,an+14),946-an);Y=min(max(y+dy,60),452);a=lambda v:int(v*al)
    borde=Y+15 if y>Y else Y-15
    if abs(y-Y)<18: bx=X+an if x>X else X-an;p0=(bx,Y)
    else: p0=(min(max(x,X-an+16),X+an-16),borde)
    g.line([(p0[0]*K,p0[1]*K),(x*K,y*K)],fill=(255,255,255,a(235)),width=int(1.7*K))
    for r,c in ((6.2,(10,22,34,a(200))),(4.6,OR+(a(255),))): g.ellipse(((x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K),fill=c)
    g.rounded_rectangle(((X-an)*K,(Y-16)*K,(X+an)*K,(Y+16)*K),radius=8*K,fill=(9,24,38,a(205)));g.text((X*K,Y*K),tx,font=F,anchor="mm",fill=(255,255,255,a(255)))
def plano(j):
    i,p,k0,k1,seg=j
    if p[2]!="3": return seg
    esc=p[3][0];fe=f"etq16/{esc}.json"
    if not os.path.exists(fe) or not os.path.exists(seg): return seg
    D=json.load(open(fe))
    if not D["et"] and not D["tr"]: return seg
    n=k1-k0;out="lab16/"+hashlib.md5((open(fe).read()+open(__file__).read()+seg+str(os.path.getmtime(seg))).encode()).hexdigest()[:10]+f"_{i:02d}.mp4"
    if os.path.exists(out): return out
    f=m16.curva(p,k0,k1);U=[f((k0+k)/FPS) for k in range(n)];F=ImageFont.truetype(FN%"Bold",int(21*K))
    ET=[]
    for tx,dx,dy,P in D["et"]:
        P=np.array(P);v=[]
        for k,u in enumerate(U):
            if P[0,0]<=u<=P[-1,0]:
                x,y=np.interp(u,P[:,0],P[:,1]),np.interp(u,P[:,0],P[:,2])
                if tx=="250 m":   # el punto va en la mitad visible de la linea, por encima del subtitulo
                    a,b=np.array(D["tr"]["alto"])[int(min(u,1)*300)][:2];q=min(1,max(0,(min(440,(a[1]+b[1])/2)-a[1])/(b[1]-a[1])));x,y=a+(b-a)*q
                if 12<x<948 and -8<y<532: v.append((k,x,max(y,4)))
        if len(v)>=20: ET.append((tx,dx,dy,{k:(x,y) for k,x,y in v},v[0][0],v[-1][0]))
    TR={q:np.array(v) for q,v in D["tr"].items()}
    def pt(q,u): a=u*300;b=min(int(a),299);return TR[q][b]+(TR[q][b+1]-TR[q][b])*(a-b)
    R=subprocess.Popen(["ffmpeg","-v","error","-i",seg,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE);o=m16.salida(out+".t.mp4")
    for k in range(n):
        b=R.stdout.read(W*H*3)
        if len(b)<W*H*3: raise SystemExit(f"corto {seg} {k}/{n}")
        u=U[k];im=Image.new("RGBA",(W*SS,H*SS),(0,0,0,0));g=ImageDraw.Draw(im);t=(k0+k)/FPS
        if "ruta" in TR: linea(g,tramo(pt("ruta",u),su((u-.06)/.72)),OR,3.2)
        if "alto" in TR:
            P=pt("alto",u);linea(g,tramo(P[:2],su((u-.42)/.20)),OR,3)
            if u>.62: linea(g,tramo(P[1:],su((u-.62)/.08)),OR,3)
        if "zona" in TR and esc=="aknes" and u>.52:
            a=su((u-.52)/.08);q=[(float(x)*K,float(y)*K) for x,y in pt("zona",u)];g.polygon(q,fill=(255,120,40,int(78*a)));g.line(q+[q[0]],fill=(255,150,70,int(215*a)),width=int(2*K),joint="curve")
        if "grieta" in TR: linea(g,tramo(pt("grieta",u),1 if esc=="sensores" else su((u-.22)/.16)),(255,84,48),3.4)
        if "sensores" in TR and esc=="sensores":
            for s,(x,y) in enumerate(pt("sensores",u)):
                a=su((u-.08-.05*s)/.04)
                if a<=0: continue
                w=(t*.9-s*.13)%1;r=5+20*w;g.ellipse(((x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K),outline=(90,235,255,int(220*(1-w)*a)),width=int(2*K));r=4.6;g.ellipse(((x-r-1.6)*K,(y-r-1.6)*K,(x+r+1.6)*K,(y+r+1.6)*K),fill=(8,26,40,int(220*a)));g.ellipse(((x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K),fill=(120,240,255,int(255*a)))
        for tx,dx,dy,v,a,z in ET:
            if k in v: etiqueta(g,tx,*v[k],dx,dy,su(min((k-a+1)/8,(z-k+1)/8 if z<n-1 else 1)),F)
        ba=Image.frombytes("RGB",(W,H),b)
        if im.getbbox(): im=im.resize((W,H),Image.Resampling.BOX) if SS>1 else im;ba.paste(im,(0,0),im)
        if p[0]==11: z=1+.07*k/(n-1);cw,ch=W/z,H/z;X,Y=(W-cw)*.62,(H-ch)*.55;ba=ba.transform((W,H),Image.Transform.EXTENT,(X,Y,X+cw,Y+ch),Image.Resampling.BICUBIC)   # el corte termina casi quieto: acercamiento lento
        o.stdin.write(ba.tobytes())
    o.stdin.close();o.wait();R.wait();os.replace(out+".t.mp4",out);return out
def ts(x): x=round(x*100);return f"{x//360000}:{x//6000%60:02d}:{x//100%60:02d}.{x%100:02d}"
def subs():
    """una linea por subtitulo: corta por frases y, si no caben, por el mejor punto (coma, antes de nexo, mitades parejas)"""
    L=[];MX=52;PAL=m16.PAL;fr=[];c=[]
    for a,q in enumerate(PAL):
        c.append(q)
        if q[2][-1] in ".?!…:" or a+1==len(PAL) or PAL[a+1][0]!=q[0]: fr.append(c);c=[]
    tx=lambda c:" ".join(q[2] for q in c)
    def parte(c):
        if len(tx(c))<=MX: return [c]
        b=None
        for k in range(1,len(c)):
            x,y=len(tx(c[:k])),len(tx(c[k:]));m=abs(x-y)*.55
            if c[k-1][2][-1]==",": m-=16
            if m16.norm(c[k][2]) in("y","que","a","de","en","por","con","sin","como","cuando","sobre","hasta","o","al","para"): m-=6
            if m16.norm(c[k-1][2]) in("y","que","a","de","del","en","por","con","sin","como","el","la","los","las","un","una","unos","unas","al","se","lo","más","casi","mil","su","sus","muy","varios","esos","poco","sobre","hasta","doscientos","cuando","mis","mismas","no"): m+=14
            if m16.norm(c[k][2]) in("metros","kilómetros","personas","mil"): m+=24   # no separar la cifra de su unidad
            if b is None or m<b[0]: b=(m,k)
        return parte(c[:b[1]])+parte(c[b[1]:])
    T=[]
    for c in fr: T+=parte(c)
    U=[T[0]]                      # junta frases muy cortas seguidas del mismo grupo
    for c in T[1:]:
        if U[-1][0][0]==c[0][0] and len(tx(U[-1]))+1+len(tx(c))<=34 and U[-1][-1][2][-1] not in "?:": U[-1]=U[-1]+c
        else: U.append(c)
    L=[[c[0][3],c[-1][4],tx(c)] for c in U]
    for x,y in zip(L,L[1:]): x[1]=y[0]-.03 if y[0]-x[1]<.5 else x[1]+.35
    L[-1][1]+=.6;return L
def main():
    os.makedirs("lab16",exist_ok=True);J,fal=m16.segs()
    if fal: print("FALTAN",fal)
    if fal and "--parcial" not in sys.argv: raise SystemExit(1)
    J=[j for j in J if os.path.exists(j[4])]
    with ProcessPoolExecutor(3) as ex: S=list(ex.map(plano,J))
    for j,s in zip(J,S):
        q=int(subprocess.check_output(["ffprobe","-v","error","-count_packets","-select_streams","v","-show_entries","stream=nb_read_packets","-of","csv=p=0",s]).decode().strip().strip(","))
        if q!=j[3]-j[2]: print("CORTO",s,q,j[3]-j[2]);raise SystemExit(1)
    open("lista16.txt","w").write("".join(f"file '{os.path.abspath(s)}'\n" for s in S))
    A=f"""[Script Info]
PlayResX: 960
PlayResY: 540
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: S,Liberation Sans,31,&H00FFFFFF,&H00FFFFFF,&H50201408,&H90000000,1,0,0,0,100,100,0,0,1,2.3,1.2,2,30,30,26,1
Style: R,Liberation Sans,20,&H00FFFFFF,&H00FFFFFF,&H60201408,&H90000000,0,0,0,0,100,100,1.1,0,1,1.5,.8,7,28,28,22,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    for a,b,x in subs(): A+=f"Dialogue: 0,{ts(a)},{ts(b)},S,,0,0,0,,{x}\n"
    ro=[]
    for i,p,k0,k1,s in J:
        if not p[4]: continue
        if ro and ro[-1][2]==p[4] and ro[-1][1]==k0: ro[-1][1]=k1
        else: ro.append([k0,k1,p[4]])
    for a,b,x in ro: A+=f"Dialogue: 0,{ts(a/FPS)},{ts(b/FPS)},R,,0,0,0,,{{\\fad(350,250)}}{x}\n"
    open("sub16.ass","w").write(A)
    if "--parcial" in sys.argv: print("etiquetas hechas");return
    T=m16.INI[-1];crf=sys.argv[2] if len(sys.argv)>2 else "27"
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","lista16.txt","-i","mezcla16.wav","-map","0:v","-map","1:a","-vf",f"eq=saturation=1.05:contrast=1.02:gamma=1.03,gradfun=1.6:20,vignette=PI/12,ass=sub16.ass,fade=t=out:st={T-1.2:.2f}:d=1.2","-af",f"afade=t=out:st={T-2:.2f}:d=2","-c:v","libx264","-preset","medium","-crf",crf,"-c:a","aac","-b:a","160k","-movflags","+faststart",sys.argv[1]],check=True);print("listo",sys.argv[1],os.path.getsize(sys.argv[1])//10**6,"MB")
if __name__=="__main__": main()
