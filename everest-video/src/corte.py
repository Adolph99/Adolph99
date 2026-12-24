"""Corte vertical de la corteza por un meridiano: India entra por debajo, la montaña pesa y la raíz se hunde. Grosores aproximados: 35 km en la llanura, unos 70 bajo el Tíbet."""
import math, numpy as np, moderngl
import geo
V = """
in vec2 q; uniform float x0,fondo,ys,ye,h0k,kd; uniform vec4 gqw; out float zz,la,y; flat out vec2 esc; out vec3 P;
void main(){float yy=mix(ys,ye,q.x); vec2 p=vec2(x0,yy); float s=alt(p); float z0=-h0k*kz; float z=mix(s,z0-fondo*1000.*kd,q.y); zz=z-z0; esc=vec2(kz,kd)*1000.; y=yy; la=degrees(atan(sinh(3.14159265*(1.-2.*(gqw.y-yy*gqw.z))))); P=vec3(p,z); gl_Position=vp*vec4(esf(P),1.);}
"""
F = """
#version 330
in float zz,la,y; flat in vec2 esc; in vec3 P; out vec4 o; uniform float tie,empuje,peso,cede,brillo,fondo,anc;
float h(vec2 v){return fract(sin(dot(v,vec2(127.1,311.7)))*43758.5453);} float n(vec2 v){vec2 i=floor(v),f=fract(v);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);} float fb(vec2 v){return n(v)*.5+n(v*2.1+3.)*.27+n(v*4.3+9.)*.15+n(v*9.1)*.08;}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float moho(float l){return -(36.+17.*ss(26.4,28.4,l)+18.*ss(28.2,31.,l)-4.*ss(33.,37.,l));}
float falla(float l){return -(2.+ 9.*ss(26.6,27.7,l)+14.*ss(27.6,28.9,l)+16.*ss(28.7,31.5,l));}
void main(){float km=zz>0.?zz/esc.x:zz/esc.y; float x=la*111.; vec2 w=vec2(x,km); float a=fb(vec2(x*.012,km*.05))*7.; float M=moho(la)+(fb(vec2(x*.02,2.))-.5)*3., Fa=falla(la);
 float capa=fb(vec2(x*.010+a*.10,(km-(la<26.6?0.:Fa*.8))*.34)); float gr=n(w*vec2(1.7,6.))*.5+n(w*vec2(5.,17.))*.5;
 vec3 india=mix(vec3(.20,.17,.155),vec3(.40,.335,.285),capa), asia=mix(vec3(.27,.165,.11),vec3(.56,.375,.245),capa); float es=la<26.6?1.:ss(-1.2,1.2,Fa-km); es=max(es,1.-ss(26.55,26.75,la)); vec3 k=mix(asia,india,es);
 float lim=ss(30.,33.5,la); k=mix(k,asia*.92,lim*es); k*=.86+.30*gr;
 float mm=ss(1.6,-1.6,km-M); vec3 man=mix(vec3(.17,.055,.030),vec3(.42,.135,.050),fb(vec2(x*.008+tie*.02,km*.035)+a*.1)); man+=vec3(.30,.10,.02)*ss(-60.,-105.,km)*.55; k=mix(k,man,mm);
 k+=vec3(.95,.50,.18)*exp(-pow((km-M)/1.5,2.))*.22; if(la>26.6) k+=vec3(1.,.62,.25)*exp(-pow((km-Fa)/.75,2.))*.50*(1.-lim)*(.55+.45*brillo);
 k=mix(k,vec3(.93,.80,.52)*.9,ss(-.9,0.,km)*.0);
 // empuje: galones que avanzan hacia el norte dentro de la corteza de India
 float cy=mix(-19.,mix(-24.,-40.,ss(28.,31.,la)),ss(26.,28.,la)); float d=(km-cy)/7.; float f=fract((x+abs(d)*26.)/70.-tie*.42); float ga=ss(.0,.10,f)*ss(.42,.26,f)*exp(-pow(abs(d),6.)); float ext=ss(20.5,23.,la)*ss(30.6,29.2,la); k+=vec3(1.,.70,.26)*ga*ext*empuje*.60;
 // peso: galones que bajan bajo la cordillera
 float dx=(la-28.3)/1.05; float fp=fract((km-abs(dx)*9.)/17.+tie*.40); float gp=ss(.0,.10,fp)*ss(.42,.26,fp)*exp(-pow(abs(dx),6.)); k+=vec3(.42,.80,1.)*gp*peso*.55*ss(-68.,-52.,km)*ss(1.,-4.,km);
 // la roca cede hacia los lados
 float dl=(la-31.5); float fc=fract((abs(dl)*111.-abs(km+22.)*1.4)/75.-tie*.30); k+=vec3(1.,.50,.30)*ss(.0,.10,fc)*ss(.42,.26,fc)*cede*.5*ss(3.2,2.4,abs(dl))*ss(9.,6.,abs(km+22.))*ss(.25,.6,abs(dl));
 float som=ss(-.5,-9.,km); k*=1.05-.30*som; k*=mix(.03,1.,ss(-230.,-70.,km)); k=mix(k,vec3(.95,.92,.86),ss(.30,.0,abs(km-(0.)))*0.); o=vec4(k*.92,1.);}
"""
N = 500
def pinta(e, v, c, cm, co, t):
    from engine import COMMON
    if not hasattr(e, "pco"):
        e.pco = e.c.program(vertex_shader=COMMON + V, fragment_shader=F); a = np.linspace(0, 1, N); e.vco = e.c.vertex_array(e.pco, [(e.c.buffer(np.stack([np.repeat(a, 2), np.tile([0., 1.], N)], -1).astype("f4").tobytes()), "2f", "q")])
    fb = v.foot(1.3); e.set(e.pco, hA=3, hB=4, hC=5, **cm); e.set(e.pco, x0=co[0], fondo=700., kd=c["kd"], ys=max(fb[1] - 1., -4.), ye=min(fb[3] + 1.5, 4.), h0k=cm["h0"], gqw=(v.x, v.y, v.w, 0.), tie=t, empuje=c.get("empuje", 0.), peso=c.get("peso", 0.), cede=c.get("cede", 0.), brillo=c.get("brillo", 0.), anc=v.w)
    e.c.disable(moderngl.BLEND); e.vco.render(moderngl.TRIANGLE_STRIP)
