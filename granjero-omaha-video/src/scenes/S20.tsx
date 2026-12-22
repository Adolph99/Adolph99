// 91.2–95.7 · «Las cartas volvían. Y siguió buscando, hasta que lo encontró.»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, box, cyl, grimeTex, mat, normalTex, paint, point, room, spot, wood} from '../kit';
import {Draw, Pose, Stick, mix, sit, stand, walk} from '../stick';
import {DESK_Y, WIN, WALL_Z, despacho} from './_despacho';

const CUT1 = 92.82, CUT2 = 94.38;

const envelope = (seed: number) => paint(384, 250, (c) => {
  c.fillStyle = ['#efe2bf', '#e6d8b6', '#f4ead0'][seed % 3]; c.fillRect(0, 0, 384, 250); c.strokeStyle = '#7a5c34'; c.lineWidth = 7; c.strokeRect(3, 3, 378, 244);
  for (let i = 0; i < 14; i++) {c.fillStyle = i % 2 ? '#b33a2c' : '#2c4c8a'; c.fillRect(i * 28 + 4, 7, 18, 9); c.fillRect(i * 28 + 4, 234, 18, 9);}
  c.fillStyle = '#2a2a50'; c.font = '600 40px CaveatV'; c.fillText('David Silva', 130, 186); c.fillText('Estados Unidos', 130, 224); c.font = '30px CaveatV'; c.fillText('H. Severloh', 24, 52);
  c.fillStyle = '#6a8a5a'; c.fillRect(306, 28, 54, 64); c.strokeStyle = '#f4ead0'; c.lineWidth = 4; c.strokeRect(312, 34, 42, 52);
  c.save(); c.translate(176, 100); c.rotate(-0.2 - (seed % 3) * 0.05); c.strokeStyle = 'rgba(190,30,24,.94)'; c.fillStyle = 'rgba(190,30,24,.94)'; c.lineWidth = 9; c.strokeRect(-150, -42, 300, 84); c.font = '800 54px FrauncesV'; c.textAlign = 'center'; c.fillText('DEVUELTA', 0, 19, 278); c.restore();
});

