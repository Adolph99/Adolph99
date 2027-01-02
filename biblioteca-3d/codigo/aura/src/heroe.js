// El capibara: huesos, pelo por capas, ojos, naranja y capa.
import {T, G, LUZ, RUIDO, mat, binario, mezcla, lim, sua, v3} from './base.js';
const VS = `
in vec4 hi;in vec4 hw;in vec4 pelo;in vec4 tono;uniform mat4 H[19];uniform float capas;uniform float largo;uniform vec3 viento;uniform float t;
out vec3 vP;out vec3 vN;out vec3 vT;out vec3 vR;out vec3 vC;out vec4 vK;out float s;out float vL;
void main(){float q=float(gl_InstanceID);s=q/max(1.,capas-1.);
 mat4 M=H[int(hi.x)]*hw.x+H[int(hi.y)]*hw.y+H[int(hi.z)]*hw.z+H[int(hi.w)]*hw.w;
 vec3 n=normalize(mat3(M)*normal),c=normalize(mat3(M)*pelo.xyz);float L=pelo.w*largo;
 vec4 p=M*vec4(position,1.);float ond=sin(t*7.+position.z*9.+position.y*6.)*.5+.5;
 vec3 d=n*(1.-.45*s)+c*(.35+.75*s)+viento*(.4+.6*ond)*s;p.xyz+=normalize(d)*L*s;
 vec4 w=modelMatrix*p;vP=w.xyz;vN=normalize(mat3(modelMatrix)*n);vT=normalize(mat3(modelMatrix)*d);vR=position;vC=pelo.xyz;vK=tono;vL=L;gl_Position=projectionMatrix*viewMatrix*w;}`;
const FS = `
in vec3 vP;in vec3 vN;in vec3 vT;in vec3 vR;in vec3 vC;in vec4 vK;in float s;in float vL;
uniform vec3 baseA;uniform vec3 baseB;uniform float mojado;uniform float silueta;uniform float fino;
void main(){if(vP.y<Cy)discard;
 vec3 q=vR-vC*dot(vR,vC)*.86*smoothstep(.006,.020,vL);float g=n3(q*360.*fino),m=n3(q*125.*fino+7.),gr=n3(q*34.+3.);float den=g*.60+m*.40+gr*.12;
 if(s>0.&&den<.30+.46*pow(s,.8))discard; if(s>0.&&vL<.004)discard;
 vec3 N=normalize(vN),V=normalize(cameraPosition-vP),Tg=normalize(vT);
 float mech=n3(vR*vec3(16.,16.,11.));
 vec3 b=mix(baseA,baseB,clamp(s*.70+(mech-.5)*.7+(g-.5)*.45+(m-.5)*.5,0.,1.));
 b=mix(b,baseA*vec3(.30,.27,.27),vK.r*.85);b=mix(b,baseB*vec3(1.15,1.12,1.05),vK.g*.5);b=mix(b,vec3(.035,.026,.026),vK.b*.75);
 float ao=mix(.30,1.,vK.a)*mix(mix(.35,1.,vK.b),1.,pow(s,.8));
 vec3 c=b*mix(As,Ac,N.y*.5+.5)*ao;
 for(int i=0;i<4;i++){vec3 l=Ld[i];float d=dot(N,l),w=max(0.,(d+.22)/1.22);w*=w;vec3 h=normalize(l+V);float th=dot(Tg,h),sp=pow(max(0.,sqrt(max(0.,1.-th*th))),mix(28.,90.,mojado))*smoothstep(-.1,.35,d);
  float tr=pow(max(0.,dot(-V,l)),3.)*pow(1.-abs(dot(N,V)),1.5)*s;
  c+=Lc[i]*ao*(b*w+(.05+.22*mojado)*sp*(.4+.6*s)+(b*2.+.06)*tr*.75);}
 float fr=pow(1.-max(0.,dot(N,V)),Rp)*(.10+.90*max(smoothstep(-.25,.65,dot(N,Ld[0])),.55*smoothstep(-.1,.8,dot(N,Ld[2]))));c+=Rc*fr*(.35+.65*s)*mix(.35,1.,vK.a)*(1.-.7*vK.b);
 c=mix(c,Rc*fr*1.2,silueta);
 sal=vec4(niebla(c,length(cameraPosition-vP)),1.);}`;
