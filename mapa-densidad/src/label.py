import sys,json
from PIL import Image,ImageDraw,ImageFont
S,src,js,out=sys.argv[1:5]
im=Image.open(src).convert('RGB');W,H=im.size;u=W/6000;d=ImageDraw.Draw(im)
F=lambda f,s:ImageFont.truetype(f'{S}/data/{f}.ttf',max(6,int(s*u)))
INK=(62,64,66);SUB=(96,94,98)
def sp(xy,t,f,fill,tr=0,anchor='m'):
    w=sum(f.getlength(c)+tr for c in t)-tr; x=xy[0]-(w/2 if anchor=='m' else w if anchor=='r' else 0)
    for c in t: d.text((x,xy[1]),c,font=f,fill=fill,anchor='ls'); x+=f.getlength(c)+tr
TT=F('Cinzel',250); TT.set_variation_by_axes([600])
sp((W/2,205*u),'MAPA DE DENSIDAD DE POBLACIÓN',F('Marcellus',74),SUB,10*u)
sp((W/2,500*u),'EURASIA Y ÁFRICA',TT,INK,8*u)
L=json.load(open(js)); f=F('Marcellus',50)
# ciudad: lado de la etiqueta y desplazamiento respecto a la punta
P=json.load(open(S+'/src/place.json'))
for k,(a,r,dx,dy) in P.items():
    q=0 if r=='t' else 2; x,y=L[k][q]*W+dx*u,L[k][q+1]*H+dy*u
    d.text((x,y),k.upper(),font=f,fill=INK,anchor={'m':'ms','l':'ls','r':'rs'}[a],stroke_width=int(7*u),stroke_fill=(255,246,240))
g=F('Marcellus',44)
for i,t in enumerate(['ALTURA PROPORCIONAL A LOS HABITANTES POR KM²','PICOS MÁS ALTOS: UNOS 46.000 HAB./KM²','HEXÁGONOS DE UNOS 36 KM² · PROYECCIÓN DE ÁREAS IGUALES','DATOS: KONTUR POPULATION, NOVIEMBRE DE 2023']):
    d.text((3900*u,(H/u-380+i*66)*u),t,font=g,fill=SUB,anchor='ls')
im.save(out,dpi=(300,300))