/** Reverso liso: sin él, el texto se vería en espejo. */
const dorso = (g: THREE.BufferGeometry, col: string) => {const b = new THREE.Mesh(g, new THREE.MeshStandardMaterial({color: col, roughness: 0.9, side: THREE.BackSide})); return b;};
// ---------- 1. las cartas vuelven ----------
const returns = () => {
  const scene = new THREE.Scene(), d = despacho(scene), camera = new THREE.PerspectiveCamera(42, 0.5625, 0.05, 60);
  const h = new Stick('abrigo', 1, {ppm: 750, box: [-0.75, -0.08, 0.95, 1.8], glow: 0.2}); h.rim = {color: '#8fb0ff', side: -1, k: 0.85}; scene.add(h.mesh);
  const maps = [0, 1, 2].map((i) => envelope(i));
  const mats = maps.map((t) => new THREE.MeshStandardMaterial({map: t, side: THREE.FrontSide, roughness: 0.85, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: 0.1}));
  const geo = new THREE.PlaneGeometry(0.21, 0.137);
  const E = Array.from({length: 64}, (_, i) => {const m = new THREE.Mesh(geo, mats[i % 3]); m.castShadow = i < 30; m.add(dorso(geo, '#dccfae')); scene.add(m); const onDesk = i % 3 !== 2; return {m, x: onDesk ? 0.38 + rnd(i, 1) * 0.85 : rnd(i, 1) < 0.35 ? -1.1 + rnd(i, 5) * 0.55 : 0.55 + rnd(i, 5) * 0.8, z: onDesk ? -0.34 + rnd(i, 2) * 0.36 : 0.3 + rnd(i, 2) * 0.8, floor: onDesk ? DESK_Y + 0.006 + i * 0.0006 : 0.012 + i * 0.0002, t0: 90.2 + rnd(i, 3) * 2.3, v: 0.62 + rnd(i, 4) * 0.35};});
  const hero = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.221), mats[0]); scene.add(hero);
  const look = {exposure: 1.1, sun: new THREE.Vector3(WIN.x, WIN.y + 0.2, WALL_Z), shafts: 0.2, shaftColor: '#8fa8e0', bloom: 0.4, threshold: 1.05, ao: 1, aoRadius: 0.3, focus: 2.5, focusRange: 0.7, dof: 0.55, sat: 0.82, contrast: 1.1, shadows: '#1a2654', highlights: '#f2d2a8', tint: 0.45, vignette: 0.66, flash: 0, fade: 0};
  return {scene, camera, look, update(t: number) {
    d.update(t); d.lampL.intensity = 1.0; d.lampS.intensity = 2.8;
    const k = ramp(t, 91.2, CUT1, (x) => x), sag = ramp(t, 91.5, 92.6);
    camera.fov = 42; aim(camera, [lerp(1.0, 0.6, k), lerp(1.75, 1.55, k), lerp(2.85, 2.35, k)], [lerp(0.3, 0.26, k), lerp(1.02, 0.98, k), 0], t, 0.007);
    look.focus = camera.position.distanceTo(new THREE.Vector3(0.2, 1.05, 0));
    const a: Pose = {...sit(t, 0.48), lean: 0.14, head: 0.1, turn: 0.55, mood: 'triste', look: [0.4, -0.7], hF: [0.46, 0.83], hB: [0.34, 0.8]};
    const down: Pose = {...a, lean: 0.34, head: 0.34, turn: 0.45, mood: 'cerrado', hF: [0.27, 1.19], hB: [0.34, 0.8]};
    h.set(mix(a, down, sag), t).at(0, 0, 0);
    for (const [i, e] of E.entries()) {
      const fall = 2.55 - (t - e.t0) * e.v, y = Math.max(e.floor, fall), air = clamp((y - e.floor) * 4);
      e.m.visible = t > e.t0;
      e.m.position.set(e.x + Math.sin(t * 1.9 + i * 2) * 0.09 * air, y, e.z + Math.cos(t * 1.4 + i) * 0.05 * air);
      e.m.rotation.set(lerp(-Math.PI / 2, -0.35 + Math.sin(t * 2.1 + i) * 0.75, air), Math.sin(t * 1.5 + i * 3) * 0.8 * air, lerp(rnd(i, 9) * 1.4 - 0.7, rnd(i, 9) * 6 + t * (rnd(i, 10) - 0.5) * 2.5, air), 'YXZ');
    }
    // una carta cruza frente a cámara, legible
    const u = ramp(t, 91.3, 92.85, (x) => x), f = new THREE.Vector3(); camera.getWorldDirection(f);
    const right = new THREE.Vector3().crossVectors(f, camera.up).normalize(), up = new THREE.Vector3().crossVectors(right, f);
    const slow = Math.sin((u - 0.5) * Math.PI) * 0.5 + 0.5;
    hero.position.copy(camera.position).addScaledVector(f, 1.12).addScaledVector(up, lerp(0.56, -0.5, lerp(u, slow, -0.55))).addScaledVector(right, 0.1 + 0.02 * u);
    hero.quaternion.copy(camera.quaternion); hero.rotateZ(0.16 - u * 0.3); hero.rotateY(Math.sin(t * 2.2) * 0.25); hero.rotateX(Math.sin(t * 1.7) * 0.15);
  }};
};