const OJO_VS = `out vec3 vN;out vec3 vP;out vec3 vL;void main(){vL=normalize(position);vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}`;
const OJO_FS = `in vec3 vN;in vec3 vP;in vec3 vL;uniform vec3 fuego;uniform float brasa;uniform float silueta;
void main(){vec3 N=normalize(vN),V=normalize(cameraPosition-vP);float r=length(vL.yz)/max(.001,abs(vL.x));float an=atan(vL.y,vL.z);
 vec3 iris=mix(vec3(.030,.010,.005),vec3(.085,.032,.012),n2(vec2(an*9.,r*4.)))*smoothstep(1.1,.35,r);vec3 c=mix(iris,vec3(.002),smoothstep(.40,.34,r));
 for(int i=0;i<4;i++){vec3 h=normalize(Ld[i]+V);c+=Lc[i]*(pow(max(0.,dot(N,h)),240.)*2.2+pow(max(0.,dot(N,h)),30.)*.06);}
 vec3 R=reflect(-V,N);c+=Ac*(.35+.65*smoothstep(-.1,.5,R.y))*(.08+.5*pow(1.-max(0.,dot(N,V)),4.));
 float hz=n2(vec2(an*14.,r*3.-t*2.));vec3 f=fuego*(.30+1.5*pow(max(0.,1.-abs(r-.52)*2.2),2.)*(.6+.8*hz)+2.2*smoothstep(.20,.10,r))*smoothstep(1.35,.75,r);f*=mix(1.,.06,smoothstep(.17,.24,r)*smoothstep(.36,.29,r));c=mix(c,f,brasa);sal=vec4(c,1.);}`;
const PARP_FS = `in vec3 vN;in vec3 vP;in vec3 vL;uniform vec3 baseA;uniform float corte;uniform float lado;uniform float silueta;
void main(){float y=vL.y-.16*vL.z;if(lado*(y-corte)<0.)discard;vec3 N=normalize(vN),V=normalize(cameraPosition-vP);float pl=.5+.5*sin((y-corte)*52.);vec3 b=baseA*vec3(.42,.38,.38)*(.75+.35*pl);b*=smoothstep(0.,.10,lado*(y-corte))*.75+.25;
 vec3 c=b*mix(As,Ac,N.y*.5+.5);for(int i=0;i<4;i++){float d=max(0.,dot(N,Ld[i])*.8+.2);c+=Lc[i]*(b*d*d+.012*pow(max(0.,dot(N,normalize(Ld[i]+V))),20.));}
 c+=Rc*pow(1.-max(0.,dot(N,V)),Rp)*.08;c=mix(c,vec3(0.),silueta);sal=vec4(c,1.);}`;
