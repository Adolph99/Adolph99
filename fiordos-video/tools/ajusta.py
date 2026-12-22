"""cada segmento con su numero exacto de fotogramas"""
import subprocess,re,os,json
from concurrent.futures import ThreadPoolExecutor
import montaje as m,numpy as np
S=json.load(open("montaje.json"))["segs"];E=[]
for tx,pl,_ in m.G:
    n=round(m.dur(tx)*24);pes=[3 if p[0]=="3" and p[1]=="harina" else 1 for p in pl];ac=np.round(np.cumsum([0]+pes)/sum(pes)*n).astype(int);E+=[int(b-a) for a,b in zip(ac,ac[1:])]
cu=lambda s:int(subprocess.check_output(["ffprobe","-v","error","-count_packets","-select_streams","v","-show_entries","stream=nb_read_packets","-of","csv=p=0",s]).decode().strip().strip(","))
def f(a):
    s,n=a;c=cu(s)
    if c==n: return
    # reparte el estiramiento por todo el plano para que cuadre con las etiquetas
    print("CORTO",s,c,n)
with ThreadPoolExecutor(3) as ex: list(ex.map(f,zip(S,E)))
print(sum(cu(s) for s in S)/24,"esperado",sum(E)/24)
