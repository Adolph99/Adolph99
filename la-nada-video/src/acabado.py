"""PNG RGBA de cada escena + subtítulos -> vídeo. La nada (alfa 0) es un color liso: sin grano, sin viñeta, sin luz.
python acabado.py carpeta salida.mp4 --fps 24 --ancho 540 [--audio a.wav] [--crf 23] [--zona] [--cuadros s1,s2]"""
import sys,os,json,argparse,subprocess,math,re,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter as G,median_filter as MF,zoom
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/src')
p=argparse.ArgumentParser();p.add_argument('ent');p.add_argument('sal');p.add_argument('--fps',type=float,default=24);p.add_argument('--ancho',type=int,default=540);p.add_argument('--audio');p.add_argument('--crf',default='22');p.add_argument('--zona',action='store_true');p.add_argument('--cuadros');p.add_argument('--parte',default='0/1');a=p.parse_args()
W=a.ancho;H=W*16//9;K=W/1080;NADA=np.array([236,230,216.])/255;TINTA=np.array([30,34,42.])/255
P=json.load(open(R+'/datos/palabras.json'));PL=json.load(open(R+'/datos/planos.json'));DUR=PL[-1][2]
# --- subtítulos: grupos cortos que respetan las pausas
S=[];g=[]
def cierra():
    global g
    if g: S.append([g[0]['a']-.05,g[-1]['b'],' '.join(x['p'] for x in g)]);g=[]
FL={'el','la','los','las','un','una','de','del','al','a','en','y','que','no','se','tu','ni','por','es','para','con','sino','esa','lo','ha','han'}
for i,w in enumerate(P):
    g.append(w);n=len(' '.join(x['p'] for x in g));q=P[i+1] if i+1<len(P) else None
    if re.search(r'[.,:?!…]$',w['p']) or q is None or q['f']!=w['f']: cierra()
    elif n+1+len(q['p'])>23 or (n>=13 and re.sub(r'\W','',w['p'].lower()) not in FL):
        k=[]
        while len(g)>1 and re.sub(r'\W','',g[-1]['p'].lower()) in FL: k.insert(0,g.pop())
        cierra();g=k
i=0
while i<len(S)-1:            # une restos muy cortos
    if len(S[i+1][2])<=7 and len(S[i][2])+len(S[i+1][2])<22 and S[i][2][-1] not in '.?…:': S[i][1]=S[i+1][1];S[i][2]+=' '+S.pop(i+1)[2]
    else: i+=1
for i,s in enumerate(S): s[1]=min(s[1]+.45,S[i+1][0]) if i+1<len(S) else min(s[1]+.4,DUR)
_c={}
def rotulo(tx):
    if tx in _c: return _c[tx]
    z=int(92*K);f=ImageFont.truetype(R+'/public/fonts/bc600.ttf',z)
    while f.getlength(tx)>W*.70: z-=1;f=ImageFont.truetype(R+'/public/fonts/bc600.ttf',z)
    m=Image.new('L',(W,H));ImageDraw.Draw(m).text((W*.485,H*.645),tx,font=f,fill=255,anchor='mm');m=np.asarray(m,float)/255;_c.clear();_c[tx]=(m,G(m,5*K*2)*.9);return _c[tx]
yy,xx=np.mgrid[-1:1:H*1j,-1:1:W*1j];VI=(1-.30*np.clip(np.hypot(xx*.8,yy)-.45,0,1)**1.6)[...,None]
def cuadro(f):
    t=f/a.fps;e=[q for q in PL if q[1]<=t<q[2]] or [PL[-1]];im=np.asarray(Image.open(f'{a.ent}/{e[0][0]}/{f:05d}.png').convert('RGBA'),float)/255
    if im.shape[1]!=W: im=np.stack([zoom(im[...,c],(H/im.shape[0],W/im.shape[1]),order=1) for c in range(4)],-1)
    A=im[...,3];C=im[...,:3]*A[...,None]
    if A.min()<.98: B=np.clip((G(MF(A,3),.55)-.22)/.62,0,1)
    else: B=A
    C=C/np.maximum(A,.05)[...,None];C=np.where(A[...,None]<.05,0,C)
    l=C*np.clip((C.max(-1,keepdims=True)-.62)/.38,0,1)*B[...,None];d=l[::4,::4];bl=np.stack([zoom(G(d[...,c],9*K*2/4*1.2)*.5+G(d[...,c],34*K*2/4)*.55,4,order=1)[:H,:W] for c in range(3)],-1)
    if bl.shape[:2]!=(H,W): bl=np.pad(bl,((0,H-bl.shape[0]),(0,W-bl.shape[1]),(0,0)),mode='edge')
    C=1-(1-np.clip(C,0,1))*(1-np.clip(bl*.75,0,1));C=C*VI;g_=np.random.default_rng(f);C=C+g_.normal(0,.013,(H,W,1))*(.35+.65*(1-C.mean(-1,keepdims=True)))
    if e[0][0]=='quiebra' and B[int(.60*H):int(.69*H),int(.15*W):int(.82*W)].mean()<.5:   # grietas finas: se apartan del subtítulo
        for s in S:
            if s[0]<=t<s[1]: B=B*(1-np.clip(G(rotulo(s[2])[0],9*K*2)*4,0,1)*min(1,(t-s[0])/.10+.25))
    M=B[...,None];o=C*M+NADA*(1-M)
    for s in S:
        if s[0]<=t<s[1]:
            m,so=rotulo(s[2]);k=min(1,(t-s[0])/.10+.25);b=G(B,2.2*K*2)[...,None];b=np.clip((b-.3)/.4,0,1)       # la letra cambia de color donde pasa de mundo a nada
            o=o*(1-so[...,None]*.62*b*k);o=o+so[...,None]*.55*(1-b)*k*(NADA-o)*(M>.02);co=np.array([1,.985,.95])*b+TINTA*(1-b);q=m[...,None]*k;o=o*(1-q)+co*q
    o=np.clip(o,0,1)
    if a.zona:
        z=np.ones((H,W,1))*.55;z[int(.18*H):int(.70*H),int(.08*W):int(.85*W)]=1;o=o*z
    return (o*255+.5).astype(np.uint8)
if a.cuadros:
    I=[Image.fromarray(cuadro(int(round(float(x)*a.fps)))) for x in a.cuadros.split(',')];w=Image.new('RGB',(W*len(I),H))
    for i,m in enumerate(I): w.paste(m,(i*W,0))
    w.save(a.sal);sys.exit()
if a.parte=='lista': [print(*s) for s in S];sys.exit()
N=int(DUR*a.fps);i,n=map(int,a.parte.split('/'));u,v=N*i//n,N*(i+1)//n
c=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(a.fps),'-i','-']+(['-i',a.audio] if a.audio else [])+['-c:v','libx264','-preset','medium','-crf',a.crf,'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']+(['-c:a','aac','-b:a','160k','-shortest'] if a.audio else [])+['-movflags','+faststart',a.sal]
f=subprocess.Popen(c,stdin=subprocess.PIPE)
for k in range(u,v): f.stdin.write(cuadro(k).tobytes())
f.stdin.close();sys.exit(f.wait())
