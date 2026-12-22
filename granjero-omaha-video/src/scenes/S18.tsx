// 80.1–86.0 · «Diecinueve años. Tres heridas de bala. En esa misma playa. Y seguía vivo.»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Foam, Puffs, Sea, balloon, box, fog, ground, hedgehog, landingCraft, mat, mist, paint, plume, point, ship, sky, spot, stake, sun, wire} from '../kit';
import {Draw, Pose, Stick, V2, kneel, mix, run, stand} from '../stick';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42, 0.5625, 0.1, 600);
  const SUN: [number, number, number] = [0.14, 0.2, -1];
  sky(scene, {top: '#4a5866', mid: '#8d979c', horizon: '#cfc7b8', ground: '#5a5a58', sunDir: SUN, sunColor: '#e8e4dc', clouds: 0.85, cloudLight: '#dedbd4', cloudDark: '#525c66', sunPower: 0, glow: 0.35, envK: 0.75});
  fog(scene, '#b4b1a9', 0.013);
  const key = sun(scene, [0.5, 0.65, 0.55], '#dfe4ea', 1.3, 6, [0, 0, 4]);
  const gold = spot(scene, [1.6, 6, 0.6], [0, 0.4, 4], '#ffd48a', 0, 0.3, 0.8, false), face = point(scene, [0.9, 1.3, 5.3], '#ffe0b0', 0, 4);
  // ---- playa ----
  const beach = (x: number, z: number) => clamp((z - 2) * 0.05, -1.4, 2) + Math.sin(x * 0.7 + z * 0.4) * 0.025 * clamp(Math.abs(x) - 0.8);
  ground(scene, 40, 30, 160, beach, '#a8957a', {color2: '#7d6e59', at: [0, 0, 11], rep: 18, rough: 0.7});
  const sea = new Sea(scene, 260, 200, [0, -0.02, -96], 0.3, '#40565c', 90, 0.24), foam = new Foam(scene, 60, 2.6, 0.04, 1.8, 3);
  for (let i = 0; i < 11; i++) {const h = i % 4 === 3 ? stake(1) : hedgehog(0.95), x = [-3.4, 3.1, 1.6, -6, -2.2, 6, 4.4, -4.8, 0.7, -8, 9][i], z = [1.6, 0.6, -1.4, 3, -3.5, -2, 2.8, -1, -5, -4, 1][i]; h.position.set(x, beach(x, z) - 0.12, z); h.rotation.y = i * 1.9; h.traverse((o) => (o.castShadow = true)); scene.add(h);}
  const rest = hedgehog(0.72); rest.position.set(-0.46, beach(-0.4, 3.55) - 0.08, 3.52); rest.rotation.y = 0.5; rest.traverse((o) => (o.castShadow = true)); scene.add(rest);
  const boats = [[-5.5, -9, 0.5], [5, -14, -0.35], [-11, -18, 0.15]].map(([x, z, r]) => {const b = landingCraft(); b.position.set(x, -0.35, z); b.rotation.set(0, r, 0.04); (b.userData.ramp as THREE.Group).rotation.x = 1.72; scene.add(b); return b;});
  for (let i = 0; i < 8; i++) {const h = ship(i % 2 ? 'transporte' : 'destructor', '#67737a'); h.position.set(-100 + i * 29, -1.2, -105 - rnd(i, 4) * 60); h.rotation.y = 0.4 + rnd(i, 5) * 0.8; scene.add(h);}
  for (let i = 0; i < 5; i++) {const b = balloon(); b.position.set(-36 + i * 18, -4, -66 - i * 7); scene.add(b);}
  const w = wire(3.4); w.position.set(3.2, beach(3, 3.2) - 0.05, 3.1); w.rotation.y = -0.4; scene.add(w);
  // restos: cascos, cajas, fusil, maderas
  const olive = mat('#5d5a3c', 0.6, {metalness: 0.3}), crate = mat('#7a6a44', 0.85), dark = mat('#2a2620', 0.6, {metalness: 0.4});
  for (const [x, z, r] of [[0.85, 4.5, 0.4], [-1.4, 3.0, 2], [1.9, 2.1, 1]] as const) {const h = new THREE.Mesh(new THREE.SphereGeometry(0.14, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), olive); h.position.set(x, beach(x, z) + 0.01, z); h.rotation.set(0.2 * r, r, 0.15); h.castShadow = true; scene.add(h);}
  for (const [x, z, s] of [[-1.9, 3.7, 1], [1.75, 3.4, 0.8], [-1.6, 1.3, 1.2]] as const) scene.add(box(0.45 * s, 0.26 * s, 0.3 * s, crate, [x, beach(x, z) + 0.1 * s, z], [0.05, s * 2, 0.1]));
  scene.add(box(0.75, 0.035, 0.07, dark, [0.75, beach(0.75, 4.75) + 0.03, 4.75], [0, -0.5, 0]), box(0.25, 0.06, 0.09, mat('#5a3a22', 0.7), [0.47, beach(0.47, 4.6) + 0.04, 4.59], [0, -0.5, 0]));
  for (let i = 0; i < 120; i++) {const x = (rnd(i, 11) - 0.5) * 5, z = 2.4 + rnd(i, 12) * 4.5, m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.012 + rnd(i, 13) * 0.03, 0), mat(i % 5 ? '#6f6354' : '#3b342c', 0.9)); m.position.set(x, beach(x, z) + 0.005, z); m.scale.y = 0.5; m.castShadow = true; scene.add(m);}
  // soldados a lo lejos, auxiliando
  const far = Array.from({length: 4}, (_, i) => {const s = new Stick('yanqui', 5 + i, {ppm: 170}); scene.add(s.mesh); return {s, x: [-3.6, 2.6, 4.8, -5.5][i], z: [0.2, -0.8, 1.4, -2][i], v: [0.4, -0.3, -0.45, 0.35][i]};});
  // ---- Silva y el médico ----
  const P: {chest: V2; sh: V2; arm: V2; neck: V2} = {chest: [0, 0], sh: [0, 0], arm: [0, 0], neck: [0, 0]};
  const band = (c: CanvasRenderingContext2D, a: V2, b: V2, wd: number) => {c.lineCap = 'round'; for (const [col, k] of [['#17120f', 0.025], ['#f1ecdf', 0]] as const) {c.strokeStyle = col; c.lineWidth = wd + k; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke();} c.strokeStyle = 'rgba(120,100,80,.55)'; c.lineWidth = 0.006; c.beginPath(); c.moveTo(a[0], a[1] + wd * 0.18); c.lineTo(b[0], b[1] + wd * 0.18); c.moveTo(a[0], a[1] - wd * 0.22); c.lineTo(b[0], b[1] - wd * 0.12); c.stroke();};
  let thigh = () => {};
  const wounds: Draw = (c, j) => {const ux = j.neck[0] - j.hip[0], uy = j.neck[1] - j.hip[1], L = Math.hypot(ux, uy), u: V2 = [ux / L, uy / L], n: V2 = [u[1], -u[0]]; const at = (a: number, s: number): V2 => [j.hip[0] + u[0] * a + n[0] * s, j.hip[1] + u[1] * a + n[1] * s];
    band(c, at(0.27, -0.11), at(0.3, 0.12), 0.095); band(c, at(0.48, -0.08), at(0.3, 0.11), 0.05); P.chest = at(0.34, 0.05); P.neck = j.neck;
    const dx = j.fF[0] - j.hip[0], dy = j.fF[1] - j.hip[1], D = Math.min(0.858, Math.hypot(dx, dy)), h = Math.sqrt(Math.max(0, 0.43 * 0.43 - (D * D) / 4)), knee: V2 = [j.hip[0] + dx / 2 - (dy / D) * h, j.hip[1] + dy / 2 + (dx / D) * h];
    const th: V2 = [lerp(j.hip[0], knee[0], 0.62), lerp(j.hip[1], knee[1], 0.62)], tn: V2 = [-(knee[1] - j.hip[1]) / 0.43, (knee[0] - j.hip[0]) / 0.43]; P.sh = th; thigh = () => band(c, [th[0] - tn[0] * 0.05, th[1] - tn[1] * 0.05], [th[0] + tn[0] * 0.05, th[1] + tn[1] * 0.05], 0.1);};
  const armBand: Draw = (c, j) => {thigh();const a: V2 = [lerp(j.elF[0], j.hF[0], 0.12), lerp(j.elF[1], j.hF[1], 0.12)], b: V2 = [lerp(j.elF[0], j.hF[0], 0.55), lerp(j.elF[1], j.hF[1], 0.55)]; band(c, a, b, 0.082); P.arm = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];};
  const silva = new Stick('silva', 2, {ppm: 850, box: [-0.75, -0.14, 1.1, 1.3], glow: 0.24}); scene.add(silva.mesh);
  const medicKit: Draw = (c, j) => {const [x, y] = [lerp(j.sh[0], j.elF[0], 0.5), lerp(j.sh[1], j.elF[1], 0.5)]; c.fillStyle = '#f4f1e8'; c.strokeStyle = '#17120f'; c.lineWidth = 0.012; c.beginPath(); c.arc(x, y, 0.065, 0, 7); c.fill(); c.stroke(); c.fillStyle = '#c8322a'; c.fillRect(x - 0.042, y - 0.013, 0.084, 0.026); c.fillRect(x - 0.013, y - 0.042, 0.026, 0.084);};
  const medic = new Stick('yanqui', 9, {ppm: 520, box: [-1, -0.12, 1.1, 2.05]}); scene.add(medic.mesh);
  // destellos de las heridas
  const gt = paint(128, 128, (c) => {const g = c.createRadialGradient(64, 64, 2, 64, 64, 62); g.addColorStop(0, '#fff'); g.addColorStop(0.25, 'rgba(255,190,140,.8)'); g.addColorStop(1, 'rgba(255,60,30,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); c.fillStyle = 'rgba(255,230,200,.7)'; c.fillRect(2, 62, 124, 4); c.fillRect(62, 14, 4, 100);});
  const beats = [81.86, 82.18, 82.5].map(() => {const s = new THREE.Sprite(new THREE.SpriteMaterial({map: gt, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, transparent: true, color: new THREE.Color(2.4, 1.4, 1)})); scene.add(s); const l = point(scene, [0, 0, 0], '#ff7a50', 0, 1.6); return {s, l};});
  // sol que rompe las nubes
  const disc = new THREE.Sprite(new THREE.SpriteMaterial({map: paint(256, 256, (c) => {const g = c.createRadialGradient(128, 128, 4, 128, 128, 126); g.addColorStop(0, '#fff'); g.addColorStop(0.16, '#fff0c0'); g.addColorStop(0.4, 'rgba(255,190,90,.35)'); g.addColorStop(1, 'rgba(255,170,60,0)'); c.fillStyle = g; c.fillRect(0, 0, 256, 256);}), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false})); disc.position.set(9, 15.5, -90); disc.scale.setScalar(34); scene.add(disc);
  const beamT = paint(128, 256, (c) => {const d = c.createImageData(128, 256); for (let y = 0; y < 256; y++) for (let x = 0; x < 128; x++) {const k = Math.pow(Math.sin((Math.PI * x) / 127), 2) * Math.sin((Math.PI * (y + 10)) / 275), i = (y * 128 + x) * 4; d.data[i] = d.data[i + 1] = d.data[i + 2] = 255 * clamp(k); d.data[i + 3] = 255;} c.putImageData(d, 0, 0);});
  const beams = [0.5, 0.28, 0.4].map((w2, i) => {const m = new THREE.MeshBasicMaterial({map: beamT, color: '#ffd9a0', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, opacity: 0}); const p = new THREE.Mesh(new THREE.PlaneGeometry(w2, 6), m); p.position.set(0.45 + i * 0.32 - 0.3, 2.6, 3.2 - i * 0.2); p.rotation.z = -0.36 - i * 0.05; scene.add(p); return m;});
  const smoke = new Puffs(scene, 140, {light: '#d9d4cc', shade: '#35363c'}), motes = new Puffs(scene, 70, {add: true, order: 8});
  // ---- la página que se deshace ----
  const page = paint(540, 960, (c) => {const g = c.createRadialGradient(270, 450, 80, 270, 480, 640); g.addColorStop(0, '#f2e6c6'); g.addColorStop(1, '#b8975f'); c.fillStyle = g; c.fillRect(0, 0, 540, 960); c.fillStyle = 'rgba(42,29,16,.75)'; c.font = '29px FrauncesV'; ['Entre los que lograron contarlo', 'figura un joven soldado', 'estadounidense:'].forEach((s, i) => c.fillText(s, 40, 300 + i * 42)); c.font = '29px FrauncesV'; ['de diecinueve años, alcanzado', 'por tres disparos en esa misma', 'playa. Sobrevivió.'].forEach((s, i) => c.fillText(s, 40, 530 + i * 42)); c.font = '800 66px FrauncesV'; c.shadowColor = '#ffb020'; c.shadowBlur = 24; c.fillStyle = '#9a6a10'; c.fillText('David Silva', 40, 460); c.fillRect(40, 474, 368, 6);});
  const dis = new THREE.ShaderMaterial({transparent: true, depthTest: false, depthWrite: false, uniforms: {t: {value: page}, k: {value: 0}}, vertexShader: 'varying vec2 v; void main(){v=uv; gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `uniform sampler2D t; uniform float k; varying vec2 v; float h(vec2 p){return fract(sin(dot(p,vec2(12.99,78.23)))*43758.5);} float n(vec2 p){vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);} void main(){float d=n(v*vec2(5.,9.))*.55+n(v*vec2(17.,30.))*.2+length(v-vec2(.5,.53))*.55; float e=k*1.35-.05; if(d<e) discard; vec4 c=texture2D(t,(v-.5)*(1.-k*.18)+.5); float edge=1.-smoothstep(e,e+.07,d); vec3 col=c.rgb*.8+edge*step(.001,k)*vec3(3.,1.7,.6); gl_FragColor=vec4(col,1.);}`});
  const sheet = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), dis); sheet.frustumCulled = false; sheet.renderOrder = 30; scene.add(sheet);

  const look = {exposure: 1, sun: null as THREE.Vector3 | null, shafts: 0, shaftColor: '#ffd9a0', bloom: 0.45, threshold: 1.05, ao: 1, aoRadius: 0.4, focus: 3, focusRange: 0.9, dof: 0.65, sat: 0.7, contrast: 1.08, shadows: '#2c4256', highlights: '#eee4d4', tint: 0.4, vignette: 0.55, flash: 0};
  const SX = 0, SZ = 4;
  return {scene, camera, look, update(t) {
    sea.update(t); foam.update(t);
    boats.forEach((b, i) => {b.position.y = sea.h(b.position.x, b.position.z, t) - 0.36; b.rotation.z = Math.sin(t * 1.1 + i) * 0.04;});
    // cámara: baja desde la altura, rodea y se acerca a su cara
    const a = ramp(t, 80.1, 83.6, easeOut), b = ramp(t, 83.4, 85.0), c = ramp(t, 84.9, 86.1, easeOut);
    const px = lerp(lerp(lerp(1.6, 0.5, a), 0.3, b), -0.02, c), py = lerp(lerp(lerp(3.0, 1.35, a), 1.15, b), 0.98, c), pz = lerp(lerp(lerp(9.4, 7.35, a), 7.0, b), 6.2, c);
    camera.fov = 42; aim(camera, [px, py, pz], [lerp(lerp(0.05, -0.27, a), -0.18, c), lerp(lerp(0.4, 0.55, a), 0.6, c), SZ], t, 0.008);
    look.focus = Math.hypot(px, pz - SZ); look.focusRange = lerp(1.1, 0.5, c); look.dof = lerp(0.5, 0.8, c);
    const wake = ramp(t, 85.0, 85.45, easeOut), open = ramp(t, 85.05, 85.9, easeOut), grip = ramp(t, 84.95, 85.35);
    // Silva recostado en el erizo
    const breath = t < 85 ? Math.sin(t * 1.5) * 0.012 : Math.sin(clamp((t - 85.1) / 0.9) * Math.PI) * 0.09;
    const lying: Pose = {...stand(t, 2), helmet: false, hip: [0, 0.14], lean: -0.52 - breath, head: 0.42, turn: 0.25, fF: [0.74, 0.03], fB: [0.66, 0.07], hF: [0.2, 0.2], hB: [0.1, 0.13], mood: 'cerrado', mid: wounds, front: armBand};
    const awake: Pose = {...lying, lean: -0.42 - breath, head: -0.02 - breath, turn: 0.15, hF: [-0.07, 0.48], mood: 'cerrado', look: [0.15, 0.6]};
    const p = mix(lying, awake, grip);
    if (t > 85.06) p.mood = t > 85.5 ? 'sonrisa' : 'asombro'; else if (t > 81.85 && t < 83) {p.mood = 'cerrado'; p.head += Math.sin((t - 81.85) * 19) * 0.07;}
    silva.rim = {color: wake > 0.3 ? '#ffd58a' : '#e8eef2', side: 1, k: 0.55 + wake * 0.4}; const sy = beach(SX, SZ) - 0.035;
    silva.set(p, t).at(SX, sy, SZ, camera);
    // tres latidos de luz
    const ry = silva.mesh.rotation.y, W = (q: V2) => new THREE.Vector3(SX + Math.cos(ry) * q[0], sy + q[1], SZ - Math.sin(ry) * q[0] + 0.08);
    [P.chest, P.sh, P.arm].forEach((q, i) => {const d = t - [81.86, 82.18, 82.5][i], k = d < 0 ? 0 : Math.exp(-d * 5) * clamp(d * 25) + (t < 82.95 ? 0.18 * clamp(d * 4) : 0.18 * clamp(1 - (t - 82.95) * 3) * clamp(d * 4)); const b = beats[i]; b.s.position.copy(W(q)); b.s.scale.setScalar(0.08 + 0.3 * k); b.s.material.opacity = clamp(k); b.s.visible = k > 0.01; b.l.position.copy(b.s.position).add(new THREE.Vector3(0, 0, 0.12)); b.l.intensity = k * 0.9;});
    // el médico llega corriendo y se arrodilla
    const arrive = ramp(t, 80.9, 83.15, (x) => x * (2 - x)), mx = lerp(-3.6, -0.98, arrive), down = ramp(t, 82.95, 83.45);
    const rp: Pose = {...run(mx * 1.6, t), mood: 'miedo'};
    const care: Pose = {...kneel(t), hF: [0.62 + Math.sin(t * 3) * 0.015, 0.65 + Math.sin(t * 5) * 0.012], hB: [0.43, 0.56], head: 0.12, lean: 0.24, turn: 0.75, mood: t > 85.15 ? 'sonrisa' : 'serio', look: [0.7, -0.4]};
    const mp = mix(rp, care, down); mp.front = medicKit;
    if (t > 85.15) {mp.head = -0.04; mp.lean = 0.16;}
    medic.set(mp, t).at(mx, beach(mx, SZ - 0.22), SZ - 0.22, camera);
    far.forEach((f, i) => {const d = (t - 80) * f.v, x = f.x + d; f.s.set({...stand(t, i), fF: [0.12 + Math.sin(d * 9) * 0.22, Math.max(0, Math.cos(d * 9)) * 0.08], fB: [-0.11 - Math.sin(d * 9) * 0.22, Math.max(0, -Math.cos(d * 9)) * 0.08], lean: 0.18, face: f.v > 0 ? 1 : -1, turn: 0.8, mood: 'serio'}, t).at(x, Math.max(beach(x, f.z), -0.1), f.z, camera);});
    // humo y motas
    plume(smoke, t, 0, 34, [-6.5, 0, -6], {h: 6, size: 1.3, color: '#4c4a4c', a: 0.75, wind: 1.1, seed: 1});
    plume(smoke, t, 34, 34, [5.2, 0, -12], {h: 8, size: 1.8, color: '#55524f', a: 0.7, wind: 0.8, seed: 40});
    plume(smoke, t, 68, 22, [3.4, beach(3.4, 0), -0.2], {h: 2.4, size: 0.55, color: '#6a645c', a: 0.55, wind: 1.3, speed: 0.14, seed: 90});
    mist(smoke, t, {from: [-20, 0.3, -34], to: [20, 2.6, -2], size: 7, a: 0.3, color: '#cbc8c0', i0: 90, n: 50, wind: 0.5});
    for (let i = 0; i < 70; i++) {const u = (rnd(i, 92) + t * 0.05 * (0.5 + rnd(i, 93))) % 1; motes.set(i, {p: [(rnd(i, 91) - 0.5) * 2.6 + u * 0.3 + noise1(t * 0.4, i) * 0.1, u * 2, 3.4 + rnd(i, 94) * 1.6], s: 0.008 + rnd(i, 95) * 0.014, a: (0.12 + open * 0.55) * Math.sin(Math.PI * u), c: open > 0.3 ? '#ffd790' : '#e8e8e8', e: 2});}
    // luz: gris perla que se abre; luego el sol
    const born = ramp(t, 80.1, 81.4, easeOut);
    key.intensity = 1.3 + open * 0.3; gold.intensity = open * 130; face.intensity = open * 2.2;
    disc.material.opacity = open; beams.forEach((m, i) => (m.opacity = open * (0.16 + 0.05 * Math.sin(t * 2 + i * 2))));
    look.sun = open > 0.01 ? disc.position : null; look.shafts = open * 0.85; look.sat = lerp(0.62, 0.72, born) + open * 0.3; look.exposure = lerp(1.35, 1, born) + open * 0.04; look.bloom = 0.45 + (1 - born) * 0.4 + open * 0.15; look.flash = (1 - born) * 0.06;
    // la página se abre
    const k = ramp(t, 80.12, 81.05, (x) => x); dis.uniforms.k.value = k; sheet.visible = k < 0.999;
  }};
};
