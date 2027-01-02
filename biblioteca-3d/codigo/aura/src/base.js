// Motor: malla binaria, GLSL común, materiales y pase de imagen.
import * as T from 'three';
export {T};
export const G = {t: 0};                       // tiempo global para los sombreadores
export const mezcla = (a, b, k) => a + (b - a) * k, lim = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sua = (a, b, x) => {const k = lim((x - a) / (b - a)); return k * k * (3 - 2 * k);}, sale = (x, n = 3) => 1 - (1 - lim(x)) ** n, entra = (x, n = 3) => lim(x) ** n;
export const azar = s => {let a = (s * 2654435761) >>> 0; return () => {a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296;};};
export const ruido1 = (x, s = 0) => {const i = Math.floor(x), f = x - i, h = n => {const v = Math.sin(n * 127.1 + s * 311.7) * 43758.5453; return (v - Math.floor(v)) * 2 - 1;}; return mezcla(h(i), h(i + 1), f * f * (3 - 2 * f));};
export const col = (h, k = 1) => {const c = new T.Color(h); return new T.Vector3(c.r * k, c.g * k, c.b * k);};   // sRGB -> lineal
export const v3 = (x, y, z) => new T.Vector3(x, y, z);
export async function binario(n) {
  const [m, b] = await Promise.all([fetch(`public/${n}.json`).then(r => r.json()), fetch(`public/${n}.bin`).then(r => r.arrayBuffer())]), A = {f4: Float32Array, u4: Uint32Array, u1: Uint8Array}; const r = {meta: m};
  for (const [k, p] of Object.entries(m.partes)) r[k] = Object.assign(new A[p.t](b, p.o, p.n), {s: p.s}); return r;
}
export const RUIDO = `
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec2 e=vec2(0,1);return mix(mix(mix(h31(i),h31(i+e.yxx),f.x),mix(h31(i+e.xyx),h31(i+e.yyx),f.x),f.y),mix(mix(h31(i+e.xxy),h31(i+e.yxy),f.x),mix(h31(i+e.xyy),h31(i+e.yyy),f.x),f.y),f.z);}
float f2(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n2(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.7;a*=.5;}return s;}
float f3(vec3 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n3(p);p=p.yzx*2.03+vec3(1.7,9.2,4.1);a*=.5;}return s;}
float f3c(vec3 p){return .55*n3(p)+.28*n3(p.zxy*2.1+4.)+.17*n3(p*4.3+9.);}
`;
export const LUCES = `
uniform vec3 Ld[4];uniform vec3 Lc[4];uniform vec3 Ac;uniform vec3 As;uniform vec3 Rc;uniform float Rp;uniform vec3 Nc;uniform vec2 Nd;uniform float Cy;
vec3 niebla(vec3 c,float d){return mix(c,Nc,1.-exp(-pow(max(0.,d-Nd.x)*Nd.y,1.2)));}
`;
// luz compartida por todo lo que se pinta en una escena
export const LUZ = {Ld: {value: [0, 1, 2, 3].map(() => v3(0, 1, 0))}, Lc: {value: [0, 1, 2, 3].map(() => v3(0, 0, 0))}, Ac: {value: v3(.1, .1, .1)}, As: {value: v3(.02, .02, .02)}, Rc: {value: v3(1, 1, 1)}, Rp: {value: 3}, Nc: {value: v3(0, 0, 0)}, Nd: {value: new T.Vector2(1e5, 0)}, Cy: {value: -1e6}, t: {value: 0}};
export function luces({l = [], cielo = [0x223344, 1], suelo = [0x080808, 1], borde = [0xffffff, 1, 3], niebla = [0, 1e5, 0, 1]}) {
  for (let i = 0; i < 4; i++) {const q = l[i]; if (q) {LUZ.Ld.value[i].set(...q[0]).normalize(); LUZ.Lc.value[i].copy(col(q[1], q[2]));} else LUZ.Lc.value[i].set(0, 0, 0);}
  LUZ.Ac.value.copy(col(...cielo)); LUZ.As.value.copy(col(...suelo)); LUZ.Rc.value.copy(col(borde[0], borde[1])); LUZ.Rp.value = borde[2] ?? 3; LUZ.Nc.value.copy(col(niebla[0], niebla[3] ?? 1)); LUZ.Nd.value.set(niebla[1], niebla[2]);
}
export const mat = (vs, fs, u = {}, o = {}) => new T.ShaderMaterial({glslVersion: T.GLSL3, uniforms: {...LUZ, ...u}, vertexShader: vs, fragmentShader: `precision highp float;out vec4 sal;\n${RUIDO}${LUCES}\nuniform float t;\n` + fs, ...o});
export const TELA_VS = `out vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const tri = new T.PlaneGeometry(2, 2), camO = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
export class Pase {constructor(fs, u = {}, o = {}) {this.m = mat(TELA_VS, 'in vec2 u;' + fs, u, {depthTest: false, depthWrite: false, ...o}); this.e = new T.Scene(); const q = new T.Mesh(tri, this.m); q.frustumCulled = false; this.e.add(q); this.u = this.m.uniforms;} pinta(r, dest) {r.setRenderTarget(dest); r.render(this.e, camO);}}
export const lienzo = (w, h, o = {}) => new T.WebGLRenderTarget(Math.round(w), Math.round(h), {type: T.HalfFloatType, format: T.RGBAFormat, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false, ...o});