// ---------- 2. la búsqueda: mapa, hilo rojo, calendario ----------
const search = () => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42, 0.5625, 0.05, 60);
  room(scene, '#6a6488', '#3a2416', 0.3);
  const wallT = paint(512, 512, (c) => {c.fillStyle = '#4e3a2c'; c.fillRect(0, 0, 512, 512); for (let x = 0; x < 512; x += 64) {c.fillStyle = '#443124'; c.fillRect(x, 0, 28, 512); c.fillStyle = '#6a5034'; c.fillRect(x + 32, 0, 3, 512);}});
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(7, 4.5), mat('#ffffff', 0.95, {map: wallT, normalMap: normalTex('cemento', 3, 1)})); wall.position.set(0, 1.8, -0.3); wall.receiveShadow = true; scene.add(wall);
  const MW = 2.1, MH = 1.45, MX = 0.12, MY = 1.55;
  const toPx = (x: number, y: number): [number, number] => [((x - MX) / MW + 0.5) * 1400, (0.5 - (y - MY) / MH) * 966];
  const mapT = paint(1400, 966, (c) => {
    c.fillStyle = '#9db6b8'; c.fillRect(0, 0, 1400, 966); c.strokeStyle = 'rgba(40,60,70,.25)'; c.lineWidth = 2; for (let x = 0; x < 1400; x += 100) {c.beginPath(); c.moveTo(x, 0); c.lineTo(x, 966); c.stroke();} for (let y = 0; y < 966; y += 100) {c.beginPath(); c.moveTo(0, y); c.lineTo(1400, y); c.stroke();}
    const land = (p: number[][], col: string, seed: number) => {c.beginPath(); p.forEach((a, i) => {const b = p[(i + 1) % p.length]; for (let k = 0; k < 10; k++) {const x = lerp(a[0], b[0], k / 10) + (rnd(i * 10 + k, seed) - 0.5) * 26, y = lerp(a[1], b[1], k / 10) + (rnd(i * 10 + k, seed + 1) - 0.5) * 26; if (!i && !k) c.moveTo(x, y); else c.lineTo(x, y);}}); c.closePath(); c.fillStyle = col; c.fill(); c.strokeStyle = '#6a5030'; c.lineWidth = 4; c.stroke();};
    land([[40, 180], [260, 110], [520, 190], [700, 130], [660, 330], [590, 430], [610, 600], [520, 540], [380, 640], [300, 560], [150, 540], [60, 380]], '#e2cf9c', 3);
    land([[940, 170], [1180, 90], [1390, 160], [1390, 560], [1220, 540], [1120, 660], [1040, 560], [930, 520], [1010, 380], [920, 300]], '#d9c48e', 9);
    land([[1070, 300], [1180, 280], [1210, 440], [1100, 480], [1060, 390]], '#c9a76c', 15);
    c.strokeStyle = 'rgba(110,80,40,.45)'; c.lineWidth = 2; for (let i = 0; i < 30; i++) {c.beginPath(); let x = 90 + rnd(i, 2) * 500, y = 200 + rnd(i, 4) * 340; c.moveTo(x, y); for (let k = 0; k < 4; k++) c.lineTo((x += rnd(i, k + 7) * 70 - 35), (y += rnd(i, k + 17) * 60 - 30)); c.stroke();}
    c.fillStyle = '#3c2a18'; c.font = '800 54px FrauncesV'; c.fillText('ESTADOS UNIDOS', 110, 350); c.fillText('ALEMANIA', 990, 250, 320); c.font = 'italic 40px FrauncesV'; c.fillText('Océano Atlántico', 660, 760); c.font = '30px FrauncesV';
    for (const [n, x, y] of [['Ohio', 440, 300], ['Nueva York', 520, 250], ['Texas', 300, 520], ['California', 90, 420], ['Baviera', 1105, 455]] as [string, number, number][]) c.fillText(n, x, y);
  });
  const map = new THREE.Mesh(new THREE.PlaneGeometry(MW, MH), mat('#ffffff', 0.85, {map: mapT})); map.position.set(MX, MY, -0.28); map.receiveShadow = true; scene.add(map);
  const frame = wood('#5a3418'); scene.add(box(MW + 0.1, 0.06, 0.05, frame, [MX, MY + MH / 2 + 0.02, -0.27]), box(MW + 0.1, 0.06, 0.05, frame, [MX, MY - MH / 2 - 0.02, -0.27]), box(0.06, MH, 0.05, frame, [MX - MW / 2 - 0.02, MY, -0.27]), box(0.06, MH, 0.05, frame, [MX + MW / 2 + 0.02, MY, -0.27]));
  // chinchetas e hilo rojo
  const PINS: [number, number][] = [[0.8, 1.35], [-0.12, 1.66], [-0.46, 1.3], [-0.68, 1.57], [-0.2, 1.93], [0.02, 1.34], [0.14, 1.77], [-0.34, 1.62], [0.24, 1.55]];
  const red = mat('#e0261c', 0.3, {emissive: '#7a0a04', emissiveIntensity: 0.9}), thread = mat('#c41e16', 0.7, {emissive: '#5a0804', emissiveIntensity: 0.9});
  const TP = [92.6, 92.86, 93.06, 93.24, 93.42, 93.6, 93.78, 93.96, 94.14];
  const pins = PINS.map(([x, y]) => {const g = new THREE.Group(), s = new THREE.Mesh(new THREE.SphereGeometry(0.028, 14, 10), red); s.position.z = 0.035; g.add(s, cyl(0.004, 0.004, 0.05, mat('#bbb', 0.3, {metalness: 0.8}), [0, 0, 0.012], [Math.PI / 2, 0, 0], 6)); g.position.set(x, y, -0.27); scene.add(g); return g;});
  const links = PINS.slice(1).map((p, i) => {const a = new THREE.Vector3(PINS[i][0], PINS[i][1], -0.235), b = new THREE.Vector3(p[0], p[1], -0.235), L = a.distanceTo(b), g = new THREE.CylinderGeometry(0.005, 0.005, 1, 6); g.translate(0, 0.5, 0); const m = new THREE.Mesh(g, thread); m.position.copy(a); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.sub(a).normalize()); m.castShadow = true; scene.add(m); return {m, L};});
  // fotos y recortes clavados
  for (let i = 0; i < 9; i++) {const t = paint(128, 160, (c) => {c.fillStyle = '#f2ead6'; c.fillRect(0, 0, 128, 160); if (i % 2) {c.fillStyle = '#8d7a5a'; c.fillRect(10, 10, 108, 108); c.fillStyle = '#2b1f10'; c.beginPath(); c.arc(64, 52, 22, 0, 7); c.fill(); c.fillRect(38, 76, 52, 42); c.font = '700 42px CaveatV'; c.fillText('?', 56, 150);} else {c.fillStyle = '#4a3a28'; c.fillRect(12, 14, 100, 14); for (let y = 42; y < 148; y += 13) c.fillRect(12, y, 60 + rnd(y, i) * 44, 5);}});
    const x = [-1.05, -0.8, -1.1, 1.3, 1.34, -0.55, 0.55, 0.9, 1.28][i], y = [2.45, 0.66, 1.0, 2.2, 0.85, 2.48, 0.62, 2.45, 1.52][i]; const p = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.25), mat('#ffffff', 0.8, {map: t})); p.position.set(x, y, -0.22); p.rotation.z = rnd(i, 5) * 0.4 - 0.2; p.castShadow = p.receiveShadow = true; scene.add(p);}
  // calendario
  const months = ['ENERO', 'FEBRERO', 'MARZO', 'ABRIL', 'MAYO', 'JUNIO', 'JULIO', 'AGOSTO', 'SEPT.', 'OCTUBRE', 'NOV.', 'DICIEMBRE'];
  const pages = months.map((m, i) => paint(256, 300, (c) => {c.fillStyle = '#f4eedc'; c.fillRect(0, 0, 256, 300); c.fillStyle = '#a8281e'; c.fillRect(0, 0, 256, 72); c.fillStyle = '#fff'; c.font = '800 40px FrauncesV'; c.textAlign = 'center'; c.fillText(m, 128, 50, 236); c.fillStyle = '#2a2018'; c.font = '24px FrauncesV'; for (let d = 0; d < 30; d++) c.fillText(String(d + 1), 30 + (d % 7) * 33, 118 + Math.floor(d / 7) * 40); c.strokeStyle = '#a8281e'; c.lineWidth = 4; for (let k = 0; k < 9 + i; k++) {const d = k % 30; c.beginPath(); c.moveTo(18 + (d % 7) * 33, 98 + Math.floor(d / 7) * 40); c.lineTo(42 + (d % 7) * 33, 122 + Math.floor(d / 7) * 40); c.stroke();}}));
  const cg = new THREE.PlaneGeometry(0.3, 0.35); cg.translate(0, -0.175, 0);
  const CX = 0.42, CY = 2.38;
  const cal = new THREE.Mesh(cg, mat('#ffffff', 0.85, {map: pages[0]})); cal.position.set(CX, CY, -0.2); scene.add(cal);
  const flying = Array.from({length: 14}, (_, i) => {const m = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.35), new THREE.MeshStandardMaterial({map: pages[i % 12], side: THREE.FrontSide, roughness: 0.85, emissive: '#ffffff', emissiveMap: pages[i % 12], emissiveIntensity: 0.12})); m.add(dorso(m.geometry, '#efe6d0')); scene.add(m); return m;});
  // mesa baja con lámpara y pilas de cartas devueltas en primer término
  const env = envelope(1); const em = mat('#ffffff', 0.85, {map: env});
  scene.add(box(1.2, 0.06, 0.5, wood('#6a3e20'), [0.85, 0.66, 0.1]), box(0.06, 0.66, 0.06, frame, [0.32, 0.33, 0.28]));
  for (let i = 0; i < 16; i++) {const p = new THREE.Mesh(new THREE.PlaneGeometry(0.21, 0.137), em); p.rotation.set(-Math.PI / 2, 0, rnd(i, 21) * 1.2 - 0.6); p.position.set(0.55 + (i % 3) * 0.2 + rnd(i, 22) * 0.05, 0.695 + i * 0.004, 0.1 + rnd(i, 23) * 0.1); scene.add(p);}
  const brass = mat('#c99a45', 0.3, {metalness: 0.85}); scene.add(cyl(0.08, 0.1, 0.03, brass, [1.2, 0.7, -0.05]), cyl(0.014, 0.014, 0.36, brass, [1.2, 0.88, -0.05]), cyl(0.07, 0.15, 0.14, mat('#b98a34', 0.35, {metalness: 0.7, emissive: '#c07818', emissiveIntensity: 0.9}), [1.2, 1.08, -0.05]));
  const key = spot(scene, [1.1, 2.7, 1.1], [-0.05, 1.4, -0.3], '#ffc98a', 16, 0.75, 0.8); key.shadow.bias = -0.0006;
  point(scene, [1.2, 1.0, 0.2], '#ffb45e', 1.2, 3); point(scene, [-1.4, 2.2, 0.8], '#7a98ff', 2.4, 5);
  const h = new Stick('abrigo', 1, {ppm: 650, box: [-0.75, -0.08, 0.95, 2.05], glow: 0.2}); h.rim = {color: '#ffcf80', side: 1, k: 0.9}; scene.add(h.mesh);
  const dust = new Puffs(scene, 80, {add: true});
  const look = {exposure: 1.05, sun: null, shafts: 0, shaftColor: '#ffc98a', bloom: 0.4, threshold: 1.05, ao: 1, aoRadius: 0.25, focus: 2.8, focusRange: 0.8, dof: 0.55, sat: 0.95, contrast: 1.12, shadows: '#22285a', highlights: '#ffd6a0', tint: 0.4, vignette: 0.66, flash: 0, fade: 0};
  return {scene, camera, look, update(t: number) {
    const k = ramp(t, CUT1, CUT2, (x) => x);
    camera.fov = 42; aim(camera, [lerp(0.55, -0.25, k), lerp(1.5, 1.62, k), lerp(3.45, 2.95, k)], [lerp(-0.14, -0.02, k), lerp(1.34, 1.42, k), -0.25], t, 0.009);
    look.focus = camera.position.distanceTo(new THREE.Vector3(0, 1.4, -0.1));
    // chinchetas + hilo
    let n = 0; TP.forEach((tp, i) => {if (t >= tp) n = i;});
    pins.forEach((p, i) => {const u = t - TP[i]; p.visible = u >= 0; p.scale.setScalar(1 + (u >= 0 ? Math.exp(-u * 14) * 1.6 : 0));});
    links.forEach((l, i) => {const q = ramp(t, TP[i] + 0.02, TP[i + 1], (x) => x); l.m.visible = q > 0; l.m.scale.set(1, l.L * q, 1);});
    // él sigue el hilo, clavando
    const next = Math.min(n + 1, PINS.length - 1), q = ramp(t, TP[n] + 0.04, TP[next] === TP[n] ? TP[n] + 0.2 : TP[next], (x) => x * x * (3 - 2 * x));
    const tx = lerp(PINS[n][0], PINS[next][0], q), ty = lerp(PINS[n][1], PINS[next][1], q);
    const hx = lerp(-0.36, -0.55, ramp(t, CUT1, 93.45)) + 0.28 * ramp(t, 93.45, 94.3);
    const moving = (t < 93.45) || (t > 93.45 && t < 94.3);
    const face = tx >= hx ? 1 : -1;
    const base = moving ? walk((hx + 0.55) * 1.6 + (t - CUT1) * 0.25, t) : stand(t, 1);
    const p: Pose = {...base, face, turn: 0.8, mood: t > 93.9 ? 'asombro' : 'serio', head: -0.06 - (ty - 1.5) * 0.3, look: [0.8, clamp((ty - 1.5) * 1.6, -1, 1)], hF: [clamp((tx - hx) * face - 0.03, 0.4, 0.56), clamp(ty, 0.95, 1.7)], hB: [-0.12, 0.86 + Math.sin(t * 7) * 0.03]};
    h.set(p, t).at(hx, 0, -0.08);
    // calendario que pierde hojas
    const idx = Math.floor(clamp((t - CUT1) / 0.11, 0, 40)); (cal.material as THREE.MeshStandardMaterial).map = pages[idx % 12];
    flying.forEach((m, i) => {const u = t - (CUT1 - 0.1 + i * 0.115); m.visible = u > 0; if (u <= 0) return; m.position.set(CX + u * (rnd(i, 31) * 0.75 - 0.28) + Math.sin(u * 7 + i) * 0.08, CY - 0.18 + u * (0.85 - rnd(i, 32) * 0.4) - u * u * 1.0, -0.14 + u * (0.3 + rnd(i, 33) * 0.55)); m.rotation.set(u * (2 + rnd(i, 34) * 4), u * (rnd(i, 35) - 0.5) * 7, u * (1.5 + rnd(i, 36) * 2));});
    for (let i = 0; i < 80; i++) dust.set(i, {p: [(rnd(i, 91) - 0.5) * 2.4 + noise1(t * 0.3, i) * 0.2, 0.7 + ((rnd(i, 92) * 2 + t * 0.03) % 2), -0.2 + rnd(i, 93) * 1.6], s: 0.006 + rnd(i, 94) * 0.01, a: 0.2 + 0.3 * Math.abs(noise1(t * 0.9, i)), c: '#ffdca0', e: 2});
  }};
};

