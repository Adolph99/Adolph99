// Despacho de Heinrich (casa de campo, años 60). Compartido por S02, S17, S19 y S20.
// Origen: pies de la silla en x=0; escritorio a la derecha (+x), tablero a y=0.76; pared del fondo en z=-1.45.
import * as THREE from 'three';
import {noise1, rnd} from '../engine';
import {Puffs, box, cyl, grimeTex, mat, normalTex, paint, plume, point, room, spot, wood} from '../kit';

export const DESK_Y = 0.76, WALL_Z = -1.45;
export const WIN = {x: 0.72, y: 1.66, w: 0.94, h: 1.2};

const G = (...m: THREE.Object3D[]) => {const g = new THREE.Group(); g.add(...m); return g;};
export const plane = (w: number, h: number, m: THREE.Material, p: [number, number, number], r: [number, number, number] = [0, 0, 0]) => {const x = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); x.position.set(...p); x.rotation.set(...r); x.receiveShadow = true; return x;};

/** Mapa de Normandía (mapa de pared). */
const normandy = () => paint(512, 420, (c, w, h) => {
  c.fillStyle = '#d8c69a'; c.fillRect(0, 0, w, h); c.fillStyle = '#8fa7ab'; c.beginPath(); c.moveTo(0, 0); c.lineTo(w, 0); c.lineTo(w, 150);
  for (let x = w; x >= 0; x -= 16) {const y = x > 190 ? 150 + Math.sin(x * 0.05) * 8 + rnd(x) * 7 : x > 90 ? 40 + (x - 90) * 1.1 + rnd(x) * 8 : 40 + rnd(x) * 9; c.lineTo(x, y);} c.closePath(); c.fill();
  c.strokeStyle = 'rgba(90,70,40,.55)'; c.lineWidth = 2; for (let i = 0; i < 16; i++) {c.beginPath(); c.moveTo(rnd(i) * w, 180 + rnd(i, 2) * 220); for (let k = 0; k < 6; k++) c.lineTo(rnd(i) * w + (k + 1) * 34 * (rnd(i, 3) - 0.5) * 3, 180 + rnd(i, 2) * 220 + k * 18 * (rnd(i, 4) - 0.3)); c.stroke();}
  c.strokeStyle = '#a5382a'; c.lineWidth = 4; c.setLineDash([12, 8]); c.beginPath(); c.moveTo(200, 138); c.lineTo(440, 148); c.stroke(); c.setLineDash([]);
  c.fillStyle = '#3c2a18'; c.font = 'italic 600 44px FrauncesV'; c.fillText('NORMANDIE', 150, 300); c.font = '600 27px FrauncesV'; c.fillText('Omaha', 250, 185); c.fillText('Caen', 390, 260); c.fillText('Colleville', 270, 222); c.font = 'italic 24px FrauncesV'; c.fillText('La Manche', 250, 70);
  c.fillStyle = '#a5382a'; c.beginPath(); c.arc(300, 150, 8, 0, 7); c.fill(); c.strokeStyle = '#6a4a26'; c.lineWidth = 12; c.strokeRect(6, 6, w - 12, h - 12);
});
/** Foto enmarcada: la granja. */
export const farmPhoto = () => paint(256, 320, (c, w, h) => {
  const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#e6d5ae'); g.addColorStop(1, '#8f7446'); c.fillStyle = g; c.fillRect(0, 0, w, h); c.fillStyle = '#5a4528'; c.fillRect(40, 130, 100, 70); c.beginPath(); c.moveTo(30, 132); c.lineTo(90, 84); c.lineTo(150, 132); c.fill(); c.strokeStyle = '#6d5430'; c.lineWidth = 3; for (let i = 0; i < 160; i++) {const x = rnd(i) * w, y = 210 + rnd(i, 2) * 90; c.beginPath(); c.moveTo(x, y + 18); c.lineTo(x + 3, y); c.stroke();}
  c.lineWidth = 7; c.lineCap = 'round'; c.strokeStyle = '#2b1f10'; for (const [x, s] of [[170, 1], [208, 0.8]] as const) {c.fillStyle = '#2b1f10'; c.beginPath(); c.arc(x, 165 + (1 - s) * 40, 14 * s, 0, 7); c.fill(); c.beginPath(); c.moveTo(x, 180 + (1 - s) * 40); c.lineTo(x, 225); c.lineTo(x - 12 * s, 260); c.moveTo(x, 225); c.lineTo(x + 12 * s, 260); c.stroke();}
});

