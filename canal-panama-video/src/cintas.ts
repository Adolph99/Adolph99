// Líneas luminosas de grosor constante en pantalla: rutas (sólidas, que se van dibujando) y corrientes (estelas que fluyen).
import * as THREE from 'three';
import {RH, RW, rnd} from './engine';
export type Cintas = THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>;
type O = {w?: number; color?: THREE.ColorRepresentation; hdr?: number; flow?: boolean; speed?: number; tail?: number; base?: number; n?: number; depth?: boolean; dash?: number; smooth?: boolean};
export const cintas = (curves: THREE.Vector3[][], o: O = {}): Cintas => {
  const {w = 5, color = '#7fe3ff', hdr = 1.6, flow = false, speed = 0.35, tail = 0.5, base = 0, depth = true, dash = 0} = o;
  const P: number[] = [], A: number[] = [], B: number[] = [], K: number[] = [], I: number[] = [];
  curves.forEach((c0, ci) => {
    const c = o.n ? new THREE.CatmullRomCurve3(c0, false, 'centripetal').getSpacedPoints(o.n) : c0, n = c.length, b = P.length / 3, ph = rnd(ci, 91); let L = 0; const l = [0]; for (let i = 1; i < n; i++) {L += c[i].distanceTo(c[i - 1]); l.push(L);}
    c.forEach((p, i) => {const a = c[Math.max(0, i - 1)], d = c[Math.min(n - 1, i + 1)]; for (const s of [-1, 1]) {P.push(p.x, p.y, p.z); A.push(a.x, a.y, a.z); B.push(d.x, d.y, d.z); K.push(s, l[i] / (L || 1), ph, L);} if (i) {const q = b + i * 2; I.push(q - 2, q - 1, q, q, q - 1, q + 1);}});
  });
  const g = new THREE.BufferGeometry(); const at = (k: string, v: number[], n: number) => g.setAttribute(k, new THREE.Float32BufferAttribute(v, n)); at('position', P, 3); at('pa', A, 3); at('pb', B, 3); at('k', K, 4); g.setIndex(I);
  const u = {w: w, col: new THREE.Color(color).multiplyScalar(hdr), t: 0, a: 1, desde: 0, hasta: 1, spd: speed, tail, base, flow: flow ? 1 : 0, dash};
  const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, depthTest: depth, side: THREE.DoubleSide, blending: flow ? THREE.AdditiveBlending : THREE.NormalBlending,
    uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, {value: v}])),
    vertexShader: `attribute vec3 pa,pb; attribute vec4 k; uniform float w; varying vec4 q; vec2 S(vec4 c){return c.xy/max(c.w,1e-5)*vec2(${RW / RH},1.);}
      void main(){q=k; mat4 M=projectionMatrix*modelViewMatrix; vec4 c=M*vec4(position,1.),a=M*vec4(pa,1.),b=M*vec4(pb,1.); vec2 d=S(b)-S(a); d=length(d)>1e-6?normalize(d):vec2(1.,0.); vec2 n=vec2(-d.y,d.x)*k.x*w/${RH}.; n.x/=${RW / RH}; c.xy+=n*c.w; gl_Position=c;}`,
    fragmentShader: `uniform vec3 col; uniform float t,a,desde,hasta,spd,tail,base,flow,dash; varying vec4 q;
      void main(){ if(q.y>hasta||q.y<desde)discard; float e=1.-smoothstep(.45,1.,abs(q.x)); float k=1.;
        if(flow>.5){float f=fract(q.y-t*spd+q.z); f=1.-f; k=pow(clamp(1.-f/tail,0.,1.),1.6)*smoothstep(0.,.06,f)*smoothstep(0.,.12,q.y)*smoothstep(1.,.88,q.y); k=max(k,base*smoothstep(0.,.12,q.y)*smoothstep(1.,.88,q.y));}
        if(dash>0.)k*=step(fract(q.y*q.w/dash-t*spd),.6);
        gl_FragColor=vec4(col,e*k*a);}`});
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 20; return mesh;
};
export const pon = (c: Cintas, v: Partial<Record<'t' | 'a' | 'desde' | 'hasta' | 'w', number>>) => {for (const k in v) c.material.uniforms[k].value = v[k as 't']; c.visible = c.material.uniforms.a.value > 0.005;};
