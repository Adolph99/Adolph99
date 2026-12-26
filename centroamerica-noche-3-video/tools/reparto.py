# reparto de la luz: cada píxel de Centroamérica va a la costa (Pacífico o Caribe) que le queda más cerca
import cv2,numpy as np,json,math
A=cv2.imread('ca/ca7.png').astype(float); z=7;n=128
X=lambda lo:(np.asarray(lo)+180)/360*n
Y=lambda la:(1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*n
x0,y0=int(X(-93.5)),int(Y(19)); H,W=A.shape[:2]
C='GTM BLZ SLV HND NIC CRI PAN'.split(); tierra=np.zeros((H,W),np.uint8); P={}
for f in json.load(open('cache/ne/osmc100.geojson'))['features']:
    k=f['properties']['A3']
    m=np.zeros((H,W),np.uint8)
    for q in ([f['geometry']['coordinates']] if f['geometry']['type']=='Polygon' else f['geometry']['coordinates']):
        a=np.array(q[0])
        if a[:,0].max()<-94 or a[:,0].min()>-76 or a[:,1].max()<6 or a[:,1].min()>19.5: continue
        cv2.fillPoly(m,[np.c_[(X(a[:,0])-x0)*256,(Y(np.clip(a[:,1],-80,80))-y0)*256].round().astype(np.int32)],1)
    if m.any(): tierra|=m
    if k in C: P[k]=m>0
# mar: separa los dos océanos por componentes conexas
nc,lab=cv2.connectedComponents((tierra==0).astype(np.uint8))
px=lambda lo,la:(int((Y(la)-y0)*256),int((X(lo)-x0)*256))
pac,car=lab[px(-90,10)],lab[px(-81,14)]; print('separados',pac!=car)
dp=cv2.distanceTransform((lab!=pac).astype(np.uint8),2,5); dc=cv2.distanceTransform((lab!=car).astype(np.uint8),2,5)
g=A.max(2); L=np.clip((g-70)/185,0,1)   # solo luces, sin el fondo azulado
T=0;S=0;ar=0;ap=0
for k in C:
    m=P[k]; l=(L*m); a=l.sum(); b=(l*(dp<dc)).sum(); T+=a;S+=b; ar+=m.sum(); ap+=(m&(dp<dc)).sum(); print(k,'luz',round(a),'lado Pacífico %.0f%%'%(100*b/a))
print('TOTAL luz Pacífico %.0f%%; superficie Pacífico %.0f%%'%(100*S/T,100*ap/ar))
for w,lo,la in [('SPS',-88.03,15.5),('TGU',-87.2,14.08),('GUA',-90.51,14.63),('SJ',-84.08,9.93),('MGA',-86.27,12.13)]:
    i=px(lo,la); k=256*n; km=40075*math.cos(math.radians(la))/k; print(w,'km Pacífico',round(dp[i]*km),'km Caribe',round(dc[i]*km))
print('--- umbrales'); g2=A.max(2)
for u in (50,90,130,180):
    l=np.where(g2>u,g2,0); print(u,'Pacífico %.0f%%'%(100*sum((l*P[k]*(dp<dc)).sum() for k in C)/sum((l*P[k]).sum() for k in C)))
yy,xx=np.mgrid[:H,:W]
def cerca(lo,la,km): i=px(lo,la); k=40075*math.cos(math.radians(la))/(256*n); return np.hypot(yy-i[0],xx-i[1])*k<km
def cu(k,lo,la,km): l=L*P[k]; return 100*(l*cerca(lo,la,km)).sum()/l.sum()
print('CRI a <45 km de San José %.0f%%'%cu('CRI',-84.08,9.93,45)); print('PAN a <40 km de C. Panamá %.0f%%'%cu('PAN',-79.52,8.98,40))
for k,a in (('GTM',42042),): print('Petén (norte de 16.1) luz de Guatemala %.0f%%, superficie %.0f%%'%(100*(L*P[k])[:px(-90,16.1)[0]].sum()/(L*P[k]).sum(),100*P[k][:px(-90,16.1)[0]].sum()/P[k].sum()))