// ---------- 3. la carta que no vuelve ----------
const found = () => {
  const scene = new THREE.Scene(), d = despacho(scene, {day: true}), camera = new THREE.PerspectiveCamera(36, 0.5625, 0.05, 60);
  const h = new Stick('abrigo', 1, {ppm: 1100, box: [-0.55, 0.3, 0.85, 1.75], glow: 0.2}); h.rim = {color: '#ffe0a0', side: 1, k: 1}; scene.add(h.mesh);
  const warm = point(scene, [0.45, 1.05, 0.35], '#ffc860', 0, 2.5), fill = point(scene, [-0.3, 1.6, 1.2], '#ffe4c0', 1.2, 4);
  const gt = paint(128, 128, (c) => {const g = c.createRadialGradient(64, 64, 2, 64, 64, 62); g.addColorStop(0, 'rgba(255,240,200,1)'); g.addColorStop(0.4, 'rgba(255,190,80,.35)'); g.addColorStop(1, 'rgba(255,170,40,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128);});
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({map: gt, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true})); glow.position.set(0.37, 1.05, -0.03); scene.add(glow);
  const motes = new Puffs(scene, 70, {add: true, order: 8});
  let openK = 0, outK = 0;
  const env: Draw = (c, j) => {
    const [x, y] = [j.hF[0] + 0.07, j.hF[1] + 0.105]; c.save(); c.translate(x, y); c.rotate(0.08); c.lineJoin = 'round'; c.strokeStyle = '#17120f'; c.lineWidth = 0.014;
    const poly = (p: number[][], f: string) => {c.beginPath(); p.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fillStyle = f; c.fill(); c.stroke();};
    const flap = lerp(-0.085, 0.115, openK);
    if (openK > 0.5) poly([[-0.15, 0.075], [0, 0.075 + flap], [0.15, 0.075]], '#e3d2a8');
    if (outK > 0) {const u = outK * 0.125; poly([[-0.12, -0.05 + u], [0.12, -0.05 + u], [0.12, 0.11 + u], [-0.12, 0.11 + u]], '#fffaf0'); c.strokeStyle = '#2b3c70'; c.lineWidth = 0.008; for (let i = 0; i < 4; i++) {c.beginPath(); c.moveTo(-0.095, 0.08 + u - i * 0.032); c.lineTo(0.09 - (i % 2) * 0.04, 0.08 + u - i * 0.032); c.stroke();} c.strokeStyle = '#17120f'; c.lineWidth = 0.014;}
    poly([[-0.15, -0.095], [0.15, -0.095], [0.15, 0.075], [-0.15, 0.075]], '#f2e6c4'); c.beginPath(); c.moveTo(-0.15, -0.095); c.lineTo(0, 0.0); c.lineTo(0.15, -0.095); c.stroke();
    if (openK <= 0.5) poly([[-0.15, 0.075], [0, 0.075 + flap], [0.15, 0.075]], '#e8d9b2');
    c.fillStyle = '#2c4c8a'; c.fillRect(0.075, 0.015, 0.05, 0.045); c.restore();
  };
  const look = {exposure: 1, sun: new THREE.Vector3(WIN.x, WIN.y + 0.15, WALL_Z), shafts: 0.4, shaftColor: '#ffd58a', bloom: 0.45, threshold: 1.05, ao: 1, aoRadius: 0.2, focus: 1.8, focusRange: 0.3, dof: 0.85, sat: 1.05, contrast: 1.08, shadows: '#3a3a5a', highlights: '#ffdca0', tint: 0.35, vignette: 0.6, flash: 0, fade: 0};
  return {scene, camera, look, update(t: number) {
    d.update(t, {steamOn: false}); d.lampS.intensity = 0.4;
    openK = ramp(t, 94.48, 94.72); outK = ramp(t, 94.7, 95.05, easeOut);
    const joy = ramp(t, 94.95, 95.25, easeOut);
    const a: Pose = {...sit(t, 0.48), lean: 0.2, head: 0.2, turn: 0.45, mood: 'triste', look: [0.4, -0.7], hF: [0.37, 0.93], hB: [0.3, 0.9], front: env};
    const b: Pose = {...a, lean: 0.07, head: 0.04, turn: 0.35, hF: [0.38, 0.98], hB: [0.46, 1.06], look: [0.45, -0.4]};
    const p = mix(a, b, ramp(t, 94.6, 95.0)); p.front = env;
    p.mood = t > 95.12 ? 'sonrisa' : t > 94.85 ? 'asombro' : t > 94.55 ? 'neutral' : 'triste'; p.lean -= joy * 0.04; p.head -= joy * 0.05;
    h.rim = {color: '#ffe0a0', side: 1, k: 1}; h.set(p, t).at(0, 0, 0);
    const k = ramp(t, CUT2, 95.9, easeOut);
    camera.fov = 36; aim(camera, [lerp(0.66, 0.48, k), lerp(1.38, 1.32, k), lerp(2.45, 2.1, k)], [lerp(0.19, 0.18, k), lerp(1.08, 1.13, k), 0], t, 0.005);
    look.focus = camera.position.distanceTo(new THREE.Vector3(0.15, 1.15, 0));
    warm.intensity = outK * 0.55 + joy * 0.25; fill.intensity = 0.6 + joy * 0.6; glow.scale.setScalar(0.2 + outK * 0.45 + joy * 0.1); glow.material.opacity = outK * 0.22;
    look.exposure = 0.85 + joy * 0.08; look.shafts = 0.2 + joy * 0.25; look.bloom = 0.32; look.flash = t > 95.12 ? Math.exp(-(t - 95.12) * 5) * 0.05 : 0;
    for (let i = 0; i < 70; i++) {const u = (rnd(i, 71) + (t - 94.7) * (0.3 + rnd(i, 72) * 0.35)) % 1; motes.set(i, {p: [0.38 + (rnd(i, 73) - 0.5) * (0.2 + u * 0.8), 0.98 + u * 0.75, 0.02 + rnd(i, 74) * 0.2], s: 0.007 + rnd(i, 75) * 0.012, a: outK * Math.sin(Math.PI * clamp(u)), c: '#ffd47a', e: 4});}
  }};
};

export const build = (): Built => {
  const a = returns(), b = search(), c = found();
  const out: Built = {scene: a.scene, camera: a.camera, look: a.look, update(t) {
    const s = t < CUT1 ? a : t < CUT2 ? b : c; out.scene = s.scene; out.camera = s.camera; out.look = s.look; s.camera.aspect = 810 / 1440; s.camera.updateProjectionMatrix(); s.update(t);
  }};
  return out;
};
