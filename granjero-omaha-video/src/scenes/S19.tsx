// 86.0–91.2 · «¿Le había disparado él? Nadie puede asegurarlo. Pero Heinrich le escribió.»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, box, cyl, fog, grimeTex, ground, mat, mist, normalTex, paint, point, sky, spot, sun, wood} from '../kit';
import {Pose, Stick, letter, mix, stand, walk} from '../stick';
import {WIN, WALL_Z, despacho, plane} from './_despacho';

const CUT = 89.25;
const interior = () => {
  const scene = new THREE.Scene(), d = despacho(scene);
  d.desk.visible = false; d.chair.visible = false; d.win.children[3].visible = d.win.children[6].visible = false;
  const h = new Stick('abrigo', 1, {ppm: 800, box: [-0.6, -0.08, 0.85, 1.95], glow: 0.2}); h.rim = {color: '#8fb0ff', side: 1, k: 0.95}; scene.add(h.mesh);
  const key = point(scene, [-0.4, 1.9, 0.5], '#ffc07a', 1.4, 4);
  // el reflejo: él mismo, joven, con casco — solo existe dentro del cristal
  const r = new Stick('soldado', 1, {ppm: 800, box: [-0.6, -0.08, 0.85, 1.95]});
  const rm = new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {t: {value: r.mesh.material.map}, k: {value: 0}, time: {value: 0}, fl: {value: 0}, rc: {value: new THREE.Vector4(WIN.x - WIN.w / 2, WIN.y - WIN.h / 2, WIN.x + WIN.w / 2, WIN.y + WIN.h / 2)}}, vertexShader: 'varying vec2 v; varying vec3 w; void main(){v=uv; vec4 p=modelMatrix*vec4(position,1.); w=p.xyz; gl_Position=projectionMatrix*viewMatrix*p;}', fragmentShader: `uniform sampler2D t; uniform float k,time,fl; uniform vec4 rc; varying vec2 v; varying vec3 w; void main(){ if(w.x<rc.x||w.x>rc.z||w.y<rc.y||w.y>rc.w) discard; vec2 u=v+vec2(sin(v.y*90.+time*3.)*.0016+sin(v.y*31.-time*2.)*.002,0.); vec4 c=texture2D(t,u); if(c.a<.3) discard; float l=dot(c.rgb,vec3(.3,.6,.1)); vec3 col=mix(vec3(l),c.rgb,.35)*vec3(.7,.84,1.06)*(1.+fl*2.5); float edge=smoothstep(rc.y,rc.y+.3,w.y); gl_FragColor=vec4(col+vec3(.02,.04,.1),c.a*k*(.35+.65*edge));}`});
  r.mesh.material = rm as unknown as THREE.MeshStandardMaterial; r.mesh.castShadow = false; r.mesh.renderOrder = 3; scene.add(r.mesh);
  const camera = new THREE.PerspectiveCamera(40, 0.5625, 0.05, 60);
  const look = {exposure: 1.08, sun: new THREE.Vector3(WIN.x + 0.3, WIN.y + 0.4, WALL_Z), shafts: 0.22, shaftColor: '#8fa8e0', bloom: 0.45, threshold: 1, ao: 1, aoRadius: 0.3, focus: 2.4, focusRange: 0.6, dof: 0.55, sat: 0.9, contrast: 1.12, shadows: '#16244e', highlights: '#ffd2a0', tint: 0.45, vignette: 0.68, flash: 0, fade: 0};
  const update = (t: number) => {
    const fl = (t > 86.5 ? Math.exp(-(t - 86.5) * 9) : 0) + (t > 86.72 ? Math.exp(-(t - 86.72) * 10) * 0.6 : 0);
    d.update(t, {flash: fl * 0.6, steamOn: false}); d.lampL.intensity = 0.5; d.lampS.intensity = 0.6; look.flash = fl * 0.04;
    const k = ramp(t, 86.0, 89.25, (x) => x);
    camera.fov = 40; aim(camera, [lerp(0.25, 0.55, k), lerp(1.5, 1.45, k), lerp(1.95, 1.2, k)], [lerp(0.46, 0.52, k), lerp(1.27, 1.33, k), -1.1], t, 0.006);
    look.focus = camera.position.distanceTo(new THREE.Vector3(0.45, 1.4, -1.1));
    const up = ramp(t, 87.55, 88.45), lean = ramp(t, 88.2, 89.2), breath = Math.sin(t * 2) * 0.008;
    const a: Pose = {...stand(t, 1), turn: 0.62, head: 0.02, mood: 'triste', look: [0.7, 0], hF: [0.1, 0.82], hB: [-0.14, 0.82]};
    const touch: Pose = {...a, lean: 0.07 + lean * 0.05, head: 0.05 + lean * 0.14, hF: [0.39, 1.28 + breath], mood: 'triste'};
    const p = mix(a, touch, up); if (t > 88.7) p.mood = 'cerrado';
    p.hF = [p.hF[0], p.hF[1] + Math.sin(Math.PI * up) * 0.05];
    h.set(p, t).at(0.14, 0, -1.02);
    const q: Pose = {...stand(t * 0.7, 3), face: -1, turn: 0.55, head: -0.03, mood: t > 88.3 ? 'triste' : 'serio', look: [0.75, 0], hF: [0.12 + 0.3 * ramp(t, 87.85, 88.65), 0.82 + 0.46 * ramp(t, 87.85, 88.65)], hB: [-0.14, 0.82]};
    r.set(q, t).at(0.8, -0.06, WALL_Z + 0.075, undefined, 1.02);
    rm.uniforms.k.value = ramp(t, 86.45, 87.3) * (0.82 + noise1(t * 6, 2) * 0.07); rm.uniforms.time.value = t; rm.uniforms.fl.value = fl;
    key.intensity = 1.4 + noise1(t * 5, 9) * 0.1;
  };
  return {scene, camera, look, update};
};