export class Tela { // capa de tela: masas y muelles, siempre igual desde el inicio de cada plano
  constructor(nx = 17, ny = 26) {
    Object.assign(this, {nx, ny}); const n = nx * ny; this.p = new Float32Array(n * 3); this.q = new Float32Array(n * 3); const g = this.g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(n * 3), 3)); const uv = new Float32Array(n * 2), ix = [];
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {uv.set([i / (nx - 1), j / (ny - 1)], (j * nx + i) * 2); if (i && j) {const a = j * nx + i; ix.push(a - nx - 1, a - 1, a, a - nx - 1, a, a - nx);}} g.setAttribute('uv', new T.BufferAttribute(uv, 2)); g.setIndex(ix);
    this.L = 1.55; this.t0 = null;
  }
  ancla(i) { // cuello del manto: arco sobre los hombros, en reposo
    const a = (i / (this.nx - 1) - .5) * 2.75; return v3(Math.sin(a) * .385, .70 + Math.cos(a) * .435, .40 - .04 * Math.cos(a));
  }
  reinicia(f) {for (let j = 0; j < this.ny; j++) for (let i = 0; i < this.nx; i++) {const a = f(this.ancla(i)), k = (j * this.nx + i) * 3, s = j / (this.ny - 1); this.p[k] = this.q[k] = a.x * (1 + s * .35); this.p[k + 1] = this.q[k + 1] = a.y + .05 + s * .05; this.p[k + 2] = this.q[k + 2] = a.z - s * this.L;}}
  paso(f, F, viento, g, tt, bolas, suelo) { // f: ancla->mundo del cuerpo
    const {nx, ny, p, q} = this, dt = 1 / 60, dl = this.L / (ny - 1), n = nx * ny;
    for (let k = 0; k < n; k++) {const j = k * 3, i = k % nx, r = Math.floor(k / nx), rf = .5 + .5 * Math.sin(tt * 5.1 + r * .42 + i * .3) + .5 * Math.sin(tt * 8.7 - r * .6 + i * .55), lx = Math.sin(tt * 3.3 + r * .35 + i * .2) * viento[3];
      const a = [viento[0] * (.5 + rf * .6) + lx, viento[1] * (.4 + rf * .8) + g + lx * .7, viento[2] * (.5 + rf * .5)]; for (let e = 0; e < 3; e++) {const v = (p[j + e] - q[j + e]) * .975; q[j + e] = p[j + e]; p[j + e] += v + a[e] * dt * dt;}}
    for (let it = 0; it < 9; it++) {
      const une = (a, b, d) => {a *= 3; b *= 3; const x = p[b] - p[a], y = p[b + 1] - p[a + 1], z = p[b + 2] - p[a + 2], l = Math.hypot(x, y, z) + 1e-6, k = (l - d) / l * .5; p[a] += x * k; p[a + 1] += y * k; p[a + 2] += z * k; p[b] -= x * k; p[b + 1] -= y * k; p[b + 2] -= z * k;};
      for (let r = 0; r < ny; r++) for (let i = 0; i < nx; i++) {const k = r * nx + i, w = .058 * (1 + r / ny * .75); if (i) une(k - 1, k, w); if (r) une(k - nx, k, dl); if (r > 1 && it % 3 === 0) une(k - 2 * nx, k, dl * 2 * .98); if (i > 1 && it % 3 === 0) une(k - 2, k, w * 1.94);}
      for (let k = nx; k < n; k++) {const j = k * 3; for (const [c, r] of bolas) {const x = (p[j] - c.x) / r.x, y = (p[j + 1] - c.y) / r.y, z = (p[j + 2] - c.z) / r.z, d = Math.hypot(x, y, z); if (d < 1 && d > 1e-4) {p[j] = c.x + x / d * r.x; p[j + 1] = c.y + y / d * r.y; p[j + 2] = c.z + z / d * r.z;}} if (p[j + 1] < suelo) p[j + 1] = suelo;}
      for (let i = 0; i < nx; i++) p.set([F[i].x, F[i].y, F[i].z], i * 3);
    }
  }
  sube() {this.g.attributes.position.array.set(this.p); this.g.attributes.position.needsUpdate = true; this.g.computeVertexNormals();}
}
const CAPA_VS = `out vec3 vP;out vec3 vN;out vec2 u;void main(){u=uv;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*w;}`;
const CAPA_FS = `in vec3 vP;in vec3 vN;in vec2 u;uniform vec3 forro;uniform vec3 pano;uniform float silueta;
void main(){float de=u.y-(.955+.045*sin(u.x*41.)*n2(vec2(u.x*23.,1.))-.10*pow(n2(vec2(u.x*31.,5.)),3.));if(de>0.)discard;
 vec3 N=normalize(vN),V=normalize(cameraPosition-vP);bool den=gl_FrontFacing;if(dot(N,V)<0.)N=-N;vec3 b=den?forro:pano;float tr=n2(u*vec2(420.,640.));b*=.86+.28*tr;b*=mix(1.,1.7,smoothstep(.03,.012,abs(de+.035)));
 vec3 c=b*mix(As,Ac,N.y*.5+.5);for(int i=0;i<4;i++){float d=dot(N,Ld[i]);vec3 h=normalize(Ld[i]+V);c+=Lc[i]*(b*pow(max(0.,d*.85+.15),1.4)+b*.45*max(0.,-d)+.018*pow(max(0.,dot(N,h)),14.));}
 c+=Rc*pow(1.-max(0.,dot(N,V)),Rp+.6)*.50;c=mix(c,Rc*pow(1.-max(0.,dot(N,V)),Rp)*.9,silueta);sal=vec4(niebla(c,length(cameraPosition-vP)),1.);}`;
