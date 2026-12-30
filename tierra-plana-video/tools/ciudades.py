import numpy as np
G=6.674e-11;M=5.972e24;R=2.0015e7;H=860e3;sg=M/(np.pi*R**2)
def campo(r,nr=1200,nt=600,nz=10):
    s=(np.arange(nr)+.5)/nr*R;t=(np.arange(nt)+.5)/nt*np.pi;S,T=np.meshgrid(s,t,indexing='ij');dA=S*(R/nr)*(np.pi/nt)*2;gx=gz=0
    for z in (np.arange(nz)+.5)/nz*H:
        dx=S*np.cos(T)-r;w=G*sg/nz*dA/(dx**2+(S*np.sin(T))**2+z**2)**1.5;gx-=(w*dx).sum();gz+=(w*z).sum()
    return gx,gz
rs=np.linspace(0,.98,50)*R;F=[campo(r) for r in rs];gx=np.array([f[0] for f in F]);gz=np.array([f[1] for f in F])
P=np.concatenate([[0],np.cumsum((gx[1:]+gx[:-1])/2*np.diff(rs))]);r0=2.872e6
for n,l in dict(Madrid=40.4,Habana=23.1,Mexico=19.4,Bogota=4.7,Lima=-12,Santiago=-33.4,BuenosAires=-34.6,Ushuaia=-54.8).items():
    r=(90-l)/180*R;a,b=np.interp(r,rs,gx),np.interp(r,rs,gz)
    print(f'{n}: inclinacion {np.degrees(np.arctan2(a,b)):.0f} g {np.hypot(a,b):.2f} ({np.hypot(a,b)/9.81:.2f}g) aire respecto al centro {np.exp(-(np.interp(r,rs,P)-np.interp(r0,rs,P))/(287*288)):.1e}')
print('borde del monte de agua: latitud',90-r0/R*180)