const exterior = () => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 300);
  sky(scene, {top: '#060b1e', mid: '#162448', horizon: '#3c4a74', ground: '#20263c', sunDir: [-0.4, 0.5, -1], sunColor: '#9fb4ff', sunPower: 0, glow: 0.4, stars: 1, clouds: 0.35, cloudLight: '#3a4772', cloudDark: '#0c1230', envK: 0.6});
  fog(scene, '#232c4c', 0.035);
  sun(scene, [-0.5, 0.6, 0.4], '#8ea6ea', 0.9, 7);
  const snow = mat('#dfe6f4', 0.75, {normalMap: normalTex('arena', 4, 1)});
  ground(scene, 40, 30, 80, (x, z) => Math.sin(x * 2 + z) * 0.008 - (z < -0.9 ? 0.02 : 0), '#c9d4ea', {color2: '#a9b6d4', kind: 'tela', rep: 12, at: [0, -0.01, 3], rough: 0.6});
  // calle de adoquines bajo la nieve y huellas
  for (let i = 0; i < 26; i++) {const f = new THREE.Mesh(new THREE.CircleGeometry(0.06, 10), mat('#7d8aac', 1, {transparent: true, opacity: 0.55, depthWrite: false})); f.rotation.x = -Math.PI / 2; f.scale.x = 1.7; f.position.set(-2.4 + i * 0.09, 0.004, 0.06 + (i % 2) * 0.13); scene.add(f);}
  // casas del pueblo
  const cols = ['#7a5348', '#556079', '#806a4a', '#4c5c58', '#6e4a5a'];
  for (let i = 0; i < 9; i++) {
    const x = -5.6 + i * 1.45, z = -3.7 - rnd(i, 3) * 1.1, w = 1.35, H = 2 + rnd(i, 4) * 1.1;
    scene.add(box(w, H, 1, mat(cols[i % 5], 0.95, {map: grimeTex('cemento', 1, 0.7)}), [x, H / 2, z]));
    const roof = new THREE.Shape(); roof.moveTo(-w / 2 - 0.1, 0); roof.lineTo(w / 2 + 0.1, 0); roof.lineTo(0, 0.75); const e = new THREE.ExtrudeGeometry(roof, {depth: 1.2, bevelEnabled: false}); const rm = new THREE.Mesh(e, mat('#2c2430', 0.9)); rm.position.set(x, H, z - 0.6); scene.add(rm);
    for (const s of [-1, 1]) scene.add(box(Math.hypot(w / 2 + 0.1, 0.75) + 0.02, 0.09, 1.28, snow, [x + (s * (w / 2 + 0.1)) / 2, H + 0.4, z], [0, 0, -s * Math.atan2(0.75, w / 2 + 0.1)]));
    scene.add(box(0.16, 0.45, 0.16, mat('#4a302c', 0.9), [x + 0.35, H + 0.6, z]), box(0.2, 0.06, 0.2, snow, [x + 0.35, H + 0.85, z]));
    for (let r = 0; r < 2; r++) for (const s of [-1, 1]) {const lit = rnd(i * 3 + r, s + 9) > 0.35, m = mat('#1a2440', 0.3, {emissive: lit ? '#ffb24e' : '#1a2448', emissiveIntensity: lit ? 1.5 : 0.4}); const wx = x + s * 0.3, wy = 0.6 + r * 0.8; scene.add(box(0.28, 0.34, 0.03, m, [wx, wy, z + 0.5]), box(0.025, 0.34, 0.02, wood('#2a1c14'), [wx, wy, z + 0.53]), box(0.28, 0.025, 0.02, wood('#2a1c14'), [wx, wy, z + 0.53]), box(0.34, 0.05, 0.1, snow, [wx, wy - 0.2, z + 0.52]));}
  }
  // campanario al fondo
  scene.add(box(0.9, 4.6, 0.9, mat('#3a3a50', 0.95), [-1.4, 2.3, -6.5])); const sp = new THREE.Mesh(new THREE.ConeGeometry(0.72, 1.7, 4), mat('#252840', 0.8)); sp.position.set(-1.4, 5.45, -6.5); sp.rotation.y = Math.PI / 4; scene.add(sp);
  // farola
  const iron = mat('#171a22', 0.45, {metalness: 0.7});
  scene.add(cyl(0.035, 0.055, 2.2, iron, [1.0, 1.1, -0.55]), cyl(0.09, 0.11, 0.12, iron, [1.0, 0.06, -0.55]), box(0.34, 0.03, 0.03, iron, [0.86, 2.18, -0.55]), cyl(0.02, 0.11, 0.09, iron, [0.72, 2.16, -0.55]), cyl(0.085, 0.065, 0.14, mat('#fff0c0', 0.4, {emissive: '#ffc468', emissiveIntensity: 3.2}), [0.72, 2.04, -0.55]));
  const lampL = spot(scene, [0.72, 2.0, -0.35], [0.35, 0, 0.1], '#ffc070', 14, 0.95, 0.7); lampL.shadow.camera.far = 8; const glowL = point(scene, [0.55, 1.75, 0.35], '#ffb866', 1.5, 3.5);
  // buzón amarillo
  const yellow = mat('#e8b014', 0.42, {metalness: 0.25, emissive: '#3a2600'}), MX = 0.5, MZ = -0.17;
  scene.add(box(0.34, 0.46, 0.2, yellow, [MX, 1.12, MZ]), cyl(0.1, 0.1, 0.34, yellow, [MX, 1.35, MZ], [0, 0, Math.PI / 2], 20), box(0.07, 0.9, 0.07, iron, [MX, 0.45, MZ]), box(0.24, 0.035, 0.02, mat('#141008', 0.8), [MX - 0.02, 1.27, MZ + 0.105]), box(0.27, 0.025, 0.045, yellow, [MX - 0.02, 1.305, MZ + 0.115]));
  const label = paint(256, 160, (c) => {c.clearRect(0, 0, 256, 160); c.fillStyle = '#1a1406'; c.textAlign = 'center'; c.font = '800 70px FrauncesV'; c.fillText('POST', 128, 72); c.lineWidth = 9; c.strokeStyle = '#1a1406'; c.beginPath(); c.arc(128, 118, 26, 0, 7); c.stroke(); c.beginPath(); c.moveTo(74, 118); c.lineTo(182, 118); c.stroke(); c.fillRect(178, 102, 20, 32);});
  scene.add(plane(0.24, 0.15, mat('#ffffff', 0.5, {map: label, transparent: true}), [MX, 1.08, MZ + 0.101]), box(0.38, 0.035, 0.24, snow, [MX, 1.455, MZ]));
  // cerca y abetos nevados
  for (let i = 0; i < 40; i++) {const x = -4 + i * 0.21; scene.add(box(0.05, 0.55 + (i % 2) * 0.03, 0.03, wood('#4a3628'), [x, 0.27, -1.5]), box(0.065, 0.035, 0.05, snow, [x, 0.57 + (i % 2) * 0.015, -1.5]));}
  scene.add(box(8.4, 0.04, 0.02, wood('#3a2a1e'), [0, 0.38, -1.48]));
  for (const [x, z, s] of [[-1.7, -2.1, 1], [1.95, -1.9, 1.15], [-3.2, -2.6, 1.3]] as const) for (let k = 0; k < 4; k++) {const c = new THREE.Mesh(new THREE.ConeGeometry((0.55 - k * 0.11) * s, 0.55 * s, 9), mat('#1c3a34', 0.9)); c.position.set(x, (0.45 + k * 0.34) * s, z); c.castShadow = true; const n = new THREE.Mesh(new THREE.ConeGeometry((0.34 - k * 0.07) * s, 0.24 * s, 9), snow); n.position.set(x, (0.62 + k * 0.34) * s, z + 0.01); scene.add(c, n);}
  const h = new Stick('abrigo', 1, {ppm: 750, box: [-0.6, -0.08, 0.9, 1.95], glow: 0.2}); h.rim = {color: '#ffcf80', side: 1, k: 0.95}; scene.add(h.mesh);
  const env = paint(128, 80, (c) => {c.fillStyle = '#17120f'; c.fillRect(0, 0, 128, 80); c.fillStyle = '#fbf3df'; c.fillRect(6, 6, 116, 68); c.strokeStyle = '#b9a988'; c.lineWidth = 4; c.beginPath(); c.moveTo(6, 6); c.lineTo(64, 46); c.lineTo(122, 6); c.stroke(); c.fillStyle = '#cf3f2b'; c.fillRect(94, 48, 20, 20);});
  const mail = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.14), new THREE.MeshStandardMaterial({map: env, roughness: 0.9, emissive: '#ffffff', emissiveMap: env, emissiveIntensity: 0.25})); scene.add(mail);
  const flakes = new Puffs(scene, 420, {light: '#ffffff', shade: '#c4d0f0', order: 8}), breathP = new Puffs(scene, 8, {light: '#dfe6f8', shade: '#8a96b8', order: 6}), haze = new Puffs(scene, 16, {light: '#8a98c8', shade: '#2a3458', order: 4});
  const look = {exposure: 1.05, sun: new THREE.Vector3(0.72, 2.04, -0.55), shafts: 0.3, shaftColor: '#ffc070', bloom: 0.6, threshold: 1, ao: 1, aoRadius: 0.4, focus: 2.8, focusRange: 0.7, dof: 0.6, sat: 0.95, contrast: 1.1, shadows: '#1a2a5a', highlights: '#ffd8a0', tint: 0.45, vignette: 0.62, flash: 0, fade: 0};
  const update = (t: number) => {
    const k = ramp(t, CUT, 91.3, (x) => x);
    camera.fov = 40; aim(camera, [lerp(-0.25, 0.2, k), lerp(1.55, 1.38, k), lerp(3.55, 2.55, k)], [lerp(0.15, 0.24, k), lerp(1.17, 1.24, k), 0], t, 0.006);
    look.focus = camera.position.distanceTo(new THREE.Vector3(0.2, 1.2, 0));
    const x = lerp(-0.5, 0.02, ramp(t, CUT - 0.1, 89.85, (v) => v * (2 - v)));
    const come: Pose = {...walk(x + 0.5, t), turn: 0.75, mood: 'neutral', hF: [0.22, 1.0], front: letter()};
    const hold: Pose = {...stand(t, 1), turn: 0.7, head: 0.16, mood: 'triste', look: [0.4, -0.7], hF: [0.27, 1.12], hB: [-0.14, 0.82], front: letter()};
    let p: Pose = t < 89.85 ? mix(come, hold, ramp(t, 89.6, 89.85)) : hold; p.front = letter();
    // acerca la carta, duda, la suelta
    const near = ramp(t, 89.9, 90.25), back = ramp(t, 90.25, 90.45) - ramp(t, 90.55, 90.75), gone = ramp(t, 90.75, 90.98, (v) => v * v), rel = ramp(t, 90.92, 91.15);
    p.hF = [lerp(p.hF[0], 0.34, near) - back * 0.1, lerp(p.hF[1], 1.3, near) - back * 0.05];
    if (back > 0.4) {p.mood = 'miedo'; p.head = 0.05; p.look = [0.1, 0];}
    if (t > 90.7) {p.mood = 'neutral'; p.head = 0.14;}
    if (rel > 0) {p.hF = [lerp(0.34, 0.14, rel), lerp(1.3, 0.92, rel)]; p.mood = 'triste';}
    if (t > 90.75) p.front = undefined;
    h.set(p, t).at(x, 0, 0);
    mail.visible = t > 90.75 && gone < 0.99;
    mail.scale.set(1.18, 1.18 * (1 - gone), 1); mail.position.set(lerp(x + 0.39, MX - 0.02, gone), lerp(1.35, 1.27, gone), lerp(0.02, MZ + 0.12, gone)); mail.rotation.z = lerp(0.15, 0, gone);
    for (let i = 0; i < 420; i++) {const v = 0.16 + rnd(i, 2) * 0.18, u = (rnd(i, 3) + t * v / 2.8) % 1; flakes.set(i, {p: [(rnd(i, 4) - 0.5) * 5 + Math.sin(t * 1.3 + i) * 0.09 - u * 0.4, 2.8 * (1 - u), -3 + rnd(i, 5) * 4.6], s: 0.012 + rnd(i, 6) * 0.02, a: 0.9, c: '#eef3ff', e: 0.8});}
    for (let i = 0; i < 8; i++) {const u = (t * 0.7 + i / 8) % 1; breathP.set(i, {p: [x + 0.14 + u * 0.22, 1.42 + u * 0.1, 0.03], s: 0.05 + u * 0.14, a: t > 89.85 ? 0.22 * Math.sin(Math.PI * u) * (i < 4 ? 1 : 0) : 0, c: '#dfe6f8'});}
    mist(haze, t, {from: [-4, 0.1, -3], to: [4, 0.8, -1.6], size: 2.2, a: 0.2, color: '#6a7ab0', wind: 0.2});
    glowL.intensity = 1.5 + noise1(t * 6, 3) * 0.08;
  };
  return {scene, camera, look, update};
};

export const build = (): Built => {
  const a = interior(), b = exterior();
  const out: Built = {scene: a.scene, camera: a.camera, look: a.look, update(t) {
    const s = t < CUT ? a : b; out.scene = s.scene; out.camera = s.camera; out.look = s.look; s.camera.aspect = 810 / 1440; s.camera.updateProjectionMatrix();
    s.update(t);
  }};
  return out;
};
