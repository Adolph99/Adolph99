"""montaje provisional: tiempos estimados por palabras; con la voz real solo cambia DUR"""
import os,re,subprocess,sys,glob,json,hashlib
import numpy as np
from PIL import Image
S=os.path.dirname(os.path.abspath(__file__));os.chdir(S);W,H,FPS=540,960,24
# (texto, [planos], rotulo)   plano: ("f",id,x0,x1,z0,z1) foto | ("v",id,t0,x) video | ("3",escena,u0,u1)
G=[
("Mira cómo cae esta montaña. Más de mil metros de roca, directo al mar.",[("v",304761,1,.5),("f",5838582,.10,.30,1.0,1.12)],""),
("Sin playa. Sin arena. Solo pared, y agua color turquesa.",[("v",388206,0,.5),("f",3811244,.35,.62,1.0,1.08)],""),
("Desde arriba saltan cascadas de cientos de metros. Y ahí abajo, ese puntito blanco es un crucero.",[("f",287070,.5,.5,1.0,1.15),("f",6073537,.30,.42,1.0,1.35)],""),
("Son los fiordos de Noruega. Y todo esto lo talló el hielo.",[("3","noruega",0,1)],""),
("Durante la última glaciación, este paisaje estaba enterrado. En algunas zonas, bajo casi tres kilómetros de hielo.",[("3","hielo",0,.20)],"Última glaciación"),
("Y ese hielo se movía muy lento, arrastrando rocas, como una lija gigante. Glaciación tras glaciación, convirtió valles de río en trincheras con forma de U.",[("3","lija",0,1)],"Esquema"),
("Hace unos diez mil años, el hielo se retiró. Y entró el mar.",[("3","hielo",.20,.97)],"Hace unos 10.000 años"),
("Eso es un fiordo: la cicatriz de un glaciar, llena de agua salada.",[("v",12020,4,.35)],""),
("Ahora, lo raro. El más largo de Noruega, el Sognefjord, mide unos doscientos cinco kilómetros. Y tiene unos mil trescientos metros de profundidad.",[("3","sogne_mapa",0,1)],"Sognefjord · 205 km"),
("Lo lógico sería que, al llegar al océano, fuera todavía más hondo. Pues no. En la salida, el fondo sube de golpe, y quedan entre cien y doscientos metros de agua.",[("3","sogne_corte",0,.345)],"Corte del fiordo · altura exagerada"),
("¿Por qué? Porque tierra adentro el hielo iba encajonado, grueso, con muchísima fuerza. Al llegar a la costa se abrió, se hizo más delgado y dejó de excavar.",[("3","sogne_corte",.345,.82)],"Corte del fiordo · altura exagerada"),
("Un río no puede cavar un hoyo más de un kilómetro por debajo del mar. Un glaciar, sí.",[("3","sogne_corte",.82,1)],"Corte del fiordo · altura exagerada"),
("Pero el más famoso es otro: el Geirangerfjord. Quince kilómetros, Patrimonio de la Humanidad.",[("3","vuelo",0,1)],"Geirangerfjord"),
("Aquí están las Siete Hermanas: siete chorros de agua, uno al lado del otro. El más alto cae doscientos cincuenta metros en caída libre.",[("f",1760598,.5,.5,1.0,1.12),("f",7229975,.5,.5,1.25,1.0)],"Las Siete Hermanas"),
("¿Y por qué hay cascadas colgadas a mitad de la pared? Otra vez, el hielo. El glaciar grande cavó muy hondo. Los pequeños, a los lados, cavaron menos. Cuando todo se derritió, muchos de esos valles quedaron colgados en el aire. Y su agua no tiene más remedio que saltar.",[("3","colgados",0,1)],"Esquema"),
("Justo enfrente cae otra cascada: el Pretendiente. Dice la leyenda que les pidió matrimonio a las hermanas, una y otra vez. Todas dijeron que no.",[("f",2721378,.55,.85,1.0,1.1),("f",3611433,.5,.5,1.0,1.18)],"El Pretendiente"),
("Y el pobre se dio a la bebida. Por eso, dicen, en su cascada se ve la forma de una botella.",[("f",3700371,.5,.4,1.0,1.6)],"El Pretendiente"),
("¿Y ese color del agua? No es un filtro.",[("v",165311,1,.45)],""),
("Los glaciares muelen la roca hasta convertirla en un polvo finísimo. Se llama harina glaciar. Flota en el agua, dispersa la luz, y a tus ojos llegan sobre todo los azules y los verdes.",[("f",5094821,.5,.5,1.0,1.15),("3","harina",0,1)],"Harina glaciar"),
("O sea, que estás viendo montaña molida.",[("f",3351522,.45,.70,1.0,1.0)],""),
("Para verlo desde arriba, subes por la Carretera de las Águilas. Once curvas cerradas, hasta unos seiscientos veinte metros.",[("f",926230,.25,.45,1.0,1.08),("f",2542116,.15,.5,1.0,1.05)],""),
("Y si quieres más, está Dalsnibba, a casi mil quinientos metros. Desde ahí, el fiordo parece una maqueta.",[("f",3691645,.5,.5,1.0,1.12),("3","dalsnibba",0,1)],"Dalsnibba · 1.476 m"),
("Ahora mira esa repisa. A doscientos cincuenta metros sobre el agua hay una granja: Skageflå.",[("3","skagefla",0,.72)],""),
("Ahí vivió gente desde la Edad Media hasta mil novecientos dieciséis. Y durante un tiempo, se cuenta, solo se llegaba por una escalera de madera. Dice la leyenda que, cuando venía el cobrador de impuestos, el granjero simplemente… recogía la escalera.",[("3","skagefla",.72,1),("f",2721391,.35,.55,1.0,1.1),("v",10211,3,.25)],""),
("Pero toda esta belleza tiene un lado peligroso.",[("f",926230,.60,.45,1.1,1.0)],""),
("En el fiordo de al lado hay una montaña que se está abriendo. Se llama Åknes. Tiene una grieta, y partes de la ladera avanzan varios centímetros al año.",[("3","aknes",0,1)],"Åknes · zona aproximada"),
("Si un gran bloque cae al fiordo, el agua no tiene hacia dónde escapar. Se levanta. Los estudios calculan que en Geiranger podría subir más de treinta metros por la ladera. Y llegaría en cuestión de minutos.",[("3","ola",0,1)],"Simulación ilustrativa · ola exagerada"),
("No es ciencia ficción. En mil novecientos treinta y cuatro, muy cerca, en Tafjord, una ladera cayó al agua. La ola superó los sesenta metros cerca del derrumbe. Murieron unas cuarenta personas.",[("3","tafjord",0,1)],"Tafjord, 1934 · ola exagerada"),
("Por eso hoy vigilan Åknes las veinticuatro horas, con GPS, láseres, radar y sensores dentro de la roca. Nadie sabe cuándo caerá. La idea es que la montaña avise antes.",[("3","sensores",0,1)],"Åknes · sensores ilustrativos"),
("Y aun así, en Geiranger viven poco más de doscientas personas. Al pie de las mismas paredes que lo hacen hermoso y peligroso.",[("f",6963913,.35,.6,1.0,1.12),("f",4933256,.6,.4,1.1,1.0)],"Geiranger"),
("Porque un fiordo no es un paisaje terminado. El hielo lo abrió, el mar lo llenó, y la montaña todavía se mueve.",[("3","cierre",0,1)],""),
("Ahora dime tú: ¿vivirías en una granja colgada a doscientos cincuenta metros, sabiendo todo esto? Te leo en los comentarios.",[("f",3894800,.35,.60,1.0,1.12)],""),
]
def dur(t): return len(re.findall(r"\w+",t))/2.75+.32*len(re.findall(r"[.?!:…]",t))+.13*t.count(",")+.25
def salida(p): return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p",p],stdin=subprocess.PIPE)
def plano(p,n,out):
    if p[0]=="f":
        _,i,x0,x1,z0,z1=p;im=Image.open(f"px/o/f{i}.jpg").convert("RGB");w,h=im.size;o=salida(out)
        for k in range(n):
            t=k/max(1,n-1);z=z0+(z1-z0)*t;c=min(h,w*H/W)/z;a=c*W/H;x=(x0+(x1-x0)*t)*w;x=min(max(x-a/2,0),w-a);y=(h-c)/2
            o.stdin.write(im.transform((W,H),Image.Transform.EXTENT,(x,y,x+a,y+c),Image.Resampling.BICUBIC).tobytes())
        o.stdin.close();o.wait()
    elif p[0]=="v":
        _,i,t0,x=p;subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t0),"-i",f"px/o/v{i}.mp4","-frames:v",str(n),"-an","-vf",f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-ow)*{x}:(ih-oh)/2","-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p",out],check=True)
    else:
        _,e,u0,u1=p;F=sorted(glob.glob(f"f/{e}/*.jpg"));N=len(F);a,b=int(u0*(N-1)),max(int(round(u1*(N-1))),int(u0*(N-1))+2);b=min(b,N-1);L=F[a:b+1];r=(len(L)-1)/(n/FPS)
        lst=out+".txt";open(lst,"w").write("".join(f"file '{S}/{f}'\n" for f in L+[L[-1]]))
        # interpolacion de movimiento entre fotogramas renderizados
        subprocess.run(["ffmpeg","-v","error","-y","-r",f"{r:.5f}","-f","concat","-safe","0","-i",lst,"-frames:v",str(n),"-vf",f"setpts=N/({r:.5f}*TB),scale={W}:{H}:flags=lanczos,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,tpad=stop_mode=clone:stop_duration=2","-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p",out],check=True)
