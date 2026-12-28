"""python video.py salida --ancho 540 --fps 30 [--parte i/n] [--audio a.wav] [--crf 21] | --cuadros s1,s2 | --zona"""
import sys,os,argparse,subprocess,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import motor as M
p=argparse.ArgumentParser();p.add_argument('sal');p.add_argument('--ancho',type=int,default=540);p.add_argument('--fps',type=float,default=30);p.add_argument('--parte',default='0/1');p.add_argument('--crf',default='18');p.add_argument('--cuadros');p.add_argument('--zona',action='store_true');p.add_argument('--fila',type=int,default=8);a=p.parse_args()
M.L.W=a.ancho;M.L.H=a.ancho*16//9;M.L.K=a.ancho/1080
import escenas as E
PL=E.planos();FN={e[0]:e[2] for e in E.ESC};act=[None,None]
def cuadro(f):
    t=f/a.fps;n=[q[0] for q in PL if q[1]<=t<q[2]] or [PL[-1][0]]
    if act[0]!=n[0]: act[0]=n[0];act[1]=FN[n[0]]()
    o=act[1](t)
    if not getattr(act[1],'listo',False): o=M.acaba(o,f)
    o=np.clip(M.subtitula(M.gradua(o,n[0]),t),0,1)
    if a.zona: z=np.full((M.L.H,M.L.W,1),.5);z[int(.18*M.L.H):int(.70*M.L.H),int(.08*M.L.W):int(.85*M.L.W)]=1;o=o*z
    return (o*255+.5).astype(np.uint8)
if a.cuadros:
    import cv2,time;I=[]
    for x in a.cuadros.split(','): z=time.time();I.append(cuadro(round(float(x)*a.fps)));print(x,act[0],round(time.time()-z,2),flush=True)
    while len(I)%a.fila and len(I)>a.fila: I.append(np.zeros_like(I[0]))
    F=min(a.fila,len(I));cv2.imwrite(a.sal,np.vstack([np.hstack(I[i:i+F]) for i in range(0,len(I),F)])[...,::-1]);sys.exit()
N=int(PL[-1][2]*a.fps);i,n=map(int,a.parte.split('/'));u,v=N*i//n,N*(i+1)//n
f=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{M.L.W}x{M.L.H}','-r',str(a.fps),'-i','-','-c:v','libx264','-preset','medium','-crf',a.crf,'-pix_fmt','yuv420p',a.sal],stdin=subprocess.PIPE)
for k in range(u,v): f.stdin.write(cuadro(k).tobytes())
f.stdin.close();sys.exit(f.wait())
