// «¿Sabes por qué? Porque su agua es menos salada, pesa menos y ocupa más espacio.»  Dos columnas de agua que salen del propio mapa.
import * as THREE from 'three';
import {Built, easeOut, lerp, ramp, rnd, smooth} from '../engine';
import {cue, span} from '../timing';
import {SOL} from '../luz';
import {LOOK_MAPA, linea, tiza, vista} from '../mapa';
import {panama} from './S05';
const columna = (scene: THREE.Object3D, color: string, n: number, s0: number) => {
  const L = 0.5, g = new THREE.Group(); scene.add(g); const u = {c: {value: new THREE.Color(color)}, h: {value: 1}, t: {value: 0}, op: {value: 1}};
  const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: u, vertexShader: 'varying vec3 p,n; void main(){p=position; n=normalize(normalMatrix*normal); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 p,n; uniform vec3 c; uniform float h,t,op; void main(){vec3 q=vec3(p.x/${L}+.5,(p.y+.5)*h/${L},p.z/${L}+.5); vec3 a=abs(fract(q*3.-.5)-.5)/fwidth(q*3.); vec3 f=abs(n); vec3 w=abs(p*2.); float g=1.-smoothstep(.3,1.5,min(min(a.x+step(.8,fwidth(q.x)*0.)*9.,a.y),a.z)); float b=0.; vec3 e=vec3(smoothstep(.93,1.,abs(p.x)*2./${L}),smoothstep(.985,1.,abs(p.y)*2.),smoothstep(.93,1.,abs(p.z)*2./${L})); b=max(max(e.x*e.y,e.y*e.z),e.x*e.z); float y=p.y+.5; vec3 o=c*(.10+.32*y+.10*sin(y*h*22.+t*2.))*(f.y>.5?1.9:(n.x<0.?1.35:.8))+c*g*.22+vec3(.75,1.,1.)*b*.9; gl_FragColor=vec4(o,(.62+.3*b)*op);}`});
  const geo = new THREE.BoxGeometry(L, 1, L), box = new THREE.Mesh(geo, m); box.renderOrder = 23; g.add(box);
  const P = new Float32Array(n * 3), pg = new THREE.BufferGeometry(), at = new THREE.BufferAttribute(P, 3); pg.setAttribute('position', at); const pm = new THREE.ShaderMaterial({transparent: true, depthWrite: false, depthTest: false, uniforms: {op: {value: 0}}, vertexShader: 'void main(){vec4 p=modelViewMatrix*vec4(position,1.); gl_PointSize=62./-p.z; gl_Position=projectionMatrix*p;}', fragmentShader: 'uniform float op; void main(){vec2 q=abs(gl_PointCoord-.5); float a=smoothstep(.42,.34,max(q.x,q.y)); gl_FragColor=vec4(vec3(1.,.98,.92)*(.75+.5*step(gl_PointCoord.y,.5)),a*op);}'}), pts = new THREE.Points(pg, pm); pts.frustumCulled = false; pts.renderOrder = 24; g.add(pts);
  // sombra arrojada sobre el mapa: la base barrida en dirección contraria al sol
  const su = {s: {value: new THREE.Vector2()}, op: {value: 0.62}}, sm = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), new THREE.ShaderMaterial({transparent: true, depthWrite: false, depthTest: false, uniforms: su, vertexShader: 'varying vec2 p; void main(){p=vec2(position.x,-position.y); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 p; uniform vec2 s; uniform float op; void main(){float a=0.; for(int i=0;i<40;i++){float k=float(i)/39.; vec2 q=abs(p-s*k)-${L / 2}; float d=max(q.x,q.y); a=max(a,smoothstep(.02+.10*k,-.02-.05*k,d)*(1.-.35*k));} float ao=exp(-max(max(abs(p.x),abs(p.y))-${L / 2},0.)*9.)*.5; gl_FragColor=vec4(0.,.012,.03,max(a,ao)*op);}`})); sm.rotation.x = -Math.PI / 2; sm.position.y = 0.012; sm.renderOrder = 21; g.add(sm);
  return {set: (x: number, z: number, h: number, sal: number, t: number) => {su.s.value.set((-SOL.x / SOL.y) * h, (-SOL.z / SOL.y) * h); g.position.set(x, 0, z); g.visible = h > 0.01; box.scale.set(1, h, 1); box.position.y = h / 2; u.h.value = h; u.t.value = t; pm.uniforms.op.value = sal; for (let i = 0; i < n; i++) {const a = rnd(i, s0), b = rnd(i, s0 + 1), c = rnd(i, s0 + 2); P[i * 3] = (a - 0.5) * L * 0.9; P[i * 3 + 1] = h * (0.04 + 0.92 * ((b + 0.012 * Math.sin(t * 1.3 + i)) % 1)); P[i * 3 + 2] = (c - 0.5) * L * 0.9;} at.needsUpdate = true;}};
};
export const build = (): Built => {
  const {scene, camera, W, M} = panama(); const [ini, fin] = span('S06'), por = cue('S06', 'porque'), men = cue('S06', 'menos'), sal = cue('S06', 'salada', 0, true), pes = cue('S06', 'pesa'), ocu = cue('S06', 'ocupa'), esp = cue('S06', 'espacio', 0, true);
  const a = columna(scene, '#2f8dff', 26, 1), b = columna(scene, '#22d8c4', 90, 7), rp = tiza(scene, 'PACÍFICO', 0.165), rc = tiza(scene, 'CARIBE', 0.165), n0 = linea(scene, 2, 0.007, '#ffffff', 1.3), fl = linea(scene, 2, 0.014, '#ffd36b', 1.8);
  return {scene, camera, look: {...LOOK_MAPA, dof: 0.2}, update: (t) => {
    const e = ramp(t, ini, por + 0.2, easeOut), s = ramp(t, men - 0.1, sal), q = ramp(t, pes - 0.05, esp - 0.1, smooth), k = ramp(t, ini, fin, smooth); W.mesh.visible = false; M.set({t, nf: 6, nub: 0.14, rel: 0.07, flu: 0.8, red: 0.2, luz: 0.6});
    vista(camera, [0, 0.42, 0.0], lerp(7.0, 6.4, k), lerp(46, 54, k), lerp(74, 90, k), t, {sube: 0.06}); M.set({}, camera); W.set({}, camera); const h = 0.92 * e, ha = h + 0.24 * q; a.set(0.35, 0.5, ha, s, t); b.set(0.35, -0.5, h, s, t);
    rp.set([0.75, 0.02, 0.5], e, 1, {cam: camera}); rc.set([0.75, 0.02, -0.5], e, 1, {cam: camera});
    n0.set((x) => [0.6, h, lerp(-0.9, 0.9, x)], q, 0.9, {d: 22}); fl.set((x) => [0.62, lerp(h, ha, x), 0.83], q);
  }};
};