def listo(e): 
    return os.path.exists("log/avance.txt") and re.search(rf"^{e} ",open("log/avance.txt").read(),re.M)
if __name__=="__main__":
    t=0;etq=[];segs=[];sub=[];falta=set()
    for g,(tx,pl,ro) in enumerate(G):
        d=dur(tx);n=round(d*FPS);pes=[3 if p[0]=="3" and p[1]=="harina" else 1 for p in pl];ac=np.round(np.cumsum([0]+pes)/sum(pes)*n).astype(int)
        for k,p in enumerate(pl):
            m=int(ac[k+1]-ac[k]);h=hashlib.md5(json.dumps([p,m]).encode()).hexdigest()[:8];out=f"seg/{g:02d}{k}_{h}.mp4";segs.append((out,p,m));p[0]=='3' and etq.append([t+int(ac[k])/FPS,m,p[1],p[2],p[3]])
            if p[0]=="3" and not listo(p[1]): falta.add(p[1]);continue
            if not os.path.exists(out): plano(p,m,out)
        # subtitulos por frases cortas
        fr=[x.strip() for x in re.findall(r"[^,.:?!…]+[,.:?!…]*",tx) if x.strip()];tr=[]
        for f in fr:
            ws=f.split()
            while len(ws)>7: c=len(ws)//2 if len(ws)<14 else 6;tr.append(" ".join(ws[:c]));ws=ws[c:]
            tr.append(" ".join(ws))
        ps=np.array([len(x)+4*(x[-1] in ".?!:…") for x in tr],float);cu=np.concatenate([[0],np.cumsum(ps)/ps.sum()])*(d-.1)
        for a,b,x in zip(cu,cu[1:],tr): sub.append((t+a,t+b,x))
        if ro: sub.append((t+.3,t+d-.1,"@"+ro))
        t+=n/FPS
    json.dump(dict(total=t,segs=[s[0] for s in segs],sub=sub,etq=etq),open("montaje.json","w"),ensure_ascii=False);print("total",round(t,1),"s · faltan:",sorted(falta))
