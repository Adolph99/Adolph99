import numpy as np
from math import comb
G=6.674e-11; M=5.972e24; Re=6.371e6; R=2.0015e7
rho=5515.
print('masa Tierra en disco R=20015km: g centro', 2*G*M/R**2, 'grosor km', M/(np.pi*R**2*rho)/1e3)
sig=9.81/(2*np.pi*G); print('para g=9.81 centro (lamina): grosor km', sig/rho/1e3, 'masa/Tierra', sig*np.pi*R**2/M)
# campo del disco (grosor H) en su cara superior: integracion directa
def campo(r,H,sigma,nr=1500,nt=720):
    s=(np.arange(nr)+.5)/nr*R; t=(np.arange(nt)+.5)/nt*np.pi
    S,T=np.meshgrid(s,t,indexing='ij'); dA=S*(R/nr)*(np.pi/nt)*2
    gx=gz=0; nz=12
    for z in (np.arange(nz)+.5)/nz*H:
        dx=S*np.cos(T)-r; d2=dx**2+(S*np.sin(T))**2+z**2; w=G*sigma/nz*dA/d2**1.5
        gx+=(w*dx).sum(); gz+=(w*z).sum()
    return -gx,gz
for nom,H,sg in (('masa Tierra',M/(np.pi*R**2*rho),M/(np.pi*R**2)),('g normal en el centro',4.246e6,sig)):
    print(nom)
    for f in (0,.1,.25,.5,.75,.9,.97):
        gx,gz=campo(f*R,H,sg); print(f'  r={f:.2f}R g={np.hypot(gx,gz):.2f} inclinacion={np.degrees(np.arctan2(gx,gz)):.1f} grados')
# monte de agua: equipotencial cerca del centro h=h0-r^2/(4R)
V=1.335e18; h0=np.sqrt(V/(2*np.pi*R)); print('agua: altura km',h0/1e3,'radio km',np.sqrt(4*R*h0)/1e3,'Everests',h0/8849)
# colapso radial sin presion, anillos con suavizado; sigma con masa Tierra y con g normal
def colapso(Mt):
    n=300; e=(np.arange(n+1))/n*R; r=(e[1:]+e[:-1])/2; m=Mt*(e[1:]**2-e[:-1]**2)/R**2; v=np.zeros(n)
    t=(np.arange(180)+.5)/180*np.pi; c=np.cos(t); eps=R/60
    def ac(r):
        a=r[:,None,None]; b=r[None,:,None]; d=(a*a+b*b-2*a*b*c+eps**2)**1.5
        return -(G*m[None,:]*((a-b*c)/d).mean(2)).sum(1)
    dt=10;T=0;a=ac(r);out={}
    while T<4*3600 and r[-1]>Re:
        v+=a*dt/2; r=np.abs(r+v*dt); a=ac(r); v+=a*dt/2; T+=dt
        for f in (.25,.5,1): 
            if f not in out and r[int(f*n)-1]<Re*.5 +(f==1)*Re*.5: out[f]=T/60
    return out
print('colapso min (masa Tierra)',colapso(M)); print('colapso min (g normal)',colapso(sig*np.pi*R**2))
Ud=-8*G*M**2/(3*np.pi*R); Ue=-2.49e32
print('energia liberada J',Ud-Ue,'dinamita masa Tierra J',M*4.184e6,'razon',(Ud-Ue)/(M*4.184e6))
