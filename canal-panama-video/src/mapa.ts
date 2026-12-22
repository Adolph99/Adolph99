// Lo que se levanta sobre el mapa real: la ruta, el perfil de alturas del canal (cortina) y el barco 3D que lo recorre.
import * as THREE from 'three';
import {Cintas, cintas} from './cintas';
import {barco} from './barco';
import {clamp, lerp, ramp} from './engine';
import {CANAL, R, Tierra, ll} from './tierra';
const C = new THREE.Vector3(0, -R, 0), N = 900;
export const EJE = new THREE.CatmullRomCurve3(CANAL.map(([a, b]) => ll(a, b, 0)), false, 'centripetal'); EJE.arcLengthDivisions = 1200;
const cerca = (la: number, lo: number) => {const p = ll(la, lo); let b = 0, d = 1e9; for (let i = 0; i <= N; i++) {const q = EJE.getPointAt(i / N).distanceTo(p); if (q < d) {d = q; b = i / N;}} return b;};
/** Posición (0..1 a lo largo del canal) de cada juego de esclusas. */
export const sG = cerca(9.2705, -79.924), sPM = cerca(9.0185, -79.6136), sM = cerca(8.9968, -79.5914);
const DS = 0.02; // ancho ilustrativo de cada escalón
export const ESCALONES = [sG - DS, sG, sG + DS, sPM - DS * 1.4, sM, sM + DS];
/** Altura del agua (m) a lo largo del canal: tres escalones de subida y tres de bajada. */
export const nivel = (s: number, suave = 0.0015) => {let y = 0; ESCALONES.forEach((e, i) => (y += (i < 3 ? 1 : -1) * (26 / 3) * ramp(s, e - suave, e + suave))); return y;};
export const punto = (s: number, h = 0) => {const p = EJE.getPointAt(clamp(s)); return p.addScaledVector(p.clone().sub(C).normalize(), h);};
export class Mapa extends Tierra {
  ruta: Cintas; hecho: Cintas; cresta?: Cintas; cortina?: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>; nave: THREE.Group; h0 = 0.3;
  constructor(public m: {ex?: number; perfil?: number; nave?: number; w?: number} = {}) {
    super({ex: m.ex}); const pts = Array.from({length: 301}, (_, i) => punto(i / 300, 0.35)); this.ruta = cintas([pts], {w: m.w ?? 6, color: '#f2f7fb', hdr: 0.95, depth: false}); this.hecho = cintas([pts], {w: (m.w ?? 6) * 1.8, color: '#6fdcff', hdr: 1.6, depth: false}); this.scene.add(this.ruta, this.hecho); this.hecho.material.uniforms.hasta.value = 0;
    this.nave = barco({nombre: ''}).g; this.nave.scale.setScalar(m.nave ?? 0.03); this.nave.renderOrder = 30; this.scene.add(this.nave); this.nave.visible = false;
    if (m.perfil) {const P: number[] = [], U: number[] = [], I: number[] = [], top: THREE.Vector3[] = [], S: number[] = []; for (let i = 0; i <= N; i++) S.push(i / N); for (const e of ESCALONES) S.push(e - 0.0016, e - 0.0005, e + 0.0005, e + 0.0016); S.sort((a, b) => a - b); S.forEach((s, i) => {const y = nivel(s), a = punto(s, 0.05), b = punto(s, this.h0 + y * m.perfil!); P.push(a.x, a.y, a.z, b.x, b.y, b.z); U.push(s, 0, s, 1); top.push(b); if (i) {const q = i * 2; I.push(q - 2, q - 1, q, q, q - 1, q + 1);}});
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); this.cortina = new THREE.Mesh(g, new THREE.ShaderMaterial({transparent: true, side: THREE.DoubleSide, depthWrite: false, uniforms: {hasta: {value: 0}, a: {value: 1}}, vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform float hasta,a; varying vec2 u; void main(){if(u.x>hasta)discard; vec3 c=mix(vec3(.015,.08,.18),vec3(.09,.42,.66),u.y*u.y); gl_FragColor=vec4(c,a*mix(.5,.88,u.y));}'})); this.cortina.renderOrder = 15; this.cortina.frustumCulled = false; this.cresta = cintas([top], {w: 8, color: '#ffffff', hdr: 1.5, depth: false}); this.scene.add(this.cortina, this.cresta);}
  }
  /** Revela el perfil hasta s. */
  perfil(s: number, a = 1) {if (!this.cortina || !this.cresta) return; this.cortina.material.uniforms.hasta.value = s; this.cortina.material.uniforms.a.value = a; this.cresta.material.uniforms.hasta.value = s; this.cresta.material.uniforms.a.value = a; this.cortina.visible = this.cresta.visible = s > 0.001 && a > 0.01;}
  /** Altura (km) a la que se dibuja el agua en s. */
  alto(s: number) {return this.h0 + nivel(s) * (this.m.perfil ?? 0);}
  barcoEn(s: number, h = this.alto(s), esc?: number) {const e = 0.004, p = punto(s, h), f = punto(Math.min(1, s + e)).sub(punto(Math.max(0, s - e))).normalize(), up = p.clone().sub(C).normalize(), r = new THREE.Vector3().crossVectors(f, up).normalize(), g = this.nave; g.visible = true; if (esc) g.scale.setScalar(esc); g.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(r, new THREE.Vector3().crossVectors(r, f), f.clone().negate())); g.position.copy(p).addScaledVector(up, g.scale.x * 1.5); return p;}
}
/** Lat/lon de un punto del canal (para que la cámara lo siga). */
export const latlon = (s: number): [number, number] => {const n = CANAL.length - 1, q = EJE.getUtoTmapping(clamp(s), 0) * n, i = Math.min(n - 1, Math.floor(q)), f = q - i; return [lerp(CANAL[i][0], CANAL[i + 1][0], f), lerp(CANAL[i][1], CANAL[i + 1][1], f)];};
