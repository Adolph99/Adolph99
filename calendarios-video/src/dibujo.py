"""Aspecto de dibujo animado del mapa (solo de este vídeo). ESTILO: 0 realista · 1 plano · 2 cómic · 3 países de colores · 4 relieve animado · 5 países de colores con la paleta elegida por el autor (la del post de @maven.mapping): fondo casi negro y un color por calendario. Cambia el sombreador del motor; la geografía es la misma."""
import os
E = int(os.environ.get("ESTILO", 5)); NOCHE = (.03, .03, .05) if E == 5 else (.055, .10, .20)
c_ = lambda r, g, b: (r / 255, g / 255, b / 255)      # tonos medidos en la leyenda del post
GREG, TINTA = c_(54, 146, 109), c_(12, 11, 17)
CAL = {"ETH": c_(150, 94, 159), "THA": c_(169, 198, 70), "NPL": c_(202, 154, 44), "IRN": c_(220, 228, 80), "JPN": c_(120, 68, 176), "PRK": c_(228, 55, 57), "TWN": c_(187, 87, 89), "MMR": c_(1, 71, 167), "BGD": c_(72, 194, 199), "IND": c_(63, 178, 65), "BTN": c_(207, 65, 141), "CHN": c_(143, 88, 111), "ISR": c_(42, 40, 105)}
ISLAM = c_(224, 187, 119); cal = lambda c, H=(): CAL.get(c) or (ISLAM if c in H else GREG); claro = lambda c, k=.45: tuple(q + (1 - q) * k for q in c)
#          borde del mundo (color, fuerza, grosor)     borde del país protagonista
BORDE = {1: ((1., 1., 1.), .90, 2.8), 2: (NOCHE, 1., 4.6), 3: ((1., 1., 1.), 1., 3.4), 4: ((1., .98, .90), .75, 2.4), 5: ((.80, .93, .88), .50, 1.9)}.get(E)
PROTA = {1: ((1., 1., 1.), 6.5), 2: (NOCHE, 9.), 3: (NOCHE, 7.5), 4: ((1., 1., 1.), 6.5), 5: ((1., 1., 1.), 4.6)}.get(E)
PASTEL = [(.98, .66, .55), (.99, .82, .48), (.66, .84, .55), (.86, .73, .58), (.80, .68, .90), (.96, .72, .80)]
DIB5 = """
{
 vec4 q=textureLod(tbase,u,0.); float tie=smoothstep(.35,.65,q.a); vec3 K=q.rgb/max(q.a,.02); float act=clamp(tk*2.1,0.,1.);
 K*=mix(dim,1.,act); K=mix(K,tn*1.02+.012,act); K*=.55+.45*shG;
 vec4 g2=textureLod(tbase,u,3.2),g4=textureLod(tbase,u,4.8),g6=textureLod(tbase,u,6.2);      // resplandor de la costa con el color de cada país
 vec3 M=vec3(.040,.038,.056); float la=degrees(atan(sinh(3.14159265*(1.-2.*(gq.y-p.y*gq.z))))),lo=(gq.x+p.x*gq.z)*360.; vec2 r=abs(fract(vec2(lo,la)/15.+.5)-.5)*15./(fwidth(vec2(lo,la))+1e-6)*tpx; M+=.040*(1.-smoothstep(.7,2.2,min(r.x,r.y)));
 M+=(g2.rgb*.30+g4.rgb*.26+g6.rgb*.16)*mix(.55,1.,dim); K=mix(M,K,tie)+ad*(1.-act)*1.15; K*=1.-.6*bajo; k=K;
}
"""
DIB = """
{
 vec3 W0=vec3(.36,.78,.90),W1=vec3(.24,.68,.86),W2=vec3(.15,.56,.78),W3=vec3(.10,.46,.70); vec3 L0=vec3(.30,.62,.34),L1=vec3(.52,.76,.38),L2=vec3(.80,.82,.46),L3=vec3(.96,.84,.56),NV=vec3(.96,.98,1.);
#if EST==2
 W0=vec3(.30,.80,.88);W1=vec3(.10,.66,.82);W2=vec3(.05,.52,.74);W3=vec3(.04,.42,.66);L0=vec3(.16,.58,.34);L1=vec3(.45,.76,.30);L2=vec3(.86,.80,.34);L3=vec3(1.,.80,.42);
#elif EST==3
 W0=vec3(.74,.90,.95);W1=vec3(.62,.84,.93);W2=vec3(.54,.78,.90);W3=vec3(.48,.73,.87);L0=L1=L2=L3=vec3(.93,.90,.82);
#elif EST==4
 W0=vec3(.48,.90,.88);W1=vec3(.22,.74,.84);W2=vec3(.10,.58,.78);W3=vec3(.06,.44,.68);L0=vec3(.26,.62,.30);L1=vec3(.50,.78,.32);L2=vec3(.82,.84,.42);L3=vec3(.98,.82,.50);
#endif
 float lo=log2(1080./tpx/540.); vec3 g=mix(textureLod(cB,b,2.3+lo).rgb,textureLod(cA,a,3.3+lo).rgb,ins(a)*wA); if(ib<1.) g=mix(textureLod(cC,c,1.5).rgb,g,ib);
 float sb=mix(textureLod(cB,b,1.1+lo).a,textureLod(cA,a,2.1+lo).a,ins(a)*wA)*2.; if(ib<1.) sb=1.;
 #define PASO(e,x) smoothstep(e-.7*fwidth(x)-1e-4,e+.7*fwidth(x)+1e-4,x)
 float ar=g.r/(g.g+.02)+.22*dot(g,vec3(.33)); vec3 K=mix(L0,L1,PASO(.90,ar)); K=mix(K,L2,PASO(1.06,ar)); K=mix(K,L3,PASO(1.19,ar)); float nv=min(g.r,g.b)*1.0; K=mix(K,NV,PASO(.60,nv));
 float ty=t.b-1.15*t.r; float agua_=max(1.-tierra,PASO(.035,ty)*tierra);
#if EST==2
 K*=mix(.70,1.,PASO(.74,sb)); K=mix(K,K*1.14+.05,PASO(1.34,sb)); {vec2 f=mat2(.707,-.707,.707,.707)*gl_FragCoord.xy*tpx/11.; float r=length(fract(f)-.5),z=clamp((1.02-sb)*1.5,0.,.62); K*=1.-.20*smoothstep(z+.08,z-.08,r)*step(.02,z);}
#elif EST==1
 K*=mix(.90,1.,PASO(.78,sb)); 
#elif EST==4
 {float h1=textureLod(hB,b,1.6+lo).r; K=mix(K,vec3(.80,.60,.40),PASO(1300.,h1)); K=mix(K,vec3(.64,.45,.34),PASO(2500.,h1)); K=mix(K,NV,PASO(4300.,h1)); K*=mix(vec3(.50,.52,.68),vec3(1.),PASO(.72,sb)); K*=mix(vec3(.76,.77,.86),vec3(1.),PASO(.93,sb)); K=mix(K,K*1.10+.09,PASO(1.13,sb));}
#endif
 float act=smoothstep(.0,.42,tk); vec3 tc=tn;
#if EST==3
 act=min(1.,tk*2.2);
#else
 if(act>0.){tc=min(tn,vec3(1.)); tc=mix(tc,vec3(1.,.74,.16),step(1.2,tn.r)); tc=mix(tc,vec3(.42,.52,.92),step(1.2,tn.b));}
 {float q=1.;
 #if EST==2
  q=mix(.78,1.,PASO(.74,sb))*mix(1.,1.08,PASO(1.34,sb));
 #elif EST==4
  q=mix(.62,1.,PASO(.72,sb))*mix(.84,1.,PASO(.93,sb))*mix(1.,1.12,PASO(1.13,sb));
 #else
  q=mix(.93,1.,PASO(.78,sb));
 #endif
  tc*=q;}
#endif
 K=mix(K,tc,act);
 float pr=dot(g,vec3(.3,.55,.15)); vec3 M=mix(W3,W2,PASO(.085,pr)); M=mix(M,W1,PASO(.165,pr));
#if EST==3
 M=W1;
#endif
 M=mix(M,W1,PASO(.05,cos5)*.6); M=mix(M,W0,PASO(.10,cos3));
#if EST==2||EST==4
 M=mix(M,vec3(.90,.98,1.),PASO(.34,cos3)*.75);
#endif
 K=mix(K,M,agua_); K*=mix(1.,.55+.45*shG,1.); K*=1.-.6*bajo; k=K;
}
"""
POST = """
#version 330
in vec2 u; out vec4 o; uniform sampler2D tx; uniform mat3 mov; uniform float mueve; uniform float t,fade,vig; float h(vec2 p){p=fract(p*vec2(.1031,.1030)+t*.137); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*43.7);}
void main(){vec3 k=texture(tx,u).rgb; if(mueve>0.){vec3 q=mov*vec3(u*2.-1.,1.); vec2 d=(q.xy/q.z*.5+.5-u); vec2 px=d*vec2(textureSize(tx,0)); if(dot(px,px)>.36){float j=h(gl_FragCoord.xy)-.5; k=vec3(0.); for(int i=0;i<13;i++) k+=texture(tx,u+d*((float(i)+j)/12.-.5)).rgb; k/=13.;}}
 k*=1.-.10*smoothstep(.45,.95,length(u-.5)*1.3); o=vec4(k*fade,1.);}
"""
def sombreador(fs, grupos):
    """añade a TER_F y TER_G lo que hace falta; sin estilo, los deja igual"""
    if not E: return fs, grupos
    def cambia(s, x, y): assert x in s, x; return s.replace(x, y, 1)
    fs = cambia(fs, "//DEFS", f"//DEFS\n#define EST {E}\nuniform sampler2D tbase;"); fs = cambia(fs, "tk=0.,bajo=0.,lz=0.;", "tk=0.,bajo=0.,lz=0.,tierra=0.,cos3=0.,cos5=0.;"); fs = cambia(fs, " {float som=0.,zr=", " float shG=sh;\n {float som=0.,zr=")
    fs = cambia(fs, " float d=length(vec3(p,z)-eye)", (DIB5 if E == 5 else DIB) + " float d=length(vec3(p,z)-eye)"); i = fs.index(" float d=length(vec3(p,z)-eye)"); fs = fs[:i] + " o=vec4(k,1.);}\n"
    grupos = cambia(grupos, " any=max(any,m*tint[I_].a);", " tierra=max(tierra,m); cos3+=b3; cos5+=b5; any=max(any,m*tint[I_].a);"); return fs, grupos
def colores(paises, geo):
    """reparto de colores sin que dos vecinos repitan (estilo 3)"""
    import pickle, shapely; p = f"{geo.CACHE}/colores.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    N = [c for c in paises if c not in ("ATA", "_CAS")]; G = [shapely.make_valid(paises[c][3]).buffer(4e-4) for c in N]; T = shapely.STRtree(G); V = {c: set() for c in N}
    for i, j in zip(*T.query(G, predicate="intersects")):
        if i != j: V[N[i]].add(N[j])
    r = {}; uso = [0] * len(PASTEL)
    for c in sorted(N, key=lambda c: -len(V[c])): l = [q for q in range(len(PASTEL)) if q not in {r.get(v) for v in V[c]}]; r[c] = min(l, key=lambda q: uso[q]); uso[r[c]] += 1
    pickle.dump(r, open(p + str(os.getpid()), "wb")); os.replace(p + str(os.getpid()), p); return r
