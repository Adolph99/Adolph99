// Objetos que se apoyan en la esfera: cada pieza se modela recta (x = a lo largo, y = altura, z = a lo ancho; 1 = 1°) y el sombreador la curva con la Tierra,
// así que lo vertical apunta siempre al centro del planeta, igual que una plomada.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {Mapa} from '../mapa';
import {RUIDO, Vec} from '../luz';
const RT = 180 / Math.PI, G = Math.PI / 180;
export type Marco = {C: THREE.Vector3; U: THREE.Vector3; A: THREE.Vector3; B: THREE.Vector3; b: number};
/** Sistema apoyado en (lat, lon). `rumbo` = hacia dónde apunta el eje x (grados desde el norte). */
export const marco = (M: Mapa, lat: number, lon: number, rumbo: number): Marco => {
  const T = M.u.tg.value as THREE.Vector2, C = new THREE.Vector3(T.x - M.lo, -RT, M.la - T.y), v = (a: number, o: number) => new THREE.Vector3(...M.curva(a, o, 0)).sub(C), U = v(lat, lon).normalize(), e = v(lat, lon + 0.05).sub(v(lat, lon - 0.05)); e.addScaledVector(U, -e.dot(U)).normalize(); const n = new THREE.Vector3().crossVectors(U, e), r = rumbo * G;
  const A = e.multiplyScalar(Math.sin(r)).addScaledVector(n, Math.cos(r)); return {C, U, A, B: new THREE.Vector3().crossVectors(A, U), b: 0};
};
export const pt = (m: Marco, x: number, y: number, z = 0): Vec => {const s = x * G, q = z * G, d = new THREE.Vector3().addScaledVector(m.U, Math.cos(q) * Math.cos(s)).addScaledVector(m.B, Math.sin(q)).addScaledVector(m.A, Math.cos(q) * Math.sin(s)).multiplyScalar(RT + m.b + y).add(m.C); return [d.x, d.y, d.z];};
const VS = `uniform vec3 C,U,A,B,esc,off; uniform float base; varying vec3 w,n,cl,lp; void main(){lp=position; vec3 q=position*esc+off; float s=radians(q.x),z=radians(q.z); vec3 D=cos(z)*cos(s)*U+sin(z)*B+cos(z)*sin(s)*A,T=normalize(-sin(s)*U+cos(s)*A),Z=normalize(cross(T,D)); vec3 nn=normal/esc; n=normalize(nn.x*T+nn.y*D+nn.z*Z);
  #ifdef USE_COLOR
  cl=color;
  #else
  cl=vec3(1.);
  #endif
  w=C+(57.29578+base+q.y)*D; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`;
