// Balanza: «¿Sabes por qué? Porque su agua es menos salada, pesa menos y ocupa más espacio.»
// Física exacta: misma base; al Pacífico hay que ponerle MÁS altura de agua para que pese lo mismo.
import * as THREE from 'three';
import {Built, Look, aim, easeOut, lerp, ramp, rnd, smooth} from '../engine';
import {cue, span} from '../timing';
import {box, cyl, mat, spot, sun} from '../kit';
import {Flechas, estrellas, rotulo} from '../mar';
import {Stick, stand} from '../stick';
import {LOOK_MAQ} from './S05';
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 0.5625, 0.1, 80); scene.background = new THREE.Color('#04182a'); scene.fog = new THREE.FogExp2('#04182a', 0.022); const look: Partial<Look> = {...LOOK_MAQ, bloom: 0.5};
  estrellas(scene, 260, 50, 0.4); scene.add(new THREE.HemisphereLight('#c8ecff', '#123448', 1.35)); sun(scene, [-0.5, 1, 0.8], '#ffe8c8', 2.6, 5, [0, 1.5, 0], 1024); spot(scene, [3, 6, 4], [0, 1.6, 0], '#8fe6ff', 60, 0.6, 0.9, false);
  const [ini, fin] = span('S06'), men = cue('S06', 'menos'), sal = cue('S06', 'salada', 0, true), pes = cue('S06', 'pesa'), p2 = cue('S06', 'menos', 1, true), ocu = cue('S06', 'ocupa'), esp = cue('S06', 'espacio', 0, true);
  scene.add(box(30, 0.2, 30, mat('#0a3148', 0.55), [0, -0.1, 0])); const br = mat('#d9a441', 0.32, {metalness: 0.75, emissive: '#5a3a08', emissiveIntensity: 0.5}), osc = mat('#17394c', 0.5);
  scene.add(cyl(0.75, 0.9, 0.16, br, [0, 0.08, 0], [0, 0, 0], 40), cyl(0.07, 0.1, 1.5, br, [0, 0.9, 0]), cyl(0.13, 0.13, 0.22, br, [0, 1.65, 0], [Math.PI / 2, 0, 0], 24));
  const viga = new THREE.Group(); viga.position.set(0, 1.65, 0); viga.add(box(2.5, 0.09, 0.09, br)); scene.add(viga);
  const lado = (s: number, col: string, prof: string) => {const g = new THREE.Group(); g.add(cyl(0.62, 0.52, 0.08, br, [0, 0.16, 0], [0, 0, 0], 40), cyl(0.035, 0.035, 0.18, br, [0, 0.05, 0]));
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.82, 1, 0.82), new THREE.ShaderMaterial({transparent: true, side: THREE.DoubleSide, depthWrite: false, uniforms: {a: {value: new THREE.Color(col)}, b: {value: new THREE.Color(prof)}, H: {value: 1}, t: {value: 0}}, vertexShader: 'varying vec3 p,n; void main(){p=position; n=normal; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 p,n; uniform vec3 a,b; uniform float H,t; void main(){float y=(.5-p.y)*H; vec3 c=mix(a,b,clamp(y*.75,0.,1.)); vec3 d=abs(p)-vec3(.41,.5,.41); d.y*=H; float e=max(max(min(-d.x,-d.y)<.0?0.:exp(-max(-d.x,-d.y)*42.),exp(-max(-d.y,-d.z)*42.)),exp(-max(-d.x,-d.z)*42.)); c+=vec3(.6,1.,1.)*e*.9; float al=.62; if(n.y>.5){c=a*1.5+.12*sin(p.x*22.+t*2.)*sin(p.z*19.-t*1.6); al=.8;} c+=vec3(.5,.9,1.)*exp(-y*24.)*.5; gl_FragColor=vec4(c,al+e*.3);}`})); m.renderOrder = 4; g.add(m); scene.add(g);
    const N = 150, sa = new THREE.InstancedMesh(new THREE.BoxGeometry(0.036, 0.036, 0.036), new THREE.MeshBasicMaterial({color: new THREE.Color('#ffffff').multiplyScalar(1.25)}), N); sa.renderOrder = 5; sa.frustumCulled = false; g.add(sa); return {g, m, sa, s};};
  const cb = lado(-1, '#16b3b0', '#064b5e'), pc = lado(1, '#2b7df0', '#0a2f8a'), o = new THREE.Object3D();
  const rC = rotulo('CARIBE', 0.3, {color: '#d6fff8', glow: 1.2}), rP = rotulo('PACÍFICO', 0.3, {color: '#dbeaff', glow: 1.2}), rS = rotulo('más sal', 0.27, {color: '#ffffff'}), rs = rotulo('menos sal', 0.27, {color: '#ffffff'}), rM = rotulo('¡más alto!', 0.34, {color: '#ffe08a', glow: 1.3}); scene.add(rC.mesh, rP.mesh, rS.mesh, rs.mesh, rM.mesh);
  const fl = new Flechas(scene, 1, '#ffe08a', 1.5, 0.045); const yo = new Stick('viajero', 3, {ppm: 520, glow: 0.3}); yo.rim = {color: '#bff4ff', side: 1, k: 0.6}; scene.add(yo.mesh);
  return {scene, camera, look, update: (t) => {
    const e = ramp(t, ini, ini + 0.8, easeOut), til = 0.21 * ramp(t, pes - 0.05, p2, easeOut) * (1 - ramp(t, ocu + 0.1, esp, smooth)) + 0.012 * Math.sin(t * 2.2) * e, H0 = 1.15, H = H0 + 0.62 * ramp(t, ocu, esp, smooth);
    viga.rotation.z = til; for (const [l, h, n] of [[cb, H0, 150], [pc, H, 46]] as const) {const x = l.s * 1.2 * Math.cos(til), y = 1.65 + l.s * 1.2 * Math.sin(til); l.g.position.set(x, y, 0); l.g.rotation.y = l.s * -0.2 + 0.05 * Math.sin(t * 0.5); l.m.scale.y = h; l.m.position.y = 0.2 + h / 2; l.m.material.uniforms.H.value = h; l.m.material.uniforms.t.value = t;
      const ap = ramp(t, men - 0.35, sal, (k) => k); for (let i = 0; i < 150; i++) {const on = i < n && ap > (i / n) * 0.7; const cae = easeOut(Math.min(1, Math.max(0, (ap - (i / n) * 0.7) * 3.3))); o.position.set((rnd(i, 1) - 0.5) * 0.7 + 0.012 * Math.sin(t * 1.3 + i), lerp(0.2 + h + 0.7, 0.26 + (rnd(i, 2) * 0.92 + 0.02 * Math.sin(t + i * 2)) * (h - 0.12), cae), (rnd(i, 3) - 0.5) * 0.7); o.rotation.set(i + t * 0.4, i * 2, 0); o.scale.setScalar(on ? 0.8 + rnd(i, 4) * 0.7 : 0); o.updateMatrix(); l.sa.setMatrixAt(i, o.matrix);} l.sa.instanceMatrix.needsUpdate = true;}
    const z = ramp(t, men, esp, smooth); aim(camera, [lerp(-1.8, 1.0, z), lerp(2.7, 3.0, z), lerp(lerp(15.2, 14.2, e), 13.4, z)], [0, lerp(1.75, 1.95, z), 0], t, 0.012);
    const lab = (r: typeof rC, x: number, y: number, k: number, op = 1) => {r.set(k, op); r.mesh.position.set(x, y, 0.75); r.mesh.quaternion.copy(camera.quaternion);};
    lab(rC, cb.g.position.x, cb.g.position.y - 0.24, ramp(t, ini + 0.1, ini + 0.6)); lab(rP, pc.g.position.x, pc.g.position.y - 0.24, ramp(t, ini + 0.25, ini + 0.75));
    const os = 1 - ramp(t, ocu - 0.1, ocu + 0.2); lab(rS, cb.g.position.x, cb.g.position.y + H0 + 0.52, ramp(t, men, men + 0.4), os); lab(rs, pc.g.position.x, pc.g.position.y + H0 + 0.52, ramp(t, men, men + 0.4), os);
    lab(rM, pc.g.position.x - 0.1, pc.g.position.y + H + 0.52, ramp(t, ocu + 0.25, esp)); fl.set(0, [pc.g.position.x + 0.56, pc.g.position.y + 0.2 + H0 - 0.1, 0.45], [0, 1, 0], Math.max(0.0001, (H - H0) * 1.25));
    yo.set({...stand(t, 3), face: 1, turn: 0.4, look: [t < pes ? 0.2 : 0.7, 1], head: -0.18, mood: t > ocu ? 'asombro' : 'neutral', hF: t < men ? [0.16, 1.2] : [0.2, 0.86]}, t); yo.at(-0.95, 0, 2.3, camera, 0.6); void fin;
  }};
};