export type Despacho = ReturnType<typeof despacho>;
export const despacho = (scene: THREE.Scene, {day = false, camera = undefined as THREE.Camera | undefined} = {}) => {
  void camera;
  const hemi = room(scene, day ? '#c8d8ee' : '#5468a0', day ? '#6a5138' : '#2a1c14', day ? 0.36 : 0.2);
  // ---- paredes, suelo ----
  const paper = paint(512, 512, (c) => {c.fillStyle = '#5d4a3a'; c.fillRect(0, 0, 512, 512); for (let x = 0; x < 512; x += 64) {c.fillStyle = '#52402f'; c.fillRect(x, 0, 26, 512); c.fillStyle = '#77603f'; c.fillRect(x + 30, 0, 3, 512); for (let y = 0; y < 512; y += 64) {c.beginPath(); c.ellipse(x + 47, y + (x % 128 ? 32 : 0), 5, 11, 0, 0, 7); c.fill();}}});
  paper.wrapS = paper.wrapT = THREE.RepeatWrapping; paper.repeat.set(3, 1.6);
  const wallM = mat('#ffffff', 0.95, {map: paper, normalMap: normalTex('cemento', 3, 1)});
  scene.add(plane(7, 4, wallM, [0, 2, WALL_Z]), plane(5, 4, wallM, [-2.15, 2, 1], [0, Math.PI / 2, 0]), plane(5, 4, wallM, [2.55, 2, 1], [0, -Math.PI / 2, 0]));
  const planks = paint(512, 512, (c) => {for (let i = 0; i < 8; i++) {c.fillStyle = `rgb(${105 + rnd(i) * 40},${70 + rnd(i) * 26},${44 + rnd(i) * 14})`; c.fillRect(i * 64, 0, 64, 512); c.fillStyle = 'rgba(30,16,8,.8)'; c.fillRect(i * 64, 0, 3, 512); c.fillRect(i * 64, rnd(i, 3) * 500, 64, 3); c.strokeStyle = 'rgba(40,20,8,.25)'; for (let k = 0; k < 9; k++) {c.beginPath(); c.moveTo(i * 64 + rnd(i, k) * 62, 0); c.bezierCurveTo(i * 64 + rnd(k, i) * 62, 170, i * 64 + rnd(k, i + 2) * 62, 340, i * 64 + rnd(k, i + 4) * 62, 512); c.stroke();}}});
  planks.wrapS = planks.wrapT = THREE.RepeatWrapping; planks.repeat.set(2, 2);
  scene.add(plane(7, 7, mat('#ffffff', 0.55, {map: planks}), [0, 0, 1.5], [-Math.PI / 2, 0, 0]));
  const dark = wood('#4a2c1a', 2), mid = wood('#6e4427'), brass = mat('#c99a45', 0.3, {metalness: 0.85});
  // zócalo y molduras
  scene.add(box(7, 0.09, 0.05, dark, [0, 0.92, WALL_Z + 0.03]), box(7, 0.14, 0.05, dark, [0, 0.07, WALL_Z + 0.03]), box(7, 0.08, 0.06, dark, [0, 2.78, WALL_Z + 0.03]));
  for (let x = -2.1; x < 2.5; x += 0.42) scene.add(box(0.3, 0.66, 0.025, dark, [x, 0.5, WALL_Z + 0.015]));
  // alfombra
  const rugT = paint(512, 384, (c) => {c.fillStyle = '#6d2a22'; c.fillRect(0, 0, 512, 384); for (const [m, col, lw] of [[14, '#d4ab62', 8], [34, '#2d3f4f', 16], [56, '#d4ab62', 4]] as [number, string, number][]) {c.strokeStyle = col; c.lineWidth = lw; c.strokeRect(m, m, 512 - 2 * m, 384 - 2 * m);} c.fillStyle = '#c4954f'; for (let i = 0; i < 9; i++) for (let j = 0; j < 6; j++) {c.save(); c.translate(90 + i * 42, 90 + j * 42); c.rotate(Math.PI / 4); c.fillStyle = (i + j) % 2 ? '#2d3f4f' : '#c4954f'; c.fillRect(-8, -8, 16, 16); c.restore();} c.beginPath(); c.ellipse(256, 192, 80, 56, 0, 0, 7); c.fillStyle = '#8b3a2c'; c.fill(); c.strokeStyle = '#d4ab62'; c.lineWidth = 6; c.stroke();});
  scene.add(plane(3.2, 2.3, mat('#ffffff', 1, {map: rugT, normalMap: normalTex('tela', 6, 3)}), [0.3, 0.006, -0.1], [-Math.PI / 2, 0, 0]));
  // ---- estantería llena ----
  const shelf = G(box(1.34, 2.5, 0.04, dark, [0, 1.25, -0.16]), box(0.07, 2.5, 0.36, mid, [-0.65, 1.25, 0]), box(0.07, 2.5, 0.36, mid, [0.65, 1.25, 0]), box(1.44, 0.09, 0.42, mid, [0, 2.53, 0]));
  const rows = [0.16, 0.6, 1.04, 1.48, 1.92]; for (const y of [...rows, 2.38]) shelf.add(box(1.3, 0.035, 0.34, mid, [0, y - 0.03, 0]));
  const BOOKS = 200, books = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), mat('#ffffff', 0.7), BOOKS), bands = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), mat('#d7b267', 0.4, {metalness: 0.6}), BOOKS), o = new THREE.Object3D(), col = new THREE.Color();
  const pal = ['#7d2a22', '#24475a', '#3f5a34', '#8a6a2c', '#4a2c48', '#b59a6a', '#5a3420', '#1f2e3c'];
  let k = 0; for (let r = 0; r < rows.length; r++) {let x = -0.6; for (let i = 0; k < BOOKS && x < 0.55; i++) {const w = 0.034 + rnd(i, r) * 0.038, h = 0.26 + rnd(i, r + 9) * 0.11; const lean = x > 0.42 ? -0.2 : 0; o.position.set(x + w / 2, rows[r] + h / 2, 0.01 + rnd(i, r + 3) * 0.04); o.rotation.set(0, 0, lean); o.scale.set(w * 0.9, h, 0.24); o.updateMatrix(); books.setMatrixAt(k, o.matrix); books.setColorAt(k, col.set(pal[Math.floor(rnd(i, r + 5) * pal.length)])); o.position.y = rows[r] + h * 0.74; o.position.z += 0.003; o.scale.set(w * 0.92, 0.016, 0.242); o.updateMatrix(); bands.setMatrixAt(k, o.matrix); k++; x += w + (rnd(i, r + 7) > 0.93 ? 0.09 : 0.002);}}
  books.count = bands.count = k; books.castShadow = books.receiveShadow = true; books.frustumCulled = bands.frustumCulled = false; shelf.add(books, bands); shelf.position.set(-1.38, 0, WALL_Z + 0.2); scene.add(shelf);
  // ---- chimenea con brasas ----
  const stone = mat('#8a7a68', 0.95, {map: grimeTex('cemento', 1, 0.45), normalMap: normalTex('cemento', 1, 4)});
  const fire = G(box(0.17, 0.8, 0.25, stone, [-0.38, 0.4, 0]), box(0.17, 0.8, 0.25, stone, [0.38, 0.4, 0]), box(1.05, 0.14, 0.32, stone, [0, 0.87, 0.02]), box(0.62, 0.74, 0.02, mat('#0d0806', 1), [0, 0.37, -0.11]));
  const ember = mat('#2a0d04', 1, {emissive: '#ff6a1e', emissiveIntensity: 2.2}); for (let i = 0; i < 16; i++) fire.add(box(0.08, 0.04, 0.06, ember, [-0.22 + rnd(i) * 0.44, 0.04 + rnd(i, 2) * 0.05, rnd(i, 3) * 0.08 - 0.04], [rnd(i, 4), rnd(i, 5), rnd(i, 6)]));
  fire.add(cyl(0.05, 0.05, 0.46, dark, [0, 0.11, 0], [0, 0.3, Math.PI / 2], 8), cyl(0.04, 0.04, 0.4, dark, [0.02, 0.17, 0.01], [0, -0.4, Math.PI / 2], 8));
  fire.position.set(-0.3, 0, WALL_Z + 0.14); scene.add(fire);
  const flames = new Puffs(scene, 26, {add: true});
  const fireL = point(scene, [-0.3, 0.3, WALL_Z + 0.5], '#ff7a2c', 1.5, 3.5);
  // jarrones/adornos sobre la repisa
  scene.add(cyl(0.05, 0.07, 0.18, mat('#38545a', 0.35), [-0.62, 1.03, WALL_Z + 0.16]), cyl(0.028, 0.028, 0.14, brass, [0.0, 1.01, WALL_Z + 0.16]));
  // ---- mapa y reloj ----
  scene.add(plane(0.66, 0.54, mat('#ffffff', 0.8, {map: normandy()}), [-0.3, 1.45, WALL_Z + 0.02]));
  const face = paint(256, 256, (c) => {c.fillStyle = '#f1e6c8'; c.beginPath(); c.arc(128, 128, 124, 0, 7); c.fill(); c.fillStyle = '#2b1c10'; for (let i = 0; i < 12; i++) {c.save(); c.translate(128, 128); c.rotate((i * Math.PI) / 6); c.fillRect(-4, -112, 8, i % 3 ? 14 : 28); c.restore();} c.strokeStyle = '#2b1c10'; c.lineCap = 'round'; c.lineWidth = 11; c.beginPath(); c.moveTo(128, 128); c.lineTo(80, 100); c.stroke(); c.lineWidth = 7; c.beginPath(); c.moveTo(128, 128); c.lineTo(150, 40); c.stroke();});
  const clockFace = new THREE.Mesh(new THREE.CircleGeometry(0.11, 24), mat('#ffffff', 0.5, {map: face})); clockFace.position.set(0, 0.2, 0.066);
  const pend = G(box(0.012, 0.3, 0.008, brass, [0, -0.15, 0]), cyl(0.045, 0.045, 0.012, brass, [0, -0.31, 0], [Math.PI / 2, 0, 0])); pend.position.set(0, 0.05, 0.07);
  const clock = G(box(0.3, 0.72, 0.11, mid, [0, 0, 0]), box(0.36, 0.05, 0.14, dark, [0, 0.38, 0]), box(0.36, 0.05, 0.14, dark, [0, -0.38, 0]), box(0.2, 0.34, 0.005, mat('#140c07', 0.4), [0, -0.14, 0.057]), clockFace, pend); clock.position.set(-0.2, 2.24, WALL_Z + 0.07); scene.add(clock);
  // ---- ventana ----
  const skyT = paint(512, 640, (c, w, h) => {
    const g = c.createLinearGradient(0, 0, 0, h); if (day) {g.addColorStop(0, '#9cc4ea'); g.addColorStop(0.7, '#f3ead0'); g.addColorStop(1, '#e9d5a0');} else {g.addColorStop(0, '#0a1430'); g.addColorStop(0.65, '#2b4068'); g.addColorStop(1, '#3c5070');} c.fillStyle = g; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) {const x = rnd(i, 11) * w, y = rnd(i, 12) * h * 0.55, r = 40 + rnd(i, 13) * 80; const q = c.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, day ? 'rgba(255,255,255,.55)' : 'rgba(90,110,155,.35)'); q.addColorStop(1, 'rgba(120,140,180,0)'); c.fillStyle = q; c.fillRect(x - r, y - r, r * 2, r * 2);}
    if (!day) {const q = c.createRadialGradient(370, 130, 8, 370, 130, 120); q.addColorStop(0, '#fff'); q.addColorStop(0.22, '#e8efff'); q.addColorStop(0.3, 'rgba(160,185,240,.4)'); q.addColorStop(1, 'rgba(120,150,220,0)'); c.fillStyle = q; c.fillRect(240, 0, 272, 260);}
    c.fillStyle = day ? '#a7ad73' : '#0b1322'; c.beginPath(); c.moveTo(0, h); c.lineTo(0, 470); c.quadraticCurveTo(160, 420, 300, 485); c.quadraticCurveTo(420, 525, w, 460); c.lineTo(w, h); c.fill();
    c.fillStyle = day ? '#c9a34e' : '#070d18'; c.beginPath(); c.moveTo(0, h); c.lineTo(0, 545); c.quadraticCurveTo(250, 500, w, 560); c.lineTo(w, h); c.fill();
    const tr = day ? '#5d7438' : '#050a14'; c.fillStyle = tr; c.fillRect(92, 380, 16, 190); for (let i = 0; i < 22; i++) {c.beginPath(); c.arc(100 + (rnd(i, 21) - 0.5) * 130, 360 + (rnd(i, 22) - 0.5) * 130, 24 + rnd(i, 23) * 24, 0, 7); c.fill();}
    c.fillStyle = day ? '#8c4a32' : '#0a101c'; c.fillRect(350, 468, 74, 46); c.beginPath(); c.moveTo(340, 470); c.lineTo(387, 430); c.lineTo(434, 470); c.fill(); c.fillStyle = day ? '#e8d9b0' : '#ffbe62'; c.fillRect(366, 482, 12, 14); c.fillRect(398, 482, 12, 14);
  });
  const skyM = new THREE.MeshBasicMaterial({map: skyT, fog: false});
  const win = G(plane(WIN.w, WIN.h, skyM, [0, 0, 0.012]));
  const rainT = paint(256, 512, (c) => {c.fillStyle = '#000'; c.fillRect(0, 0, 256, 512); c.lineCap = 'round'; for (let i = 0; i < 90; i++) {const x = rnd(i, 31) * 256, y = rnd(i, 32) * 512, l = 18 + rnd(i, 33) * 40; c.strokeStyle = `rgba(255,255,255,${0.25 + rnd(i, 34) * 0.55})`; c.lineWidth = 1.2; for (const dy of [0, -512]) {c.beginPath(); c.moveTo(x, y + dy); c.lineTo(x - l * 0.14, y + dy + l); c.stroke();}}});
  rainT.colorSpace = THREE.NoColorSpace; rainT.wrapS = rainT.wrapT = THREE.RepeatWrapping;
  const rainM = new THREE.MeshBasicMaterial({color: '#b9ccf0', alphaMap: rainT, transparent: true, depthWrite: false, opacity: day ? 0 : 0.7, fog: false});
  const rain = plane(WIN.w, WIN.h, rainM, [0, 0, 0.022]); win.add(rain);
  const frame = wood('#b7a58a');
  for (const x of [-WIN.w / 2, 0, WIN.w / 2]) win.add(box(x ? 0.07 : 0.035, WIN.h + 0.07, 0.07, frame, [x, 0, 0.05]));
  for (const y of [-WIN.h / 2, WIN.h * 0.14, WIN.h / 2]) win.add(box(WIN.w + 0.07, y === WIN.h * 0.14 ? 0.03 : 0.07, 0.07, frame, [0, y, 0.05]));
  win.add(box(WIN.w + 0.2, 0.06, 0.18, frame, [0, -WIN.h / 2 - 0.05, 0.09]));
  win.position.set(WIN.x, WIN.y, WALL_Z); scene.add(win);
  const curt = mat('#7c2f24', 0.95, {normalMap: normalTex('tela', 4, 3)});
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) scene.add(cyl(0.028, 0.05 + 0.008 * (i % 2), WIN.h + 0.36, curt, [WIN.x + s * (WIN.w / 2 + 0.06 + i * 0.05), WIN.y - 0.07, WALL_Z + 0.09 + (i % 2) * 0.025], [0, 0, 0], 10));
  scene.add(cyl(0.015, 0.015, WIN.w + 0.66, brass, [WIN.x, WIN.y + WIN.h / 2 + 0.13, WALL_Z + 0.12], [0, 0, Math.PI / 2], 8));
  const moon = point(scene, [WIN.x + 0.1, WIN.y + 0.2, WALL_Z + 0.35], day ? '#fff2d0' : '#6f93e0', day ? 2.2 : 1.1, 4);
  // cuadros pequeños junto a la ventana (pared derecha)
  for (const [x, y, s] of [[1.7, 1.75, 1], [1.95, 1.38, 0.8]] as const) scene.add(box(0.26 * s, 0.32 * s, 0.03, dark, [x, y, WALL_Z + 0.02]), plane(0.21 * s, 0.27 * s, mat('#ffffff', 0.7, {map: farmPhoto()}), [x, y, WALL_Z + 0.04]));

  // ---- escritorio ----
  const desk = new THREE.Group(); scene.add(desk);
  const top = wood('#7a4a28'); top.roughness = 0.42;
  desk.add(box(1.3, 0.055, 0.68, top, [0.92, DESK_Y - 0.028, -0.02]), box(1.22, 0.12, 0.05, mid, [0.92, DESK_Y - 0.11, 0.27]), box(0.4, 0.66, 0.55, mid, [1.34, 0.35, -0.02]));
  for (let i = 0; i < 3; i++) desk.add(box(0.34, 0.17, 0.02, dark, [1.34, 0.56 - i * 0.2, 0.265]), box(0.09, 0.022, 0.02, brass, [1.34, 0.56 - i * 0.2, 0.285]));
  for (const z of [-0.3, 0.26]) desk.add(cyl(0.035, 0.025, 0.7, mid, [0.34, 0.35, z]));
  // lámpara de latón
  const inner = mat('#fff2cc', 0.5, {emissive: '#ffcf7a', emissiveIntensity: day ? 0.2 : 2.4, side: THREE.BackSide});
  const shadeG = new THREE.CylinderGeometry(0.075, 0.17, 0.16, 24, 1, true);
  const shadeO = new THREE.Mesh(shadeG, mat('#b98a34', 0.32, {metalness: 0.75, emissive: '#6a3c08', emissiveIntensity: day ? 0.05 : 0.5})), shadeI = new THREE.Mesh(shadeG, inner);
  const shade = G(shadeO, shadeI, cyl(0.078, 0.078, 0.02, brass, [0, 0.09, 0])); shade.position.set(0, 0.42, 0);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.038, 12, 8), mat('#fff', 1, {emissive: '#ffdf9a', emissiveIntensity: day ? 0.2 : 6})); bulb.position.set(0, 0.37, 0);
  const lamp = G(cyl(0.1, 0.12, 0.03, brass, [0, 0.015, 0]), cyl(0.014, 0.018, 0.42, brass, [0, 0.23, 0]), shade, bulb); lamp.position.set(0.94, DESK_Y, -0.19); desk.add(lamp);
  const lampL = point(scene, [0.92, DESK_Y + 0.36, -0.17], '#ffb864', day ? 0.15 : 1.25, 5);
  const lampS = spot(scene, [0.92, DESK_Y + 0.62, -0.06], [0.45, DESK_Y - 0.2, 0.12], '#ffc47a', day ? 0.3 : 3.4, 1.15, 0.8);
  lampS.shadow.bias = -0.0008;
  // papeles, libros, tintero, foto, taza
  const sheet = mat('#efe5ca', 0.9);
  for (let i = 0; i < 7; i++) desk.add(box(0.2, 0.004, 0.27, sheet, [0.9 + rnd(i, 41) * 0.14, DESK_Y + 0.004 + i * 0.0042, 0.1 + rnd(i, 42) * 0.05], [0, rnd(i, 43) * 0.7 - 0.35, 0]));
  for (let i = 0; i < 4; i++) desk.add(box(0.27 - i * 0.02, 0.045, 0.19, mat(pal[(i * 3 + 1) % 8], 0.6), [1.34, DESK_Y + 0.025 + i * 0.047, -0.15], [0, rnd(i, 44) * 0.4 - 0.2, 0]), box(0.265 - i * 0.02, 0.033, 0.186, sheet, [1.345, DESK_Y + 0.025 + i * 0.047, -0.146], [0, rnd(i, 44) * 0.4 - 0.2, 0]));
  desk.add(cyl(0.035, 0.045, 0.06, mat('#141a30', 0.15, {metalness: 0.3}), [0.73, DESK_Y + 0.03, -0.17]), cyl(0.018, 0.018, 0.02, brass, [0.73, DESK_Y + 0.07, -0.17]), cyl(0.004, 0.004, 0.2, dark, [0.75, DESK_Y + 0.12, -0.17], [0, 0, -0.35], 6));
  const photo = G(box(0.17, 0.21, 0.018, brass, [0, 0.105, 0]), plane(0.14, 0.18, mat('#ffffff', 0.6, {map: farmPhoto(), emissive: '#2a2015', emissiveIntensity: 0.4}), [0, 0.105, 0.011])); photo.position.set(1.17, DESK_Y, -0.22); photo.rotation.set(-0.12, -0.3, 0); desk.add(photo);
  const china = mat('#d8d2c4', 0.3), cup = G(cyl(0.048, 0.04, 0.09, china, [0, 0.045, 0]), cyl(0.082, 0.07, 0.012, china, [0, 0.006, 0]), new THREE.Mesh(new THREE.TorusGeometry(0.028, 0.008, 8, 16), china), cyl(0.043, 0.043, 0.004, mat('#2a1408', 0.2), [0, 0.089, 0])); cup.children[2].position.set(0.055, 0.047, 0); cup.position.set(0.72, DESK_Y, 0.16); desk.add(cup);
  const steam = new Puffs(scene, 16, {light: '#e8dccb', shade: '#8a7a6a', order: 6});
  // silla
  const chair = G(box(0.44, 0.05, 0.42, mid, [-0.06, 0.46, -0.06]), box(0.46, 0.05, 0.38, curt, [-0.06, 0.495, -0.06]));
  for (const [x, z] of [[-0.25, -0.24], [0.14, -0.24], [-0.25, 0.14], [0.14, 0.14]] as const) chair.add(cyl(0.024, 0.02, 0.46, dark, [x, 0.23, z]));
  for (const z of [-0.24, 0.1]) chair.add(cyl(0.024, 0.026, 0.72, dark, [-0.29, 0.84, z]));
  chair.add(box(0.05, 0.12, 0.4, mid, [-0.3, 1.13, -0.07]), box(0.035, 0.07, 0.38, mid, [-0.29, 0.88, -0.07])); scene.add(chair);
  // motas de polvo
  const dust = new Puffs(scene, 70, {add: true, order: 7});

  const update = (t: number, {flash = 0, steamOn = true} = {}) => {
    pend.rotation.z = Math.sin(t * Math.PI) * 0.22; rainT.offset.y = t * 1.7;
    const fl = 0.8 + noise1(t * 7, 5) * 0.25; fireL.intensity = (day ? 0.5 : 1.6) * fl; ember.emissiveIntensity = 1.8 + noise1(t * 5, 8) * 0.8;
    for (let i = 0; i < 26; i++) {const u = (((t * (0.9 + rnd(i, 51) * 0.6) + rnd(i, 52)) % 1) + 1) % 1; flames.set(i, {p: [-0.3 + (rnd(i, 53) - 0.5) * 0.34 * (1 - u * 0.6) + noise1(t * 3, i) * 0.02, 0.07 + u * (0.2 + rnd(i, 54) * 0.2), WALL_Z + 0.17 + rnd(i, 55) * 0.05], s: 0.16 * (1 - u) + 0.03, a: 0.55 * Math.sin(Math.PI * Math.min(1, u * 1.1)), c: u < 0.35 ? '#ffc25a' : '#ff5a1e', e: 1.2, sy: 1.6});}
    const b = day ? 1.25 : 1; skyM.color.setScalar(b + flash * 5); rainM.opacity = day ? 0 : 0.6 + flash * 0.4; moon.intensity = (day ? 2.2 : 1.1) + flash * 9;
    if (steamOn) plume(steam, t, 0, 16, [desk.position.x + 0.72, DESK_Y + 0.1, 0.16 + desk.position.z], {h: 0.34, size: 0.055, color: '#d8cdbd', a: 0.22, wind: 0.35, speed: 0.22}); else for (let i = 0; i < 16; i++) steam.hide(i);
    for (let i = 0; i < 70; i++) {const d = day ? 1 : 0.5; dust.set(i, {p: [-0.2 + rnd(i, 61) * 1.7 + noise1(t * 0.25, i) * 0.12, 0.7 + ((rnd(i, 62) * 1.6 + t * 0.018 * (rnd(i, 63) - 0.3)) % 1.6), WALL_Z + 0.25 + rnd(i, 64) * 1.5 + noise1(t * 0.2, i + 7) * 0.1], s: 0.006 + rnd(i, 65) * 0.01, a: (0.25 + 0.35 * Math.abs(noise1(t * 0.8, i))) * d, c: '#ffdca0', e: day ? 2 : 1});}
  };
  return {update, desk, chair, lamp, lampL, lampS, hemi, moon, fireL, skyM, win};
};
