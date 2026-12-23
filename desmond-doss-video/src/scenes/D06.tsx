// 17.95–21.75 · «Intentaron echarlo. Hasta su propio capitán pidió que se lo llevaran.» El sello cae sobre su expediente; en la oficina, el capitán lo señala.
import * as THREE from 'three';
import {Built, aim, clamp, easeIn, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, box, cyl, grimeTex, mat, normalTex, paint, point, room, spot, sun, wood} from '../kit';
import {Pose, Stick, front, stand} from '../stick';
import {fill, ln, motes} from './_lib';

const G = (...m: THREE.Object3D[]) => {const g = new THREE.Group(); g.add(...m); return g;};
export const build = (): Built => {
  // ================= plano 1: el expediente =================
  const desk = new THREE.Scene(), cam1 = new THREE.PerspectiveCamera(36, 0.5625, 0.05, 20);
  room(desk, '#b8b0b4', '#5a3418', 0.45);
  const plank = wood('#6a3f22', 2); plank.roughness = 0.45;
  desk.add(box(2.4, 0.08, 2.4, plank, [0, -0.04, 0]));
  const paper = paint(768, 1024, (c, W, H) => {
    c.fillStyle = '#efe4c6'; c.fillRect(0, 0, W, H); for (let i = 0; i < 2500; i++) {c.fillStyle = `rgba(120,90,50,${rnd(i) * 0.12})`; c.fillRect(rnd(i, 1) * W, rnd(i, 2) * H, 2, 2);}
    c.strokeStyle = '#3a342a'; c.lineWidth = 3; c.strokeRect(40, 40, W - 80, H - 80); c.strokeRect(52, 52, W - 104, 110);
    const scribble = (x: number, y: number, w: number, s: number, lw = 5) => {c.lineWidth = lw; c.strokeStyle = '#4a4236'; let px = x; while (px < x + w) {const seg = 18 + rnd(px + y, s) * 55; c.beginPath(); c.moveTo(px, y); for (let q = 0; q < seg; q += 7) c.lineTo(px + q, y + Math.sin(q * 0.7 + s) * 3.5 + (rnd(q + px, y) - 0.5) * 4); c.stroke(); px += seg + 14;}};
    scribble(150, 92, 460, 1, 11); scribble(230, 135, 300, 2); for (let i = 0; i < 17; i++) {if (i % 4 === 0) {c.fillStyle = 'rgba(80,70,55,.5)'; c.fillRect(80, 196 + i * 44, 130, 2);} scribble(84, 215 + i * 44, i % 5 === 4 ? 300 : 590, i + 3);}
    c.lineWidth = 3; for (let i = 0; i < 4; i++) {c.strokeRect(90, 965 - 190 + i * 46, 26, 26);} c.lineWidth = 4; c.strokeStyle = '#1c2a55'; c.beginPath(); c.moveTo(440, 930); for (let q = 0; q < 220; q += 6) c.lineTo(440 + q, 930 + Math.sin(q * 0.11) * 18 * Math.sin(q * 0.031) - q * 0.05); c.stroke();
  });
  const sheet = (w: number, h: number, m: THREE.Material, p: [number, number, number], rz: number) => {const x = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); x.rotation.set(-Math.PI / 2, 0, rz); x.position.set(...p); x.receiveShadow = true; desk.add(x);};
  const folder = mat('#b89458', 0.85, {map: grimeTex('tela', 1, 0.75)});
  desk.add(box(0.74, 0.008, 0.9, folder, [-0.03, 0.004, 0.0], [0, 0.07, 0]), box(0.2, 0.008, 0.06, folder, [0.1, 0.004, -0.47], [0, 0.07, 0]));
  sheet(0.62, 0.82, mat('#d8cdb0', 0.9), [0.05, 0.01, 0.0], -0.08); sheet(0.62, 0.826, mat('#ffffff', 0.85, {map: paper}), [-0.01, 0.014, 0.01], 0.04);
  // foto sujeta con clip: él, de frente
  const photo = paint(200, 250, (c, w, h) => {c.fillStyle = '#e8ddc2'; c.fillRect(0, 0, w, h); c.fillStyle = '#8d8266'; c.fillRect(14, 14, w - 28, h - 50); c.fillStyle = '#5c5238'; c.beginPath(); c.moveTo(40, 214); c.quadraticCurveTo(50, 140, 100, 138); c.quadraticCurveTo(150, 140, 160, 214); c.fill(); c.fillStyle = '#e9dcc0'; c.beginPath(); c.arc(100, 100, 44, 0, 7); c.fill(); c.fillStyle = '#3a2a18'; c.beginPath(); c.arc(100, 90, 46, Math.PI, 0); c.quadraticCurveTo(100, 62, 54, 90); c.fill(); for (const s of [-1, 1]) {c.beginPath(); c.arc(100 + s * 15, 100, 4.5, 0, 7); c.fill();} c.fillRect(90, 121, 20, 3);});
  const pm = new THREE.Mesh(new THREE.PlaneGeometry(0.17, 0.212), mat('#ffffff', 0.5, {map: photo})); pm.rotation.set(-Math.PI / 2, 0, 0.13); pm.position.set(-0.235, 0.019, -0.27); desk.add(pm, box(0.02, 0.006, 0.07, mat('#c8ccd0', 0.25, {metalness: 0.9}), [-0.23, 0.024, -0.37], [0, 0.13, 0]));
  // sello, tampón, pluma, gafas, taza
  const inkTex = paint(512, 256, (c) => {c.strokeStyle = '#b0231c'; c.lineWidth = 16; c.strokeRect(14, 14, 484, 228); c.lineWidth = 5; c.strokeRect(38, 38, 436, 180); c.fillStyle = '#b0231c'; c.font = '900 112px FrauncesV, serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('BAJA', 256, 134); c.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 1400; i++) {c.fillStyle = `rgba(0,0,0,${rnd(i) * 0.8})`; c.beginPath(); c.arc(rnd(i, 1) * 512, rnd(i, 2) * 256, rnd(i, 3) * 3.2, 0, 7); c.fill();}});
  const ink = new THREE.Mesh(new THREE.PlaneGeometry(0.36, 0.18), mat('#ffffff', 0.7, {map: inkTex, transparent: true, depthWrite: false})); ink.rotation.set(-Math.PI / 2, 0, 0.2); ink.position.set(0.02, 0.018, 0.08); desk.add(ink);
  const hw = wood('#8a4a24', 1); hw.roughness = 0.32; const brass = mat('#c99a45', 0.3, {metalness: 0.85}), black = mat('#1a1614', 0.5);
  const stamp = G(box(0.37, 0.035, 0.19, mat('#8a1c16', 0.6), [0, 0.018, 0]), box(0.39, 0.07, 0.21, hw, [0, 0.07, 0]), cyl(0.05, 0.06, 0.03, brass, [0, 0.12, 0]), cyl(0.03, 0.04, 0.12, hw, [0, 0.19, 0]), (() => {const s = new THREE.Mesh(new THREE.SphereGeometry(0.065, 20, 14), hw); s.position.y = 0.29; s.scale.y = 0.9; s.castShadow = true; return s;})());
  stamp.rotation.y = 0.2; desk.add(stamp);
  desk.add(box(0.24, 0.035, 0.16, black, [0.48, 0.018, -0.3], [0, -0.3, 0]), box(0.2, 0.01, 0.12, mat('#8a1c16', 0.9), [0.48, 0.04, -0.3], [0, -0.3, 0]), cyl(0.012, 0.012, 0.3, black, [0.43, 0.02, 0.2], [Math.PI / 2, 0, -0.35]), cyl(0.013, 0.004, 0.05, brass, [0.375, 0.02, 0.355], [Math.PI / 2, 0, -0.35]));
  desk.add(cyl(0.085, 0.075, 0.17, mat('#d8d2c2', 0.25), [-0.5, 0.085, -0.45], [0, 0, 0], 24), cyl(0.07, 0.07, 0.004, mat('#2a1608', 0.15), [-0.5, 0.168, -0.45], [0, 0, 0], 24), box(0.3, 0.05, 0.4, mat('#5a6a48', 0.8), [0.55, 0.025, -0.65], [0, 0.4, 0]), box(0.28, 0.04, 0.38, mat('#7a3a2a', 0.8), [0.56, 0.07, -0.66], [0, 0.25, 0]));
  const lamp = spot(desk, [-0.9, 1.5, 0.3], [0, 0, 0], '#ffd090', 9, 0.6, 0.8); void lamp; fill(desk, [1.5, 1, -0.5], '#7090ff', 0.4); fill(desk, [0.4, 1.2, 1.5], '#ffc890', 0.55);
  // franjas de persiana sobre la mesa
  for (let i = 0; i < 7; i++) desk.add(box(2.6, 0.012, 0.075, black, [-0.62, 1.05, -0.8 + i * 0.22], [0, 0.35, 0]));
  const puff = new Puffs(desk, 30, {light: '#ffe8c0', shade: '#8a6a50'}), dm = new Puffs(desk, 30, {add: true});

  // ================= plano 2: la oficina =================
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 80);
  room(scene, '#8894b8', '#4a3220', 0.3);
  const WZ = -1.6, win = {x: 0.3, y: 1.52, w: 1.0, h: 1.25};
  const wallT = paint(512, 512, (c) => {c.fillStyle = '#6d7a62'; c.fillRect(0, 0, 512, 512); for (let x = 0; x < 512; x += 32) {c.fillStyle = 'rgba(20,30,15,.14)'; c.fillRect(x, 0, 3, 512);} for (let i = 0; i < 900; i++) {c.fillStyle = `rgba(${rnd(i) > 0.5 ? '255,250,220' : '20,20,10'},.05)`; c.fillRect(rnd(i, 1) * 512, rnd(i, 2) * 512, 9, 9);}}); wallT.wrapS = wallT.wrapT = THREE.RepeatWrapping; wallT.repeat.set(1.5, 1.5);
  const wm = mat('#ffffff', 0.95, {map: wallT, normalMap: normalTex('cemento', 2, 1)});
  const wallPiece = (x0: number, x1: number, y0: number, y1: number) => scene.add(box(x1 - x0, y1 - y0, 0.1, wm, [(x0 + x1) / 2, (y0 + y1) / 2, WZ - 0.05]));
  wallPiece(-3, win.x - win.w / 2, 0, 3.4); wallPiece(win.x + win.w / 2, 3, 0, 3.4); wallPiece(win.x - win.w / 2, win.x + win.w / 2, 0, win.y - win.h / 2); wallPiece(win.x - win.w / 2, win.x + win.w / 2, win.y + win.h / 2, 3.4);
  const floorT = wood('#5a3a22', 4); floorT.roughness = 0.5; scene.add(box(6, 0.1, 5, floorT, [0, -0.05, 0.6]));
  const dark = wood('#4a2c1a', 2), mid = wood('#6e4427');
  for (const s of [-1, 1]) scene.add(box(0.08, win.h + 0.14, 0.14, dark, [win.x + s * (win.w / 2 + 0.03), win.y, WZ]), box(win.w + 0.2, 0.08, 0.16, dark, [win.x, win.y + s * (win.h / 2 + 0.03), WZ]));
  scene.add(box(0.025, win.h, 0.03, dark, [win.x + 0.08, win.y, WZ - 0.06]), box(win.w + 0.3, 0.05, 0.22, mid, [win.x, win.y - win.h / 2 - 0.08, WZ + 0.08]), box(6, 0.07, 0.05, dark, [0, 0.9, WZ + 0.02]));
  // persiana: láminas recogidas arriba y abiertas
  const slat = mat('#c9b78a', 0.6, {emissive: '#6a5020', emissiveIntensity: 0.15});
  for (let i = 0; i < 9; i++) scene.add(box(win.w, 0.036, 0.008, slat, [win.x, win.y + win.h / 2 - 0.03 - i * 0.035, WZ + 0.02], [0.5, 0, 0]));
  for (let i = 0; i < 6; i++) scene.add(box(win.w, 0.006, 0.04, slat, [win.x, win.y + win.h / 2 - 0.39 - i * 0.14, WZ - 0.02], [0.08, 0, 0]));
  // ---- el patio pintado y él solo, pequeño, al otro lado ----
  const yard = paint(512, 640, (c, w, h) => {const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#8fbce8'); g.addColorStop(0.42, '#f6e6c0'); g.addColorStop(0.43, '#c9a472'); g.addColorStop(1, '#e0bc84'); c.fillStyle = g; c.fillRect(0, 0, w, h); c.fillStyle = '#7c8a66'; c.beginPath(); c.moveTo(0, 270); for (let x = 0; x <= w; x += 64) c.lineTo(x, 228 + rnd(x) * 34); c.lineTo(w, 280); c.lineTo(0, 280); c.fill(); for (const [x, bw] of [[20, 150], [190, 130], [350, 160]]) {c.fillStyle = '#a5825a'; c.fillRect(x, 248, bw, 52); c.fillStyle = '#54443c'; c.beginPath(); c.moveTo(x - 8, 250); c.lineTo(x + bw / 2, 222); c.lineTo(x + bw + 8, 250); c.fill(); c.fillStyle = '#34404c'; for (let k = 14; k < bw - 20; k += 30) c.fillRect(x + k, 263, 14, 18);} c.fillStyle = 'rgba(90,60,30,.25)'; for (let i = 0; i < 260; i++) c.fillRect(rnd(i, 3) * w, 300 + rnd(i, 4) * 340, 8 + rnd(i, 5) * 14, 3); c.strokeStyle = '#6a5138'; c.lineWidth = 5; for (let x = 10; x < w; x += 44) {c.beginPath(); c.moveTo(x, 316); c.lineTo(x, 290); c.stroke();} c.beginPath(); c.moveTo(0, 298); c.lineTo(w, 298); c.stroke();});
  const back = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 2.75), new THREE.MeshBasicMaterial({map: yard, fog: false, color: new THREE.Color(0.82, 0.82, 0.84)})); back.position.set(win.x, 1.62, WZ - 0.75); scene.add(back);
  const lone = new Stick('dossCampo', 1, {ppm: 420, glow: 0.45, box: [-0.6, -0.1, 0.6, 1.95]}); scene.add(lone.mesh); lone.mesh.castShadow = false;
  const shadow = new THREE.Mesh(new THREE.CircleGeometry(0.1, 20), new THREE.MeshBasicMaterial({color: '#5a4028', transparent: true, opacity: 0.55, fog: false})); shadow.scale.set(1.5, 0.3, 1); scene.add(shadow);
  // ---- mapa, bandera, archivador, ventilador, mesa ----
  const map = paint(384, 448, (c, w, h) => {c.fillStyle = '#d8c69a'; c.fillRect(0, 0, w, h); c.fillStyle = '#8fa7ab'; c.beginPath(); c.moveTo(w, 0); c.lineTo(w * 0.5, 0); for (let y = 0; y <= h; y += 24) c.lineTo(w * 0.6 + Math.sin(y * 0.03) * 40 + rnd(y) * 24, y); c.lineTo(w, h); c.fill(); c.strokeStyle = 'rgba(90,70,40,.55)'; c.lineWidth = 2; for (let i = 0; i < 18; i++) {c.beginPath(); let x = rnd(i) * w * 0.55, y = rnd(i, 2) * h; c.moveTo(x, y); for (let k = 0; k < 5; k++) c.lineTo((x += rnd(i, k) * 60 - 25), (y += rnd(k, i) * 40 - 15)); c.stroke();} c.fillStyle = '#a5382a'; for (let i = 0; i < 7; i++) {c.beginPath(); c.arc(40 + rnd(i, 7) * 200, 40 + rnd(i, 8) * 360, 7, 0, 7); c.fill();} c.strokeStyle = '#6a4a26'; c.lineWidth = 12; c.strokeRect(6, 6, w - 12, h - 12);});
  const mm = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 0.66), mat('#ffffff', 0.85, {map})); mm.position.set(-0.6, 1.95, WZ + 0.02); scene.add(mm);
  const flagT = paint(256, 384, (c) => {for (let i = 0; i < 9; i++) {c.fillStyle = i % 2 ? '#e8e0d0' : '#9a222a'; c.fillRect(i * 29, 0, 30, 384);} c.fillStyle = '#22345e'; c.fillRect(0, 0, 145, 160); c.fillStyle = '#eee'; for (let r = 0; r < 6; r++) for (let k = 0; k < 5; k++) {c.beginPath(); c.arc(16 + k * 28, 14 + r * 26, 4, 0, 7); c.fill();}});
  const fg = new THREE.PlaneGeometry(0.38, 1.15, 12, 1); {const P = fg.attributes.position as THREE.BufferAttribute; for (let i = 0; i < P.count; i++) P.setZ(i, Math.sin(P.getX(i) * 34) * 0.045); fg.computeVertexNormals();}
  const fm = new THREE.Mesh(fg, mat('#ffffff', 0.8, {map: flagT, side: THREE.DoubleSide})); fm.position.set(1.02, 1.55, WZ + 0.25); fm.castShadow = true; scene.add(fm, cyl(0.02, 0.02, 2.2, mat('#d4a44c', 0.3, {metalness: 0.9}), [1.02, 1.1, WZ + 0.2]), cyl(0.1, 0.13, 0.08, mid, [1.02, 0.04, WZ + 0.2]));
  const cab = mat('#5d6258', 0.45, {metalness: 0.5}); scene.add(box(0.5, 1.25, 0.45, cab, [-0.82, 0.62, WZ + 0.28])); for (const y of [0.25, 0.65, 1.05]) scene.add(box(0.44, 0.34, 0.02, cab, [-0.82, y, WZ + 0.515]), box(0.14, 0.025, 0.03, mat('#c8ccd0', 0.3, {metalness: 0.9}), [-0.82, y + 0.06, WZ + 0.535]));
  for (let i = 0; i < 4; i++) scene.add(box(0.32, 0.045, 0.3, mat(i % 2 ? '#b89458' : '#d8c8a0', 0.9), [-0.82, 1.27 + i * 0.047, WZ + 0.3], [0, rnd(i) * 0.4 - 0.2, 0]));
  // ventilador de techo
  const fan = G(cyl(0.11, 0.14, 0.14, mat('#3a3028', 0.4, {metalness: 0.6}), [0, 0, 0])); for (let i = 0; i < 4; i++) {const b = G(box(0.62, 0.015, 0.14, dark, [0.45, 0, 0])); b.rotation.y = i * Math.PI / 2; fan.add(b);} fan.position.set(-0.15, 2.52, -0.75); scene.add(fan, cyl(0.02, 0.02, 0.5, mat('#3a3028'), [-0.15, 2.82, -0.75]));
  // mesa del oficial y objetos
  scene.add(box(0.95, 0.07, 0.62, mid, [0.62, 0.8, -0.2]), box(0.88, 0.66, 0.04, dark, [0.62, 0.43, 0.08]), box(0.05, 0.76, 0.55, dark, [0.18, 0.39, -0.2]), box(0.05, 0.76, 0.55, dark, [1.06, 0.39, -0.2]));
  for (let i = 0; i < 5; i++) scene.add(box(0.2, 0.012, 0.26, mat('#e8dcc0', 0.9), [0.34 + rnd(i) * 0.12, 0.842 + i * 0.012, -0.12], [0, rnd(i, 2) * 0.6 - 0.3, 0]));
  scene.add(cyl(0.04, 0.035, 0.09, mat('#d8d2c2', 0.3), [0.55, 0.88, 0.0]), cyl(0.09, 0.1, 0.03, mat('#1a1614', 0.4), [0.93, 0.85, -0.3]), cyl(0.012, 0.012, 0.3, mat('#c99a45', 0.3, {metalness: 0.9}), [0.93, 1.0, -0.3]), cyl(0.05, 0.11, 0.1, mat('#2c4a32', 0.35, {metalness: 0.4, emissive: '#ffcf80', emissiveIntensity: 0.25}), [0.9, 1.17, -0.27], [0.3, 0, 0.3]));
  point(scene, [0.82, 1.08, -0.1], '#ffb260', 0.8, 3);
  const cap = new Stick('capitanOficina', 2, {ppm: 620}), boss = new Stick('sargento', 9, {ppm: 520, box: [-1.05, -0.12, 1.25, 2.15]}); scene.add(cap.mesh, boss.mesh);
  cap.rim = {color: '#ffe0a8', side: 1, k: 0.95}; boss.rim = {color: '#ffd090', side: -1, k: 0.8};
  sun(scene, [0.5, 0.75, -1], '#ffd59a', 4.2, 4, [0, 0.8, 0]); // entra por la ventana
  fill(scene, [-1.5, 1.6, 3], '#ffe4c4', 1.0); fill(scene, [2, 1, 2], '#6c88d8', 0.45);
  // humo de tabaco y haces
  const smoke = new Puffs(scene, 40, {light: '#fff0d0', shade: '#8a7a70'}), beam = new Puffs(scene, 40, {add: true});

  const look1 = {exposure: 1.05, bloom: 0.3, aoRadius: 0.15, focus: 1.4, focusRange: 0.3, dof: 0.6, sat: 1, contrast: 1.12, shadows: '#24386e', highlights: '#ffd9a8', tint: 0.35, vignette: 0.65, sun: null as THREE.Vector3 | null, shafts: 0, shaftColor: '#ffd9a0', flash: 0};
  const look2 = {...look1, exposure: 1.08, aoRadius: 0.45, focus: 3.6, focusRange: 1.0, dof: 0.35, vignette: 0.55, shafts: 0.35, sun: new THREE.Vector3(win.x + 0.5, win.y + 1.2, WZ - 1.5)};
  const HIT = 18.55;
  const built: Built = {scene: desk, camera: cam1, look: {...look1}, update(t) {
    const second = t >= 19.2;
    built.scene = second ? scene : desk; built.camera = second ? camera : cam1; Object.assign(built.look, second ? look2 : look1);
    cam1.aspect = camera.aspect = 810 / 1440; cam1.updateProjectionMatrix(); camera.updateProjectionMatrix();
    if (!second) {
      const k = ramp(t, 17.95, 19.2, (x) => x), shock = t > HIT ? Math.exp(-(t - HIT) * 9) : 0;
      aim(cam1, [lerp(0.12, 0.02, k), lerp(1.72, 1.5, k), lerp(1.02, 0.86, k)], [0.01, 0.02, -0.01], t, 0.003 + shock * 0.02, shock * 0.02 * Math.sin(t * 60));
      // el sello sube, cae de golpe y vuelve a subir
      const fall = ramp(t, HIT - 0.22, HIT, easeIn), rise = ramp(t, HIT + 0.09, HIT + 0.36, easeOut), hover = 0.33 + ramp(t, 17.95, HIT - 0.22) * 0.07;
      const y = t < HIT ? lerp(hover, 0.015, fall) : lerp(0.015, 0.45, rise);
      stamp.position.set(0.02 + (1 - fall) * 0.07 + rise * 0.4, y, 0.08 - rise * 0.32); stamp.rotation.z = (1 - fall) * -0.12 - rise * 0.25;
      ink.visible = t >= HIT;
      for (let i = 0; i < 30; i++) {const u = (t - HIT) / 0.6, a = i * 0.21 * Math.PI * 2; if (u < 0 || u > 1) {puff.hide(i); continue;} const r = 0.19 + easeOut(u) * (0.08 + rnd(i) * 0.14); puff.set(i, {p: [0.02 + Math.cos(a) * r * 1.15, 0.03 + u * 0.04 * rnd(i, 2), 0.08 + Math.sin(a) * r * 0.75], s: 0.04 + u * 0.13, a: 0.28 * (1 - u), rot: a, c: '#d8c4a0'});}
      motes(dm, t, [-0.6, 0.1, -0.5], [0.5, 0.8, 0.4], '#ffd090', 0.5, 0.007);
    } else {
      const k = ramp(t, 19.2, 21.9, (x) => x), e = easeOut(k);
      aim(camera, [lerp(-0.3, 0.02, e), lerp(1.5, 1.46, k), lerp(3.9, 3.2, e)], [lerp(0.08, 0.1, e), lerp(1.24, 1.3, k), -0.5], t, 0.008);
      fan.rotation.y = t * 7;
      // el capitán señala por la ventana y niega con la cabeza
      const pointK = ramp(t, 19.3, 19.7, easeOut), shake = t > 20.35 ? Math.sin((t - 20.35) * 11) * Math.min(1, (t - 20.35) * 4) * (1 - ramp(t, 21.5, 21.75)) : 0;
      const slam = [20.9, 21.25].reduce((s, a) => s + (t > a ? Math.exp(-(t - a) * 9) : 0), 0);
      const talk = t > 19.45 && t < 21.4 ? Math.max(0, Math.sin(t * 16) * 0.6 + noise1(t * 8, 2) * 0.5) : 0;
      const p: Pose = {...stand(t, 2), turn: shake ? 0.45 + shake * 0.45 : 0.95, helmet: false, lean: 0.07 + slam * 0.08, head: -0.04 + shake * 0.05 + talk * 0.04, hF: [lerp(0.15, 0.45, pointK), lerp(0.8, 1.42 + slam * 0.04, pointK)], hB: [lerp(-0.14, 0.14, pointK), lerp(0.8, 1.06 - slam * 0.1, pointK)], fF: [0.17, 0], fB: [-0.15, 0], mood: 'foco', talk, look: [0.8, shake ? 0 : 0.15],
        front: pointK > 0.6 ? (c, j) => {const [x, y] = j.hF; ln(c, [[x, y + 0.008], [x + 0.13, y + 0.036]], 0.05, '#17120f'); ln(c, [[x, y + 0.008], [x + 0.127, y + 0.035]], 0.027, '#f4ead8');} : undefined};
      cap.set(p, t).at(-0.4, 0, -0.45, camera);
      boss.set({...stand(t, 9), face: -1, turn: 0.75, hip: [-0.05, 0.54], lean: -0.02 + noise1(t, 9) * 0.03, head: ramp(t, 20.0, 20.5) * -0.04 + (t > 21.2 ? Math.sin((t - 21.2) * 7) * 0.1 : 0), fF: [0.4, 0], fB: [0.32, 0], hF: [0.42, 0.92], hB: [0.4, 0.9], mood: 'serio', helmet: false, look: [t < 20.2 ? 0.8 : 0.4, 0.2]}, t).at(0.6, 0, -0.5, camera);
      // él, solo en el patio: de frente, quieto
      const S = 0.3, lx = win.x + 0.3, ly = 1.06, lz = WZ - 0.68;
      lone.set({...front(t, 1), helmet: false, mood: 'triste', head: 0.03 + Math.sin(t * 1.2) * 0.03}, t).at(lx, ly, lz, camera, S); shadow.position.set(lx, ly + 0.005, lz + 0.004);
      mistSmoke(smoke, t); motes(beam, t, [-0.2, 0.6, -1.4], [0.9, 2.0, 0.2], '#ffd090', 0.35, 0.012);
    }
  }};
  const mistSmoke = (p: Puffs, t: number) => {for (let i = 0; i < 40; i++) {const u = ((i / 40 + t * 0.09) % 1 + 1) % 1; p.set(i, {p: [0.55 + Math.sin(u * 7 + i) * 0.12 * u - u * 0.6 * rnd(i), 0.9 + u * 1.3, 0.0 - u * 0.8], s: 0.08 + u * 0.55, a: 0.09 * Math.sin(Math.PI * u), rot: i + t * 0.2, c: '#f0e4cc'});}};
  void clamp;
  return built;
};
