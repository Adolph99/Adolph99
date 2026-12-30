"""Plantilla de portadas de Geomad: mapa oscuro, una zona en ámbar y de 3 a 5 palabras siempre en el mismo sitio."""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQ=os.path.dirname(os.path.abspath(__file__))+'/..'; F=AQ+'/fonts/barlow-condensed-latin-600-normal.ttf'; AMBAR=(255,186,66); BLANCO=(245,243,238)
def texto(im, lineas, serie, base=1335, tam=168, clave=()):
    """últimas líneas apoyadas en y=base; las palabras de `clave` van en ámbar. Todo dentro de x 86-918, y 346-1344"""
    f=ImageFont.truetype(F,tam)
    while max(f.getlength(l) for l in lineas)>820: tam-=2; f=ImageFont.truetype(F,tam)
    paso=int(tam*.94); y0=base-paso*(len(lineas)-1)
    g=np.linspace(0,1919,1920); c=(y0+base)/2-60; k=np.exp(-np.clip(np.abs(g-c)-260,0,None)**2/(2*210**2))*.62; o=im.astype(np.float32)*(1-k[:,None,None])
    capa=Image.new('RGBA',(1080,1920)); d=ImageDraw.Draw(capa); x=90
    for i,l in enumerate(lineas):
        X=x
        for p in l.split(' '): d.text((X,y0+i*paso),p,(AMBAR if p in clave else BLANCO)+(255,),f,anchor='ls'); X+=f.getlength(p+' ')
    fs=ImageFont.truetype(F,46); X=x+4; Y=y0-int(tam*.72)-44; d.rectangle((X,Y-17,X+44,Y-12),fill=AMBAR+(255,)); X+=62
    for ch in serie: d.text((X,Y),ch,(214,220,228,255),fs,anchor='ls'); X+=fs.getlength(ch)+3.5
    a=np.asarray(capa,np.float32); al=a[...,3:]/255; so=cv2.GaussianBlur(al[...,0],(0,0),16)[...,None]*.7; o=o*(1-np.clip(so,0,1)); return np.clip(o*(1-al)+a[...,:3]*al,0,255).astype(np.uint8)
def guarda(n,im): Image.fromarray(im).save(f'{AQ}/portadas/{n}.jpg',quality=94)
def punto_clave():
    im=np.asarray(Image.open(AQ+'/fondos/ormuz.jpg').convert('RGB'),np.float32); l=im.mean(2,keepdims=True); m=cv2.GaussianBlur((im[...,2]>im[...,0]*1.15).astype(np.float32),(0,0),1.2)[...,None]
    o=(im*.55+l*.45)*np.array([.36,.38,.43])*(1-m)+im*np.array([.7,.82,.95])*m
    y,x=np.mgrid[0:1920,0:1080].astype(np.float32); cx,cy=598,800; r=np.hypot(x-cx,(y-cy)*1.05); A=np.array([255,178,56],np.float32)
    lum=np.clip(l/110,.3,1.5); o+=(np.exp(-(r/250)**1.5)[...,None]*lum*.85)*A*(.45+.55*(1-m)); o+=np.exp(-(r/62)**2)[...,None]*A*.75*m; o+=np.exp(-(r/20)**4)[...,None]*np.array([255,226,158])*1.
    return texto(np.clip(o,0,255),['EL PASO DEL','PETRÓLEO'],'EL PUNTO CLAVE',clave=('PETRÓLEO',))
def mito():
    import globo
    o=globo.tono(globo.render(1080,1920,560,1560,1010,-152,-28,None,ss=1,halo=.22,brillo=1.25)).astype(np.float32)
    y,x=np.mgrid[0:1920,0:1080].astype(np.float32); r=np.hypot(x-560,y-1560)-1010; w=np.exp(-((x-560)/430)**4); o=o*(1-.75*(np.exp(-(r/16.)**2)*w)[...,None])+((np.exp(-(r/5.)**2)*.95+np.exp(-np.abs(r)/30)*.50)*w)[...,None]*np.array([255,166,36])
    return texto(np.clip(o,0,255),['EL MAR NO','ES PLANO'],'TE LO CREÍSTE',clave=('PLANO',))
def montanas():
    return texto(np.asarray(Image.open(AQ+'/fondos/india-densidad.jpg').convert('RGB')),['SON','PERSONAS'],'ESTO NO SON MONTAÑAS',clave=('PERSONAS',))
if __name__=="__main__":
    for n in sys.argv[1:]: guarda(n,globals()[n]())
