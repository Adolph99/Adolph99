// Sistema de partículas determinista: cada una se calcula a partir del tiempo, así que un fotograma sale igual se pinte cuando se pinte.
import * as THREE from 'three';
import {RH} from './engine';
import {RUIDO, Vec} from './luz';
const FS = [
  // burbuja: borde brillante, centro transparente y reflejo del sol
  `float r=length(q); if(r>1.)discard; float b=smoothstep(.55,.95,r)*smoothstep(1.,.93,r),l=exp(-dot(q-vec2(-.35,.42),q-vec2(-.35,.42))*16.),l2=exp(-dot(q-vec2(.4,-.45),q-vec2(.4,-.45))*9.)*.35; vec3 o=sr(170.,226.,244.)*(b*.85+.10)+vec3(1.)*(l+l2); gl_FragColor=vec4(sal(o),clamp(b*.8+l+l2+.08,0.,1.)*a);`,
  // mota de polvo fuera de foco
  `float r=length(q); if(r>1.)discard; float d=smoothstep(1.,.72,r)*(.65+.35*smoothstep(.4,.9,r)); gl_FragColor=vec4(sr(196.,216.,246.),d*a);`,
  // gota de espuma
  `float r=dot(q,q); if(r>1.)discard; gl_FragColor=vec4(sal(mix(sr(150.,186.,206.),sr(240.,246.,248.),smoothstep(.5,-.6,q.y*-1.+.2))),(1.-r)*a);`,
];
export const puntos = (scene: THREE.Object3D, n: number, modo: 0 | 1 | 2, orden = 13) => {
  const g = new THREE.BufferGeometry(), P = new THREE.BufferAttribute(new Float32Array(n * 3), 3), Q = new THREE.BufferAttribute(new Float32Array(n * 2), 2); g.setAttribute('position', P); g.setAttribute('ra', Q);
  const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: modo === 1 ? THREE.AdditiveBlending : THREE.NormalBlending, vertexShader: `attribute vec2 ra; varying float a; void main(){vec4 v=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*v; float s=ra.x*projectionMatrix[1][1]*${RH.toFixed(1)}/max(-v.z,1e-4),mi=${(RH / 1920 * 2.2).toFixed(3)}; gl_PointSize=max(s,mi); a=ra.y*min(1.,s/mi*s/mi); if(ra.y<.004)gl_Position=vec4(9.,9.,9.,1.);}`, fragmentShader: RUIDO + `varying float a; void main(){vec2 q=(gl_PointCoord*2.-1.)*vec2(1.,-1.); ${FS[modo]}}`});
  const x = new THREE.Points(g, m); x.frustumCulled = false; x.renderOrder = orden; scene.add(x);
  return {mesh: x, set: (f: (i: number) => {p: Vec; r: number; a: number} | null, on = true) => {x.visible = on; if (!on) return; for (let i = 0; i < n; i++) {const q = f(i); if (q) {P.setXYZ(i, ...q.p); Q.setXY(i, q.r, q.a);} else Q.setXY(i, 0, 0);} P.needsUpdate = Q.needsUpdate = true;}};
};