type Set = {k?: number; esc?: Vec; off?: Vec; op?: number; t?: number; h?: number};
const pieza = (scene: THREE.Object3D, g: THREE.BufferGeometry, fs: string, o: THREE.ShaderMaterialParameters = {}) => {
  const v = () => ({value: new THREE.Vector3()}), u: Record<string, {value: any}> = {C: v(), U: v(), A: v(), B: v(), esc: {value: new THREE.Vector3(1, 1, 1)}, off: v(), base: {value: 0}, op: {value: 1}, t: {value: 0}, h: {value: 0}};
  const m = new THREE.ShaderMaterial({uniforms: u, vertexColors: !!g.getAttribute('color'), vertexShader: VS, fragmentShader: RUIDO + 'uniform vec3 U,A,B; uniform float op,t,h; varying vec3 w,n,cl,lp;' + fs, side: THREE.DoubleSide, ...o}), x = new THREE.Mesh(g, m); x.frustumCulled = false; scene.add(x);
  return {mesh: x, u, set: (M: Marco, {k = 1, esc = [1, 1, 1], off = [0, 0, 0], op = 1, t = 0, h = 0}: Set = {}) => {x.visible = op > 0.004; u.C.value.copy(M.C); u.U.value.copy(M.U); u.A.value.copy(M.A); u.B.value.copy(M.B); u.base.value = M.b; u.esc.value.set(esc[0] * k, esc[1] * k, esc[2] * k); u.off.value.set(...off); u.op.value = op; u.t.value = t; u.h.value = h;}};
};
const SOLIDO = `void main(){vec3 N=normalize(n),V=normalize(cameraPosition-w),L=normalize(U*.62+B*.62-A*.48); if(dot(N,V)<0.)N=-N; float d=max(0.,dot(N,L)),r=pow(1.-max(0.,dot(N,V)),3.); vec3 o=cl*(vec3(.20,.25,.34)+vec3(1.02,.96,.86)*d+vec3(.10,.14,.20)*max(0.,dot(N,U)))+vec3(.16,.28,.48)*r*.35; o+=pow(max(0.,dot(reflect(-V,N),L)),40.)*.18; gl_FragColor=vec4(sal(o),op);}`;
const col = (g: THREE.BufferGeometry, c: string) => {const k = new THREE.Color(c), n = g.getAttribute('position').count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([k.r, k.g, k.b], i * 3); const q = g.index ? g.toNonIndexed() : g; const m = q.getAttribute('position').count, b = new Float32Array(m * 3); for (let i = 0; i < m; i++) b.set([k.r, k.g, k.b], i * 3); q.setAttribute('color', new THREE.BufferAttribute(b, 3)); q.deleteAttribute('uv'); return q;};
const caja = (w: number, h: number, d: number, p: Vec, c: string, sx = 1) => {const g = new THREE.BoxGeometry(w, h, d, sx, 1, 1); g.translate(...p); return col(g, c);};
// ---------- el puente ----------
export const VANO = 3, ALTO = 6, TAB = 1.35; // medio vano, altura de las torres y del tablero
const flecha = (x: number) => {const a = Math.abs(x); return a <= VANO ? 1.72 + (ALTO - 1.72) * (x / VANO) ** 2 : ALTO + (TAB - ALTO) * ((a - VANO) / 2.9) - 0.5 * Math.sin(Math.PI * Math.min(1, (a - VANO) / 2.9));};
/** Puente colgante a imagen del Verrazzano-Narrows: pórticos con arco, dos cables, péndolas y tablero en celosía. Las torres salen exageradas de altas. */
export const puente = (scene: THREE.Object3D) => {
  const P: THREE.BufferGeometry[] = [], gris = '#c3ced6', osc = '#8696a3', cab = '#dfe7ec';
  for (const s of [-1, 1]) {
    const sh = new THREE.Shape(); sh.moveTo(-0.66, 0); sh.lineTo(-0.56, ALTO); sh.lineTo(0.56, ALTO); sh.lineTo(0.66, 0); sh.closePath();
    const arco = (y0: number, y1: number, r: number) => {const h = new THREE.Path(); h.moveTo(-r, y0); h.lineTo(r, y0); h.lineTo(r, y1 - r); h.absarc(0, y1 - r, r, 0, Math.PI, false); h.lineTo(-r, y0); return h;}; sh.holes.push(arco(0.0001, TAB - 0.22, 0.36), arco(TAB + 0.2, 5.1, 0.34));
    const g = new THREE.ExtrudeGeometry(sh, {depth: 0.4, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 1, curveSegments: 14}); g.translate(0, 0, -0.2); g.rotateY(Math.PI / 2); g.translate(s * VANO, 0, 0); P.push(col(g, gris));
    P.push(caja(0.62, 0.34, 1.62, [s * VANO, 0.05, 0], osc), caja(0.5, 0.13, 1.28, [s * VANO, ALTO + 0.04, 0], osc)); for (const z of [-0.5, 0.5]) P.push(caja(0.36, 0.14, 0.2, [s * VANO, ALTO + 0.16, z], cab));
    P.push(caja(0.7, 1.5, 1.4, [s * (VANO + 3.05), 0.65, 0], osc));
  }
  P.push(caja(12, 0.07, 1.06, [0, TAB + 0.06, 0], '#6d7b87', 60), caja(12, 0.05, 1.0, [0, TAB - 0.2, 0], osc, 60)); for (const z of [-0.5, 0.5]) {P.push(caja(12, 0.05, 0.05, [0, TAB + 0.12, z], cab, 60)); for (let i = 0; i < 80; i++) {const g = new THREE.BoxGeometry(0.2, 0.022, 0.022); g.rotateZ((i % 2 ? 1 : -1) * 0.95); g.translate(-6 + 0.075 + i * 0.15, TAB - 0.07, z); P.push(col(g, gris));}}
  for (const z of [-0.5, 0.5]) for (const [a, b] of [[-VANO, VANO], [VANO, VANO + 2.9], [-VANO - 2.9, -VANO]]) {
    const q = Array.from({length: 33}, (_, i) => {const x = a + ((b - a) * i) / 32; return new THREE.Vector3(x, flecha(x) + (Math.abs(x) === VANO ? 0.18 : 0.1), z);}); P.push(col(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(q), 64, 0.045, 6), cab));
    for (let x = a + 0.25; x < b - 0.1; x += 0.25) {const y = flecha(x) + 0.08, h = y - TAB - 0.08; if (h > 0.08) P.push(caja(0.017, h, 0.017, [x, TAB + 0.08 + h / 2, z], cab));}
  }
  return pieza(scene, mergeGeometries(P)!, SOLIDO, {transparent: true});
};
// ---------- la pecera ----------
/** Pecera de largo variable: el agua es una superficie de altura constante, o sea, curva como la Tierra. */
export const pecera = (scene: THREE.Object3D) => {
  const arena = pieza(scene, new THREE.BoxGeometry(1, 1, 1, 96, 1, 1), 'uniform vec3 esc; void main(){vec2 q=vec2(lp.x*esc.x,lp.z*esc.z)*3.; float g=ns(q*7.)*.5+ns(q*17.)*.5; vec3 N=normalize(n); vec3 c=mix(sr(150.,122.,84.),sr(214.,188.,142.),g)*(.55+.55*max(0.,dot(N,normalize(U+B*.6)))); gl_FragColor=vec4(sal(c),op);}', {transparent: true});
  const agua = pieza(scene, new THREE.BoxGeometry(1, 1, 1, 128, 1, 1), `uniform vec3 esc; void main(){vec3 N=normalize(n),V=normalize(cameraPosition-w); float d=(.5-lp.y)*esc.y; vec2 q=vec2(lp.x*esc.x,lp.z*esc.z); bool top=lp.y>.499; float ra=ns(vec2((q.x-d*.35)*3.2+t*.25,t*.2+q.y))*.6+ns(vec2((q.x-d*.35)*7.4-t*.3,3.+q.y))*.4; vec3 c=mix(sr(64.,168.,206.),sr(14.,72.,124.),smoothstep(0.,1.,d/esc.y)); c+=sr(150.,226.,246.)*pow(smoothstep(.45,.95,ra),1.6)*exp(-d*.7)*.45;
    float a=.50; if(top){float r=ns(q*3.+t*.4)*.5+ns(q*7.-t*.5)*.5; c=mix(sr(96.,196.,226.),sr(190.,238.,250.),r*.6); a=.62;} float f=pow(1.-abs(dot(N,V)),3.); a=mix(a,.85,f*.5); if(N.x*0.+dot(N,V)<0.)a*=.35; gl_FragColor=vec4(sal(c),a*op);}`, {transparent: true, depthWrite: false});
  const vid = pieza(scene, new THREE.BoxGeometry(1, 1, 1, 96, 1, 1), 'void main(){if(lp.y>.499)discard; vec3 V=normalize(cameraPosition-w),N=normalize(n); float f=pow(1.-abs(dot(N,V)),2.6),b=smoothstep(.55,.95,ns(vec2(lp.x*2.+lp.y*1.4,lp.z*2.)*2.2)); gl_FragColor=vec4(sr(196.,226.,240.),(.045+.30*f+.05*b)*op);}', {transparent: true, depthWrite: false}); arena.mesh.renderOrder = 12; agua.mesh.renderOrder = 14; vid.mesh.renderOrder = 15;
  const pg = () => {const c = new THREE.SphereGeometry(0.5, 20, 14); c.scale(1, 0.56, 0.34); const f = new THREE.Shape(); f.moveTo(0, 0); f.quadraticCurveTo(-0.28, 0.34, -0.52, 0.36); f.quadraticCurveTo(-0.34, 0, -0.52, -0.34); f.quadraticCurveTo(-0.28, -0.32, 0, 0); const q = new THREE.ShapeGeometry(f, 8); q.translate(-0.4, 0, 0); const a = new THREE.Shape(); a.moveTo(0.18, 0.22); a.quadraticCurveTo(0, 0.5, -0.24, 0.44); a.lineTo(-0.2, 0.2); a.closePath(); const e = [-1, 1].map((s) => {const o = new THREE.SphereGeometry(0.05, 10, 8); o.translate(0.33, 0.06, s * 0.125); return col(o, '#101418');}); return mergeGeometries([col(c, '#ff7a1e'), col(q, '#ff9a3c'), col(new THREE.ShapeGeometry(a, 8), '#ff9a3c'), ...e])!;};
  const peces = [0, 1, 2].map(() => {const p = pieza(scene, pg(), SOLIDO, {transparent: true}); p.mesh.renderOrder = 13; return p;});
  return {set: (M: Marco, L: number, H: number, An: number, niv: number, t: number, op: number, vivo: number) => {
    const ar = 0.055 * H; arena.set(M, {esc: [L * 0.995, ar * 2, An * 0.99], off: [0, ar, 0], op}); const h = Math.max(0.001, (niv - 2 * ar)); (arena.u.t.value = t); agua.set(M, {esc: [L * 0.992, h, An * 0.985], off: [0, 2 * ar + h / 2, 0], op: niv > 2 * ar + 0.01 ? op : 0, t}); vid.set(M, {esc: [L, H, An], off: [0, H / 2, 0], op});
    peces.forEach((p, i) => {const w = [0.42, -0.35, 0.3][i], a = t * w + i * 2.1, x = Math.sin(a) * L * 0.33, dir = Math.sign(Math.cos(a) * w), g = Math.min(1, Math.abs(Math.cos(a)) * 5), k = [0.62, 0.5, 0.42][i]; p.set(M, {esc: [k * dir * Math.max(0.18, g), k, k], off: [x, 2 * ar + h * [0.55, 0.32, 0.72][i] + 0.06 * Math.sin(t * 1.4 + i), An * [0.12, 0.28, -0.1][i]], op: op * vivo});});
  }};
};
// ---------- el satélite ----------
export const satelite = (scene: THREE.Object3D) => {
  const P = [caja(0.9, 0.62, 0.62, [0, 0, 0], '#d9b25c'), caja(0.5, 0.2, 0.5, [0, 0.4, 0], '#e8edf0'), caja(0.05, 0.05, 1.5, [0, 0, 0], '#c8d0d6')]; for (const s of [-1, 1]) for (let i = 0; i < 4; i++) P.push(caja(0.74, 0.035, 0.44, [0, 0, s * (0.72 + i * 0.47)], i % 2 ? '#24458f' : '#1d3a7c'), caja(0.02, 0.045, 0.44, [0, 0, s * (0.72 + i * 0.47)], '#9fb4d8'));
  const d = new THREE.SphereGeometry(0.42, 24, 8, 0, Math.PI * 2, 0, 1.15); d.scale(1, 0.6, 1); d.translate(0, -0.62, 0); P.push(col(d, '#f2f5f7')); return pieza(scene, mergeGeometries(P)!, SOLIDO, {transparent: true});
};
