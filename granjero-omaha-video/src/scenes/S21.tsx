// 95.7–100.0 · «¿Sabes en qué se había convertido aquel soldado? En sacerdote.» — EL GOLPE.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, box, cyl, fog, grimeTex, mat, mist, normalTex, paint, point, room, spot, wood} from '../kit';
import {Pose, Stick, mix, stand} from '../stick';
import {palomas} from './_palomas';

/** Vidriera: paneles de colores con plomos. shape: 'lanceta' | 'roseta'. */
const glass = (w: number, h: number, shape: 'lanceta' | 'roseta', seed: number) => paint(w, h, (c) => {
  const pal = ['#ffb627', '#ff7a1a', '#c92f2a', '#2f66d0', '#1f9a86', '#7a3fb0', '#ffd66b', '#3d8be0'];
  c.save(); c.beginPath();
  if (shape === 'roseta') c.arc(w / 2, h / 2, w / 2 - 4, 0, 7); else {c.moveTo(4, h); c.lineTo(4, w * 0.75); c.quadraticCurveTo(4, w * 0.18, w / 2, 4); c.quadraticCurveTo(w - 4, w * 0.18, w - 4, w * 0.75); c.lineTo(w - 4, h);}
  c.closePath(); c.clip(); c.fillStyle = '#ffcf6a'; c.fillRect(0, 0, w, h); c.lineWidth = 7; c.strokeStyle = '#1a1008';
  const poly = (p: [number, number][], f: string) => {c.beginPath(); p.forEach((q, i) => (i ? c.lineTo(...q) : c.moveTo(...q))); c.closePath(); c.fillStyle = f; c.fill(); c.stroke();};
  if (shape === 'roseta') {
    for (let ring = 3; ring >= 1; ring--) {const n = ring * 8, r = (w / 2) * (ring / 3); for (let i = 0; i < n; i++) {const a = (i / n) * 6.283, b = ((i + 1) / n) * 6.283; c.beginPath(); c.moveTo(w / 2, h / 2); c.arc(w / 2, h / 2, r, a, b); c.closePath(); c.fillStyle = pal[Math.floor(rnd(i, ring + seed) * pal.length)]; c.fill(); c.stroke();}}
    for (let i = 0; i < 8; i++) {const a = (i / 8) * 6.283; c.beginPath(); c.ellipse(w / 2 + Math.cos(a) * w * 0.24, h / 2 + Math.sin(a) * w * 0.24, w * 0.13, w * 0.055, a, 0, 7); c.fillStyle = i % 2 ? '#ffd66b' : '#c92f2a'; c.fill(); c.stroke();}
    c.beginPath(); c.arc(w / 2, h / 2, w * 0.1, 0, 7); c.fillStyle = '#fff1c0'; c.fill(); c.stroke();
  } else {
    const s = w / 4; for (let y = -1; y * s < h + s; y++) for (let x = 0; x < 4; x++) {const cx = x * s + s / 2, cy = y * s + (x % 2) * s * 0.5, col = () => pal[Math.floor(rnd(x + y * 7 + seed * 31, Math.floor(c.lineWidth)) * pal.length)]; poly([[cx, cy - s / 2], [cx + s / 2, cy], [cx, cy + s / 2], [cx - s / 2, cy]], pal[Math.floor(rnd(x * 5 + y * 13, seed) * pal.length)]); void col;}
    // medallón central: sol
    const my = h * 0.42; for (let i = 0; i < 16; i++) {const a = (i / 16) * 6.283; poly([[w / 2, my], [w / 2 + Math.cos(a - 0.13) * w * 0.48, my + Math.sin(a - 0.13) * w * 0.48], [w / 2 + Math.cos(a + 0.13) * w * 0.48, my + Math.sin(a + 0.13) * w * 0.48]], i % 2 ? '#ffe28a' : '#ff9c2a');}
    c.beginPath(); c.arc(w / 2, my, w * 0.2, 0, 7); c.fillStyle = '#fff4cc'; c.fill(); c.stroke();
  }
  c.restore();
});
/** Haz de luz aditivo (degradado suave). */
const beamTex = () => paint(128, 256, (c) => {const d = c.createImageData(128, 256); for (let y = 0; y < 256; y++) for (let x = 0; x < 128; x++) {const k = Math.pow(Math.sin((Math.PI * x) / 127), 2) * Math.pow(1 - y / 255, 1.3) * (0.75 + 0.25 * Math.sin(x * 0.21)), i = (y * 128 + x) * 4; d.data[i] = d.data[i + 1] = d.data[i + 2] = 255 * k; d.data[i + 3] = 255;} c.putImageData(d, 0, 0);});

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42, 0.5625, 0.1, 80);
  room(scene, '#8a7ab0', '#3a2414', 0.3); fog(scene, '#2a1c26', 0.022);
  // ---- suelo de losas y alfombra ----
  const tiles = paint(512, 512, (c) => {for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {const v = (i + j) % 2 ? 118 : 168; c.fillStyle = `rgb(${v + rnd(i, j) * 22},${v - 8 + rnd(i, j) * 20},${v - 22 + rnd(j, i) * 20})`; c.fillRect(i * 128, j * 128, 128, 128); c.strokeStyle = 'rgba(30,20,12,.7)'; c.lineWidth = 4; c.strokeRect(i * 128, j * 128, 128, 128);}});
  tiles.wrapS = tiles.wrapT = THREE.RepeatWrapping; tiles.repeat.set(6, 14);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(10, 24), mat('#ffffff', 0.28, {map: tiles, metalness: 0.15})); floor.rotation.x = -Math.PI / 2; floor.position.z = 4; floor.receiveShadow = true; scene.add(floor);
  const carpet = paint(256, 1024, (c) => {c.fillStyle = '#7e1f1c'; c.fillRect(0, 0, 256, 1024); c.fillStyle = '#d9a94a'; for (const x of [14, 30, 220, 236]) c.fillRect(x, 0, 7, 1024); for (let y = 30; y < 1024; y += 70) {c.save(); c.translate(128, y); c.rotate(Math.PI / 4); c.fillRect(-9, -9, 18, 18); c.restore();}});
  const cm = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 15), mat('#ffffff', 0.95, {map: carpet, normalMap: normalTex('tela', 8, 3)})); cm.rotation.x = -Math.PI / 2; cm.position.set(0, 0.008, 3.5); cm.receiveShadow = true; scene.add(cm);
  // ---- arquitectura ----
  const stone = mat('#c3ad8a', 0.85, {map: grimeTex('cemento', 2, 0.6), normalMap: normalTex('cemento', 2, 3)}), stoneD = mat('#8d7860', 0.9, {map: grimeTex('cemento', 3, 0.55), normalMap: normalTex('cemento', 3, 3)});
  const arch = new THREE.TorusGeometry(1.1, 0.13, 8, 20, Math.PI), rib = new THREE.TorusGeometry(2.12, 0.11, 8, 36, Math.PI);
  for (let i = 0; i < 7; i++) {
    const z = -3.4 + i * 2.2;
    for (const s of [-1, 1]) {
      const x = s * 2.12;
      scene.add(box(0.62, 0.3, 0.62, stoneD, [x, 0.15, z]), cyl(0.21, 0.24, 3.9, stone, [x, 2.2, z], [0, 0, 0], 16), box(0.58, 0.2, 0.58, stoneD, [x, 4.22, z]));
      for (let k = 0; k < 4; k++) {const a = (k * Math.PI) / 2 + 0.78; scene.add(cyl(0.07, 0.07, 3.9, stone, [x + Math.cos(a) * 0.21, 2.2, z + Math.sin(a) * 0.21], [0, 0, 0], 8));}
      const a = new THREE.Mesh(arch, stone); a.position.set(x, 4.3, z + 1.1); a.rotation.y = Math.PI / 2; a.castShadow = true; scene.add(a);
      scene.add(box(0.3, 2.2, 2.2, stoneD, [x, 6.4, z + 1.1]));
    }
    const r = new THREE.Mesh(rib, stoneD); r.position.set(0, 4.35, z); scene.add(r);
  }
  for (const s of [-1, 1]) {
    scene.add(box(0.2, 7, 18, stoneD, [s * 4.4, 3.5, 3]));
    for (let i = 0; i < 6; i++) {const t = glass(128, 320, 'lanceta', i + (s > 0 ? 20 : 8)); const w = new THREE.Mesh(new THREE.PlaneGeometry(0.75, 1.9), new THREE.MeshBasicMaterial({map: t, alphaTest: 0.05, transparent: true, color: new THREE.Color(1.5, 1.5, 1.5)})); w.position.set(s * 4.29, 2.5, -2.3 + i * 2.2); w.rotation.y = -s * Math.PI / 2; scene.add(w);}
  }
  // muro del fondo con las grandes vidrieras
  scene.add(box(10, 9, 0.3, stoneD, [0, 4.5, -6.3]));
  const winM: THREE.MeshBasicMaterial[] = [];
  const addWin = (w: number, h: number, x: number, y: number, shape: 'lanceta' | 'roseta', seed: number) => {const m = new THREE.MeshBasicMaterial({map: glass(shape === 'roseta' ? 512 : 256, shape === 'roseta' ? 512 : Math.round((256 * h) / w), shape, seed), transparent: true, alphaTest: 0.05, fog: false}); winM.push(m); const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); p.position.set(x, y, -6.13); scene.add(p);
    if (shape === 'roseta') {const t = new THREE.Mesh(new THREE.TorusGeometry(w / 2, 0.1, 8, 40), stone); t.position.set(x, y, -6.1); scene.add(t);} else {for (const s of [-1, 1]) scene.add(box(0.12, h - w * 0.6, 0.18, stone, [x + s * w / 2, y - w * 0.3, -6.1]));}};
  addWin(1.7, 3.7, 0, 2.95, 'lanceta', 1); addWin(0.9, 2.7, -1.75, 2.45, 'lanceta', 2); addWin(0.9, 2.7, 1.75, 2.45, 'lanceta', 3); addWin(2.1, 2.1, 0, 6.1, 'roseta', 4);
  // ---- altar ----
  const gold = mat('#d9a63e', 0.28, {metalness: 0.85, emissive: '#3a2604'}), white = mat('#efe9da', 0.8, {normalMap: normalTex('tela', 3, 2)});
  scene.add(box(4.6, 0.16, 2, stone, [0, 0.08, -4.9]), box(3.8, 0.16, 1.5, stone, [0, 0.24, -5.1]), box(2, 0.8, 0.7, white, [0, 0.72, -5.3]), box(0.5, 0.82, 0.72, mat('#8b1f24', 0.8), [0, 0.72, -5.29]), box(2.14, 0.06, 0.8, white, [0, 1.15, -5.3]), box(0.07, 0.8, 0.06, gold, [0, 1.6, -5.45]), box(0.4, 0.07, 0.06, gold, [0, 1.8, -5.45]));
  // ---- bancos ----
  const bench = wood('#6a4023'), benchD = wood('#4a2a16');
  for (let i = 0; i < 9; i++) for (const s of [-1, 1]) {const z = -2.2 + i * 1.12, x = s * 1.34; scene.add(box(1.36, 0.08, 0.38, bench, [x, 0.46, z]), box(1.36, 0.52, 0.07, bench, [x, 0.7, z + 0.2], [0.1, 0, 0]), box(1.4, 0.07, 0.11, benchD, [x, 0.97, z + 0.23])); for (const e of [-0.7, 0.7]) scene.add(box(0.07, 0.95, 0.52, benchD, [x + e, 0.47, z + 0.06]));}
  // ---- velas ----
  const C: [number, number, number][] = [];
  for (const s of [-1, 1]) {for (let i = 0; i < 24; i++) C.push([s * (0.9 + (i % 8) * 0.13), 0.55 + Math.floor(i / 8) * 0.22 + rnd(i, s + 3) * 0.05, -3.6 - Math.floor(i / 8) * 0.22]); for (let i = 0; i < 5; i++) C.push([s * (0.42 + i * 0.13), 1.36 + (i % 2) * 0.1, -5.15]); for (let i = 0; i < 8; i++) C.push([s * (0.66 + rnd(i, s + 9) * 0.03), 0.95, -1.6 + i * 1.12]);}
  const wax = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.022, 0.026, 1, 8), mat('#f2e3bd', 0.6, {emissive: '#6a4a18', emissiveIntensity: 0.8}), C.length), stems = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.012, 0.018, 1, 6), gold, C.length), o = new THREE.Object3D();
  C.forEach((p, i) => {const h = 0.14 + rnd(i, 71) * 0.12; o.position.set(p[0], p[1] - h / 2, p[2]); o.scale.set(1, h, 1); o.updateMatrix(); wax.setMatrixAt(i, o.matrix); o.position.y = (p[1] - h) / 2; o.scale.y = p[1] - h; o.updateMatrix(); stems.setMatrixAt(i, o.matrix);});
  scene.add(wax, stems);
  const flames = new Puffs(scene, C.length * 2, {add: true});
  const cl = [-1.5, 1.5].map((x) => point(scene, [x, 1.4, -3.3], '#ffa548', 2.6, 6)); point(scene, [0, 1.2, 4.5], '#ffa548', 1.2, 5);
  // ---- luces ----
  const back = spot(scene, [0.6, 5.2, -5.6], [0, 0, 0.6], '#ffd9a0', 130, 0.5, 0.8);
  const front = spot(scene, [1.5, 3.6, 2.6], [0, 1.2, 0], '#ffeccc', 0, 0.32, 0.7, false);
  const aisle = point(scene, [0, 4.2, 2.5], '#b8a0ff', 9, 9); void aisle;
  for (const z of [-1.2, 3.2]) for (const sx of [-1, 1]) point(scene, [sx * 1.55, 3, z + 0.6], sx < 0 ? '#ffb060' : '#8aa8ff', 2.2, 2.8);
  // ---- haces de colores y manchas en el suelo ----
  const bt = beamTex(), beams = ([['#ffc45a', 0, 0.9], ['#ff6a4a', -0.55, 0.45], ['#5a9aff', 0.6, 0.45], ['#ffe2a0', 0.22, 0.5], ['#b080ff', -1.3, 0.35], ['#4ad0b0', 1.35, 0.35]] as [string, number, number][]).map(([col, x, w], i) => {const g = new THREE.PlaneGeometry(w, 8); g.translate(0, -4, 0); const m = new THREE.MeshBasicMaterial({map: bt, color: col, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, opacity: 0.1, side: THREE.DoubleSide}); const p = new THREE.Mesh(g, m); p.position.set(x * 0.5, 5.2, -5.9); p.rotation.set(-0.95 - i * 0.04, 0, x * 0.22, 'ZXY'); scene.add(p); return m;});
  const spotT = paint(128, 128, (c) => {const g = c.createRadialGradient(64, 64, 4, 64, 64, 62); g.addColorStop(0, '#fff'); g.addColorStop(1, '#000'); c.fillStyle = g; c.fillRect(0, 0, 128, 128);});
  for (let i = 0; i < 16; i++) {const m = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.75), new THREE.MeshBasicMaterial({map: spotT, color: ['#ffb627', '#c92f2a', '#2f66d0', '#1f9a86', '#7a3fb0'][i % 5], transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.22})); m.rotation.set(-Math.PI / 2, 0, rnd(i, 81)); m.position.set((rnd(i, 82) - 0.5) * 2, 0.02, -2.5 + rnd(i, 83) * 5); scene.add(m);}
  const dust = new Puffs(scene, 180, {add: true, order: 7}), haze = new Puffs(scene, 14, {light: '#ffd9a0', shade: '#5a3a50', order: 4});
  const doves = palomas(scene, 9);
  // ---- Silva ----
  const s = new Stick('cura', 2, {ppm: 800, box: [-0.6, -0.08, 0.7, 1.95], glow: 0.26}); scene.add(s.mesh);
  // contorno dorado a contraluz (copia de la lámina en color plano)
  const tex = s.mesh.material.map!;
  const halo = [[-0.014, 0.012], [0.014, 0.012], [0, 0.02]].map(([dx, dy]) => {const m = new THREE.ShaderMaterial({uniforms: {t: {value: tex}, k: {value: 1}}, vertexShader: 'varying vec2 v; void main(){v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform sampler2D t; uniform float k; varying vec2 v; void main(){ if(texture2D(t,v).a<.5) discard; gl_FragColor=vec4(vec3(2.6,1.7,.7)*k,1.);}'}); const h = new THREE.Mesh(s.mesh.geometry, m); scene.add(h); return {h, m, dx, dy};});

  const look = {exposure: 1, sun: new THREE.Vector3(0, 3.3, -6.1), shafts: 0.75, shaftColor: '#ffc06a', bloom: 0.55, threshold: 1, ao: 1, aoRadius: 0.6, focus: 9, focusRange: 5, dof: 0.45, sat: 1.06, contrast: 1.1, shadows: '#2a1e58', highlights: '#ffd596', tint: 0.4, flash: 0, vignette: 0.6};
  return {scene, camera, look, update(t) {
    const turn = ramp(t, 98.3, 98.68), reveal = ramp(t, 98.7, 98.98, easeOut), burst = t > 98.73 ? Math.exp(-(t - 98.73) * 4) : 0;
    // cámara: avanza por el pasillo
    const a = ramp(t, 95.7, 98.45, (x) => x * x * (3 - 2 * x) * 0.6 + x * 0.4), b = ramp(t, 98.35, 100.2, easeOut);
    const cz = lerp(lerp(10.6, 4.5, a), 3.05, b), cy = lerp(lerp(2.0, 1.45, a), 1.36, b);
    camera.fov = 42; aim(camera, [lerp(0.12, 0, a) - b * 0.1, cy, cz], [0, lerp(lerp(2.55, 1.55, a), 1.25, b), 0], t, 0.006);
    look.focus = cz; look.focusRange = lerp(3, 0.9, Math.max(a, b)); look.dof = lerp(0.3, 0.75, b);
    // Silva: de espaldas, manos juntas; se gira y la luz lo descubre
    const back0: Pose = {...stand(t, 2), turn: 0, head: -0.08, mood: 'cerrado', hF: [0.16, 0.82], hB: [-0.16, 0.82], fF: [0.11, 0], fB: [-0.11, 0]};
    const calm: Pose = {...stand(t, 2), turn: 0.12, head: -0.02, mood: 'sonrisa', hF: [0.08, 1.1], hB: [-0.18, 0.84], fF: [0.12, 0], fB: [-0.12, 0]};
    const offer: Pose = {...calm, head: 0.07, hF: [0.37, 0.92], lean: 0.05};
    let p = turn < 0.5 ? back0 : mix(calm, offer, ramp(t, 99.1, 99.8));
    if (turn >= 0.5 && t < 98.9) p = {...p, mood: 'cerrado'};
    s.rim = turn >= 0.5 ? {color: '#ffd27a', side: -1, k: 0.95} : null;
    s.set(p, t).at(0, 0, 0, camera);
    const sx = turn > 0 && turn < 1 ? Math.max(0.6, Math.abs(Math.cos(turn * Math.PI))) : 1; s.mesh.scale.x = sx;
    const lit = turn < 0.5 ? 0.008 : lerp(0.008, 0.95, reveal);
    s.mesh.material.color.setScalar(lit); s.mesh.material.emissiveIntensity = 0.26 * lit;
    for (const q of halo) {q.h.position.set(q.dx * sx, q.dy, -0.012); q.h.rotation.copy(s.mesh.rotation); q.h.scale.copy(s.mesh.scale); q.m.uniforms.k.value = lerp(1, 0.45, reveal) + burst * 0.8;}
    front.intensity = reveal * 12 + burst * 22; back.intensity = 130 + burst * 120;
    look.flash = burst * 0.07; look.exposure = lerp(1, 0.86, b) + burst * 0.1; look.shafts = lerp(0.7, 0.4, b) + burst * 0.5;
    for (const m of winM) m.color.setScalar(lerp(1.15, 0.9, b) + burst * 1.2 + Math.sin(t * 1.3) * 0.05);
    beams.forEach((m, i) => (m.opacity = (0.07 + 0.025 * Math.sin(t * 1.1 + i * 2) + burst * 0.12) * (i === 0 ? 1.3 : 1) * lerp(1, 0.6, b)));
    C.forEach((c, i) => {const f = noise1(t * 9, i), y = c[1] + 0.03; flames.set(i * 2, {p: [c[0] + f * 0.004, y, c[2]], s: 0.038 + f * 0.006, a: 0.95, c: '#ffd27a', e: 6, sy: 1.9}); flames.set(i * 2 + 1, {p: [c[0], y, c[2] - 0.01], s: 0.2 + f * 0.03, a: 0.16, c: '#ff8a2a', e: 1});});
    cl.forEach((l, i) => (l.intensity = 2.6 + noise1(t * 7, i + 40) * 0.5));
    for (let i = 0; i < 180; i++) {const y = (rnd(i, 92) * 4.5 + t * 0.05 * (0.4 + rnd(i, 93))) % 4.5; dust.set(i, {p: [(rnd(i, 91) - 0.5) * 3.6 + noise1(t * 0.3, i) * 0.15, y, -4 + rnd(i, 94) * 9 + noise1(t * 0.25, i + 3) * 0.1], s: 0.01 + rnd(i, 95) * 0.018 + burst * 0.008, a: 0.2 + 0.5 * Math.abs(noise1(t * 0.9, i)), c: '#ffd488', e: 2.5});}
    mist(haze, t, {from: [-2.5, 0.2, -5.6], to: [2.5, 2.4, -2.5], size: 2.4, a: 0.16, color: '#ffc995', wind: 0.12});
    for (const q of doves) {
      const i = q.i, u = t - (98.72 + i * 0.07); q.g.visible = u > 0; if (u <= 0) continue;
      const side = i % 2 ? 1 : -1, e = easeOut(clamp(u / 2.2));
      const x = side * (0.25 + e * (0.35 + rnd(i, 101) * 0.75)), y = 0.7 + rnd(i, 102) * 0.6 + u * (0.7 + rnd(i, 103) * 0.7), z = -0.7 - rnd(i, 104) * 1.2 + u * rnd(i, 105) * 0.4;
      q.g.position.set(x, y, z); q.g.rotation.set(-0.35, side * (0.6 + rnd(i, 106) * 0.5), side * -0.2); q.g.scale.setScalar(1.15);
      q.flap(u);
    }
  }};
};