export async function creaHeroe(nCapas = 18) {
  const b = await binario('capibara'), hu = b.meta.huesos, g = new T.InstancedBufferGeometry(); g.instanceCount = nCapas; const at = (n, a, s, nz) => g.setAttribute(n, new T.BufferAttribute(a, s, nz)); at('position', b.pos, 3); at('normal', b.nor, 3); at('hi', new Float32Array(b.hi), 4); at('hw', b.hw, 4, true); at('pelo', b.pelo, 4); at('tono', b.tono, 4, true); g.setIndex(new T.BufferAttribute(b.idx, 1));
  const H = hu.map(() => new T.Matrix4()), com = {silueta: {value: 0}, baseA: {value: v3(.070, .028, .012)}, baseB: {value: v3(.33, .150, .058)}}, U = {...com, H: {value: H}, capas: {value: nCapas}, largo: {value: 1}, viento: {value: v3(0, 0, 0)}, mojado: {value: 0}, fino: {value: 1}, fuego: {value: v3(1, 1, 1)}, brasa: {value: 0}, forro: {value: v3(.35, .012, .02)}, pano: {value: v3(.014, .013, .018)}};
  const raiz = new T.Group(), piel = new T.Mesh(g, mat(VS, FS, U)); piel.frustumCulled = false; raiz.add(piel);
  const gm = new T.BufferGeometry(); gm.setAttribute('position', new T.BufferAttribute(b.pos, 3)); for (const k of ['normal', 'hi', 'hw', 'pelo', 'tono']) gm.setAttribute(k, g.attributes[k]); gm.setIndex(g.index);
  const pMask = mat(VS, `in float s;void main(){sal=vec4(1.);}`, {...U, capas: {value: 1}}), eMask = new T.Mesh(gm, pMask); eMask.frustumCulled = false;
  // ojos
  const ojos = [], sph = new T.SphereGeometry(1, 40, 28); for (const s of [1, -1]) {const o = new T.Group(); o.matrixAutoUpdate = false; const cen = v3(s * .169, 1.184, .912), gi = new T.Euler(0, s === 1 ? -.30 : Math.PI + .30, 0);
    const e = new T.Mesh(sph, mat(OJO_VS, OJO_FS, U)); e.scale.setScalar(.0425); const inf = {value: -.55}, su = {value: .2}, pA = new T.Mesh(sph, mat(OJO_VS, PARP_FS, {...com, corte: su, lado: {value: 1}})), pB = new T.Mesh(sph, mat(OJO_VS, PARP_FS, {...com, corte: inf, lado: {value: -1}})); pA.scale.setScalar(.0468); pB.scale.setScalar(.0457); const w = new T.Group(); w.position.copy(cen); w.rotation.copy(gi); if (s === -1) w.scale.z = -1; w.add(e, pA, pB); o.add(w); raiz.add(o); ojos.push({o, w, su, inf, cen}); for (const m of [e, pA, pB]) {m.frustumCulled = false; m.material.side = T.DoubleSide;}}
  // bigotes
  const bg = []; for (const s of [1, -1]) for (let i = 0; i < 9; i++) {const y = 1.06 - (i % 3) * .035, z = 1.24 - Math.floor(i / 3) * .045, P = v3(s * .130, y, z), D = v3(s * (.13 + .02 * (i % 2)), -.03 - .02 * (i % 3), -.05 + .02 * Math.floor(i / 3)); bg.push(new T.QuadraticBezierCurve3(P, P.clone().addScaledVector(D, .6), P.clone().add(D).add(v3(0, -.03, 0))));}
  const bgrp = new T.Group(); bgrp.matrixAutoUpdate = false; for (const c of bg) {const m = new T.Mesh(new T.TubeGeometry(c, 8, .0011, 4), mat(OJO_VS, `in vec3 vN;in vec3 vP;uniform float silueta;void main(){vec3 c=vec3(.06)*Ac;for(int i=0;i<4;i++)c+=Lc[i]*.10;c+=Rc*.25;sal=vec4(c*(1.-.6*silueta),1.);}`, U)); m.frustumCulled = false; bgrp.add(m);} raiz.add(bgrp);
  // naranja
  const nar = new T.Group(), nU = {silueta: com.silueta, sol: {value: 0}}, nf = new T.Mesh(new T.SphereGeometry(.088, 48, 36), mat(OJO_VS, `in vec3 vN;in vec3 vP;in vec3 vL;uniform float silueta;uniform float sol;void main(){vec3 q=vL*46.;float po=n3(q)*.6+n3(q*2.)*.4;vec3 N=normalize(vN+(vec3(n3(q+.1),n3(q+5.),n3(q+9.))-.5)*.30),V=normalize(cameraPosition-vP);vec3 b=mix(vec3(.75,.17,.008),vec3(1.,.33,.02),po);b*=mix(.35,1.,smoothstep(.0,.05,1.-vL.y));vec3 c=b*mix(As,Ac,N.y*.5+.5);for(int i=0;i<4;i++){float d=max(0.,dot(N,Ld[i])*.85+.15);c+=Lc[i]*(b*d+.10*pow(max(0.,dot(N,normalize(Ld[i]+V))),38.));}c+=Rc*pow(1.-max(0.,dot(N,V)),Rp)*.4;c=mix(c,vec3(3.2,1.5,.35)*(1.+n3(vL*6.+t*.6)),sol);sal=vec4(niebla(c,length(cameraPosition-vP)),1.);}`, nU)), hoja = new T.Mesh(new T.SphereGeometry(1, 20, 10), mat(OJO_VS, `in vec3 vN;in vec3 vP;in vec3 vL;uniform float silueta;void main(){vec3 N=normalize(vN),V=normalize(cameraPosition-vP),b=vec3(.05,.17,.02)*(1.-.5*smoothstep(.12,.0,abs(vL.x)));vec3 c=b*Ac;for(int i=0;i<4;i++)c+=Lc[i]*(b*(max(0.,dot(N,Ld[i]))+.4*max(0.,-dot(N,Ld[i])))+.05*pow(max(0.,dot(N,normalize(Ld[i]+V))),30.));sal=vec4(c+Rc*.05,1.);}`, nU)); hoja.scale.set(.028, .006, .060); hoja.position.set(.02, .092, -.045); hoja.rotation.set(.5, .5, .2); nar.add(nf, hoja); nar.visible = false; raiz.add(nar);
  // capa
  const tela = new Tela(), capa = new T.Mesh(tela.g, mat(CAPA_VS, CAPA_FS, U, {side: T.DoubleSide})); capa.frustumCulled = false;
  const O = {raiz, piel, eMask, capa, tela, U, H, hu, ojos, nar, nU, capas(n) {g.instanceCount = n; U.capas.value = n;}};
  // ---- postura: ángulos por hueso (x cabecea, y gira, z ladea) en grados
  const M = hu.map(() => new T.Matrix4()), A = new T.Matrix4(), E = new T.Euler(), D = Math.PI / 180, nom = Object.fromEntries(hu.map((h, i) => [h.n, i]));
  O.pose = (P, {par = .34, inf = -.62, mira = [0, 0]} = {}) => {
    for (let i = 0; i < hu.length; i++) {const h = hu[i], r = P[h.n] || [0, 0, 0], [x, y, z] = h.j; M[i].makeTranslation(x + (r[3] || 0), y + (r[4] || 0), z + (r[5] || 0)); M[i].multiply(A.makeRotationFromEuler(E.set(r[0] * D, r[1] * D, r[2] * D, 'YXZ'))); M[i].multiply(A.makeTranslation(-x, -y, -z)); if (h.p >= 0) M[i].premultiply(M[h.p]); H[i].copy(M[i]);}
    const c = M[nom.cabeza]; for (const o of ojos) {o.o.matrix.copy(c); o.su.value = mezcla(1.02, -.62, lim(1 - par)) ; o.inf.value = inf;} for (const o of ojos) o.su.value = par; bgrp.matrix.copy(c);
  };
  O.punto = (h, p) => p.clone().applyMatrix4(M[nom[h]]);
  // la tela se simula desde el principio de cada plano (f(t) = {pose, raiz})
  let ult = {id: null, n: 0};
  O.simula = (id, tl, f, viento, grav = -5, suelo = .02) => {
    const N = Math.max(0, Math.round((tl + 1.6) * 60)); const an = () => {raiz.updateMatrixWorld(true); const m = M[nom.pecho]; return [...Array(tela.nx).keys()].map(i => tela.ancla(i).applyMatrix4(m).applyMatrix4(raiz.matrixWorld));};
    if (ult.id !== id || ult.n > N) {f(-1.6); const m = M[nom.pecho]; raiz.updateMatrixWorld(true); tela.reinicia(p => p.applyMatrix4(m).applyMatrix4(raiz.matrixWorld)); ult = {id, n: 0};}
    const bol = [['cadera', 0, .73, -.46, .41, .435, .50], ['cadera', 0, .67, -.10, .42, .43, .54], ['pecho', 0, .74, .16, .40, .42, .46], ['cuello', 0, .92, .58, .28, .28, .28], ['cabeza', 0, 1.09, .86, .21, .24, .28]];
    while (ult.n < N) {const tt = ult.n / 60 - 1.6; f(tt); const F = an(), e = raiz.scale.x, bo = bol.map(([h, x, y, z, a, b, c]) => [v3(x, y, z).applyMatrix4(M[nom[h]]).applyMatrix4(raiz.matrixWorld), v3(a * e, b * e, c * e)]); const w = typeof viento === 'function' ? viento(tt) : viento; tela.paso(null, F, w, grav, tt, bo, suelo); ult.n++;}
    f(tl); tela.sube();
  };
  return O;
}
export const POSE = {
  quieto: (t, k = 1) => ({cadera: [0, 0, 0, 0, .004 * Math.sin(t * 2.1), 0], pecho: [.8 * Math.sin(t * 2.1), 0, 0], cuello: [-2 + 1.2 * Math.sin(t * 1.3), 0, 0], cabeza: [2, 0, 0], orejaI: [0, 6 * Math.max(0, Math.sin(t * 9) * (Math.sin(t * 1.7) > .8)), 0]}),
  mastica: (t, P = POSE.quieto(t), k = 1) => {const f = t * 9.6; P.mandibula = [(3.2 + 3.2 * Math.sin(f)) * k, 0, 0, .010 * Math.cos(f) * k, 0, 0]; P.cabeza = [P.cabeza[0] + .6 * Math.sin(f) * k, P.cabeza[1], P.cabeza[2] + .7 * Math.cos(f) * k]; return P;},
  // marcha: paso lateral lento; f = fase en vueltas
  anda: (f, k = 1) => {
    const P = {}, TAU = Math.PI * 2, pata = (n, d, del) => {const u = ((f + d) % 1 + 1) % 1, ap = u < .62 ? 1 - 2 * u / .62 : -1 + 2 * sua(0, 1, (u - .62) / .38), al = u > .62 ? Math.sin((u - .62) / .38 * Math.PI) : 0; if (del) {P[`d${n}1`] = [-(ap * 20) * k + 6 * al, 0, 0]; P[`d${n}2`] = [38 * al * k, 0, 0]; P[`d${n}3`] = [(ap * 20 - 6 * al + 14 * al) * k, 0, 0];} else {P[`t${n}1`] = [-(ap * 19 + 4) * k - 10 * al * k, 0, 0]; P[`t${n}2`] = [26 * al * k, 0, 0]; P[`t${n}3`] = [(ap * 19 + 4) * k + 4 * al * k, 0, 0];}};
    pata('I', 0, 1); pata('D', .5, 1); pata('I', .75, 0); pata('D', .25, 0); const b = Math.cos(f * TAU * 2);
    P.cadera = [0, 2.2 * Math.sin(f * TAU) * k, 2.0 * Math.sin(f * TAU) * k, 0, (-.012 + .011 * b) * k, 0]; P.pecho = [0, -3 * Math.sin(f * TAU) * k, -2.6 * Math.sin(f * TAU + .5) * k]; P.cuello = [-3 + 2.0 * b * k, 0, 0]; P.cabeza = [6 - 2.6 * Math.cos(f * TAU * 2 - .7) * k, 1.6 * Math.sin(f * TAU) * k, 0]; return P;
  }
};
