"""Cierre de Geomad (3 s): el globo oscuro, se enciende la luz y aparece la frase. cierre.py salida.mp4 ancho fps"""
import os, sys, subprocess, numpy as np, cv2, globo
from PIL import Image, ImageDraw, ImageFont
AQ=os.path.dirname(os.path.abspath(__file__))+'/..'; F=AQ+'/fonts/barlow-condensed-latin-600-normal.ttf'; DUR=3.
ss=lambda t,a,b:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
def capa(k,st,y,tam,col,tr=0):
    im=Image.new('L',(int(1080*k),int(1920*k))); d=ImageDraw.Draw(im); f=ImageFont.truetype(F,int(tam*k)); w=sum(f.getlength(c)+tr*k for c in st)-tr*k; x=(1004*k-w)/2     # centro de la zona segura: x=502
    for c in st: d.text((x,y*k),c,255,f,anchor='ls'); x+=f.getlength(c)+tr*k
    return np.asarray(im,np.float32)[...,None]/255,np.array(col,np.float32)
def cuadro(a):
    t,k=a; cv2.setNumThreads(1); w,h=int(1080*k),int(1920*k); u=t/DUR; e=1-(1-min(1,t/2.2))**3
    o=globo.render(w,h,502*k,690*k,(352-16*e)*k,-66-22*(1-e),0,(-60,-8),k=ss(t,.35,1.0),tam=.064,ss=2 ).astype(np.float32); o=globo.tono(o,int(t*1000)).astype(np.float32)
    for (m,c),t0,dy in ((L['a'],.75,14),(L['b'],1.10,14)):
        q=ss(t,t0,t0+.55)
        if q>0: m2=cv2.warpAffine(m,np.float32([[1,0,0],[0,1,dy*k*(1-q)]]),(w,h))[...,None]*q; o=o*(1-m2)+c*m2
    return (np.clip(o*ss(t,0,.25),0,255)).astype(np.uint8).tobytes()
def ini(k): global L; L=dict(a=capa(k,'GEOMAD',1200,150,(245,243,238),20),b=capa(k,'Lo que el mapa no te cuenta',1284,62,(255,186,66),1)); globo.textura()
if __name__=="__main__":
    from multiprocessing import Pool
    sal,w,fps=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); k=w/1080; n=int(DUR*fps)
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{int(1920*k)}','-r',str(fps),'-i','-','-i',AQ+'/fondos/nota.wav','-filter:a',"adelay=600:all=1,volume=-1dB,afade=t=out:st=2.1:d=0.9,aresample=48000",'-t',str(DUR),'-c:v','libx264','-crf','20' if w<1000 else '16','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',sal],stdin=subprocess.PIPE)
    with Pool(4,ini,(k,)) as q:
        for b in q.imap(cuadro,[(i/fps,k) for i in range(n)]): p.stdin.write(b)
    p.stdin.close(); sys.exit(p.wait())
