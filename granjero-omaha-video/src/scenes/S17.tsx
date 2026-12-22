// 74.65–80.1 · «Hasta que un día, en un libro sobre el desembarco, encontró un nombre: David Silva.»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, ramp, rnd} from '../engine';
import {box, cyl, grimeTex, mat, normalTex, paint, point} from '../kit';
import {Pose, Stick, mix, sit} from '../stick';
import {DESK_Y, WIN, WALL_Z, despacho, plane} from './_despacho';
import {handCard, paperBase} from './_carta';

const BX = 0.53, BZ = 0.07, W = 0.21, D = 0.29;

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.05, 60);
  const d = despacho(scene, {day: true});
  const sunL = new THREE.DirectionalLight('#ffe6b8', 1.3); sunL.position.set(1.6, 2.6, -0.4); sunL.target.position.set(0, 0.8, 0.2); scene.add(sunL, sunL.target);
  const fill = point(scene, [-0.3, 1.7, 1.4], '#ffe9cf', 1.6, 5);
  const h = new Stick('abrigo', 1, {ppm: 720, box: [-0.7, -0.08, 0.95, 1.8], glow: 0.22}); h.rim = {color: '#fff0c4', side: 1, k: 0.9}; scene.add(h.mesh);
  const near = new Stick('abrigo', 1, {ppm: 1300, box: [-0.4, 0.65, 0.6, 1.66], glow: 0.2}); near.rim = {color: '#ffd873', side: 1, k: 1}; scene.add(near.mesh);
  // ---- el libro sobre la mesa ----
  const lines = paint(420, 580, (c) => {c.drawImage(paperBase(420, 580, 3, false), 0, 0); c.fillStyle = 'rgba(40,28,18,.8)'; c.fillRect(120, 40, 180, 12); for (let y = 80; y < 540; y += 18) {let x = 36; while (x < 370) {const w = 10 + rnd(y, x) * 36; c.fillRect(x, y, Math.min(w, 384 - x), 6); x += w + 7;}} c.fillStyle = 'rgba(60,45,30,.55)'; c.fillRect(210, 330, 170, 130);});
  const pageM = mat('#ffffff', 0.9, {map: lines}), edge = mat('#d9caa2', 0.9, {map: grimeTex('madera', 1, 0.6)}), leather = mat('#6a1f18', 0.55, {normalMap: normalTex('tela', 3, 3)});
  const book = new THREE.Group(); book.position.set(BX, DESK_Y, BZ); scene.add(book);
  const right = new THREE.Group(); right.add(box(W, 0.032, D, edge, [W / 2, 0.022, 0]), plane(W, D, pageM, [W / 2, 0.0385, 0], [-Math.PI / 2, 0, 0]), box(W + 0.012, 0.007, D + 0.016, leather, [W / 2 + 0.004, 0.004, 0])); book.add(right);
  const left = new THREE.Group(); left.add(box(W, 0.032, D, edge, [-W / 2, 0.022, 0]), plane(W, D, pageM, [-W / 2, 0.0385, 0], [-Math.PI / 2, 0, 0])); book.add(left);
  const title = paint(420, 580, (c) => {c.fillStyle = '#6a1f18'; c.fillRect(0, 0, 420, 580); c.strokeStyle = '#d9b260'; c.lineWidth = 7; c.strokeRect(20, 20, 380, 540); c.lineWidth = 2; c.strokeRect(34, 34, 352, 512); c.fillStyle = '#f0cd7a'; c.textAlign = 'center'; c.font = '700 54px FrauncesV'; c.fillText('EL', 210, 150); c.font = '800 56px FrauncesV'; c.fillText('DESEMBARCO', 210, 222, 340); c.fillRect(120, 260, 180, 4); c.beginPath(); c.moveTo(80, 400); c.lineTo(340, 400); c.lineTo(310, 440); c.lineTo(100, 440); c.fill(); c.fillRect(150, 350, 110, 50); c.font = 'italic 30px FrauncesV'; c.fillText('Normandía, 1944', 210, 510);});
  const cover = new THREE.Group(); cover.position.y = 0.022; cover.add(box(W + 0.014, 0.008, D + 0.018, leather, [W / 2 + 0.004, 0.022, 0]), plane(W + 0.012, D + 0.014, mat('#ffffff', 0.5, {map: title, emissive: '#ffffff', emissiveMap: title, emissiveIntensity: 0.12}), [W / 2 + 0.004, 0.0266, 0], [-Math.PI / 2, 0, 0])); book.add(cover);
  book.add(cyl(0.012, 0.012, D + 0.018, leather, [0, 0.012, 0], [Math.PI / 2, 0, 0]));
  // hojas que pasan
  const leaves = [75.45, 75.95, 76.42].map((t0, i) => {const g = new THREE.PlaneGeometry(W, D, 14, 1); g.rotateX(-Math.PI / 2); g.translate(W / 2, 0, 0); const base = (g.attributes.position.array as Float32Array).slice(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({map: lines, side: THREE.DoubleSide, roughness: 0.9, emissive: '#ffffff', emissiveMap: lines, emissiveIntensity: 0.1})); m.castShadow = true; m.position.y = 0.041 + i * 0.0006; book.add(m); return {m, base, t0};});
  // ---- la página, en grande ----
  const PW = 1040, PH = 1480, P = {x: 0.55, z: 0.06, w: 0.26, h: 0.37};
  const glowC = paint(PW, PH, (c) => {c.fillStyle = '#000'; c.fillRect(0, 0, PW, PH);});
  let NX = 0, NY = 0, NW = 0;
  const pageT = paint(PW, PH, (c) => {
    c.drawImage(paperBase(PW, PH, 8, false), 0, 0); c.fillStyle = '#2a1d10'; c.textAlign = 'center'; c.font = 'italic 34px FrauncesV'; c.fillText('EL DESEMBARCO', PW / 2, 96); c.font = '700 66px FrauncesV'; c.fillText('La playa de Omaha', PW / 2, 196); c.fillRect(PW / 2 - 90, 226, 180, 3); c.textAlign = 'left';
    const F = '46px FrauncesV', BF = '800 62px FrauncesV'; let y = 312;
    for (const s of ['Aquella mañana las lanchas se', 'acercaron a la arena bajo un', 'fuego intenso. Muchos de los', 'que saltaron al agua no habían', 'cumplido los veinte años. La', 'marea, el humo y los obstáculos', 'les cerraban el paso.', '', 'Entre los que lograron contarlo', 'figura un joven soldado', 'estadounidense:']) {c.font = F; c.fillText(s, 86, y); y += s ? 66 : 36;}
    c.font = BF; NX = 86; NY = y + 14; NW = c.measureText('David Silva').width; c.fillText('David Silva', NX, NY); c.font = F; c.fillText(',', NX + NW + 2, NY);
    y = NY + 84; for (const s of ['de diecinueve años, alcanzado', 'por tres disparos en esa misma', 'playa. Sobrevivió.']) {c.fillText(s, 86, y); y += 66;}
    const g = c.createLinearGradient(0, 0, 90, 0); g.addColorStop(0, 'rgba(60,35,10,.55)'); g.addColorStop(1, 'rgba(60,35,10,0)'); c.fillStyle = g; c.fillRect(0, 0, 90, PH);
  });
  const bigM = new THREE.MeshStandardMaterial({map: pageT, roughness: 0.92, emissive: '#ffffff', emissiveMap: glowC, emissiveIntensity: 1});
  const big = new THREE.Group(); big.add(plane(P.w, P.h, bigM, [P.x, DESK_Y + 0.056, P.z], [-Math.PI / 2, 0, 0]));
  const other = paint(PW / 2, PH / 2, (c) => c.drawImage(lines.image, 0, 0, PW / 2, PH / 2));
  big.add(box(P.w, 0.04, P.h, edge, [P.x, DESK_Y + 0.034, P.z]), plane(P.w, P.h, mat('#ffffff', 0.9, {map: other}), [P.x - P.w - 0.008, DESK_Y + 0.052, P.z], [-Math.PI / 2, 0.07, 0]), box(P.w, 0.038, P.h, edge, [P.x - P.w - 0.008, DESK_Y + 0.03, P.z]), box(P.w * 2 + 0.05, 0.012, P.h + 0.03, leather, [P.x - P.w / 2 - 0.004, DESK_Y + 0.008, P.z]));
  big.add(cyl(0.035, 0.045, 0.055, mat('#141a30', 0.12, {metalness: 0.4}), [P.x + 0.09, DESK_Y + 0.03, P.z - 0.25]), box(0.11, 0.004, 0.012, mat('#c99a45', 0.3, {metalness: 0.85}), [P.x - 0.03, DESK_Y + 0.006, P.z - 0.235], [0, 0.2, 0]));
  scene.add(big);
  const gold = point(scene, [0, 0, 0], '#ffc148', 0, 1.6);
  const finger = handCard('#6b5540', {pen: false}); scene.add(finger.mesh);
  const at = (px: number, py: number): [number, number] => [P.x - P.w / 2 + (px / PW) * P.w, P.z - P.h / 2 + (py / PH) * P.h];
  let lastK = -1;
  const glow = (k: number, pulse: number) => {const key = Math.round(k * 200) + pulse * 1000; if (key === lastK) return; lastK = key; const c = glowC.image.getContext('2d')!; c.fillStyle = '#000'; c.fillRect(0, 0, PW, PH); if (k > 0) {const q = c.createRadialGradient(NX + NW / 2, NY - 20, 10, NX + NW / 2, NY - 20, NW * 0.9); q.addColorStop(0, `rgba(190,130,30,${0.16 * k})`); q.addColorStop(1, 'rgba(190,130,30,0)'); c.fillStyle = q; c.fillRect(0, NY - 200, PW, 340); c.save(); c.shadowColor = '#ffb020'; c.shadowBlur = 26; c.font = '800 62px FrauncesV'; c.globalAlpha = k; c.fillStyle = '#ffcf55'; c.fillText('David Silva', NX, NY); c.fillRect(NX, NY + 18, NW * clamp(k * 1.25), 8); c.restore();} glowC.needsUpdate = true;};

  const look = {exposure: 0.95, sun: new THREE.Vector3(WIN.x, WIN.y + 0.15, WALL_Z), shafts: 0.42, shaftColor: '#ffe3ac', bloom: 0.35, threshold: 1.05, ao: 1, aoRadius: 0.35, focus: 2.6, focusRange: 0.8, dof: 0.55, sat: 1, contrast: 1.08, shadows: '#3a4a6a', highlights: '#ffe2b0', tint: 0.3, vignette: 0.55};
  return {scene, camera, look, update(t) {
    d.update(t, {}); d.lampL.intensity = 0.15;
    const shot = t < 77.58 ? 0 : t < 79.42 ? 1 : 2;
    h.mesh.visible = shot === 0; near.mesh.visible = shot === 2; book.visible = shot !== 1; big.visible = finger.mesh.visible = shot === 1;
    const open = ramp(t, 74.8, 75.35);
    cover.rotation.z = open * Math.PI * 0.999; left.scale.y = lerp(0.05, 1, open); left.visible = open > 0.55;
    let flip = 0, fx = 0, fy = 0;
    for (const l of leaves) {const k = ramp(t, l.t0, l.t0 + 0.4); l.m.visible = k > 0 && k < 1; const th = k * Math.PI, c = Math.sin(th) * 0.9, P2 = l.m.geometry.attributes.position as THREE.BufferAttribute; for (let i = 0; i < P2.count; i++) {const u = l.base[i * 3] / W, a = Math.max(0, th - c * u); P2.setXY(i, Math.cos(a) * u * W, Math.sin(a) * u * W);} P2.needsUpdate = true; l.m.geometry.computeVertexNormals(); if (k > 0 && k < 1) {flip = 1; fx = BX + Math.cos(th) * 0.16; fy = DESK_Y + 0.06 + Math.sin(th) * 0.13;}}
    if (open > 0 && open < 1) {flip = 1; fx = BX + Math.cos(open * Math.PI) * 0.18; fy = DESK_Y + 0.06 + Math.sin(open * Math.PI) * 0.15;}
    if (shot === 0) {
      const lean = ramp(t, 76.75, 77.5), run = ramp(t, 76.85, 77.58);
      const line = (run * 3) % 1;
      let p: Pose = {...sit(t, 0.48), lean: 0.2, head: 0.2, turn: 0.55, look: [0.35, -0.8], mood: 'neutral', hF: [BX + 0.17, 0.85], hB: [0.34, 0.81]};
      if (flip) p.hF = [fx + 0.015, fy + 0.02];
      else if (t > 75.35 && t < 76.8) p.hF = [BX + 0.15, 0.845];
      p = mix(p, {...p, lean: 0.34, head: 0.3, hF: [0.44 + line * 0.14, 0.835 - Math.floor(run * 3) * 0.005], mood: 'serio', look: [0.3 + line * 0.3, -0.9]}, lean);
      h.set(p, t).at(0, 0, 0);
      const k = ramp(t, 74.65, 77.58, (x) => x);
      camera.fov = 40; aim(camera, [lerp(0.95, 0.55, k), lerp(2.05, 1.72, k), lerp(3.1, 2.35, k)], [lerp(0.3, 0.33, k), lerp(0.95, 0.98, k), 0], t, 0.008);
      look.focus = camera.position.distanceTo(new THREE.Vector3(0.3, 1.0, 0)); look.focusRange = 0.6; look.dof = 0.6; look.exposure = 0.95; look.shafts = 0.42; look.aoRadius = 0.35; gold.intensity = 0; d.lampS.intensity = 0.3; sunL.intensity = 1.3; fill.intensity = 1.6;
      glow(0, 0);
    } else if (shot === 1) {
      const g = ramp(t, 78.98, 79.3, easeOut); glow(g, 0); bigM.color.setScalar(1 - g * 0.58);
      const k = ramp(t, 77.58, 79.42, (x) => x), push = ramp(t, 77.6, 79.05);
      // el dedo recorre las líneas y se detiene en el nombre
      const r = ramp(t, 77.62, 78.85, (x) => x), ln = Math.min(2, Math.floor(r * 3)), u = r * 3 - ln;
      let px = 100 + u * 640, py = NY - 225 + ln * 70;
      if (r >= 0.999) {px = NX + NW * clamp(ramp(t, 78.95, 79.35) * 1.25) + 100; py = NY + 85;}
      const out = ramp(t, 79.22, 79.42); const [wx, wz] = at(px - 70 + out * 300, py - 55 + out * 260); finger.at(wx, DESK_Y + 0.07, wz + 0.004, 0.145);
      const [nx, nz] = at(NX + NW / 2, NY);
      camera.fov = 36; aim(camera, [lerp(P.x - 0.01, nx + 0.055, push), lerp(1.42, 1.24, push) - k * 0.02, lerp(0.54, nz + 0.29, push)], [lerp(P.x, nx + 0.038, push), DESK_Y + 0.05, lerp(P.z - 0.02, nz - 0.01, push)], t, 0.0025);
      camera.rotateZ(0.035 * (1 - push));
      look.focus = camera.position.distanceTo(new THREE.Vector3(nx, DESK_Y + 0.056, nz)); look.focusRange = 0.045; look.dof = 0.95; look.shafts = 0; look.aoRadius = 0.05; look.exposure = 0.8 - g * 0.08;
      gold.position.set(nx, DESK_Y + 0.14, nz); gold.intensity = g * 0.035; d.lampS.intensity = 0.1; d.lampL.intensity = 0.05; sunL.intensity = 0.9; fill.intensity = 0.7;
    } else {
      const k = ramp(t, 79.42, 80.1, easeOut);
      const p: Pose = {...sit(t, 0.48), lean: lerp(0.3, 0.14, k), head: lerp(0.22, 0.04, k), turn: 0.45, look: [0.35, -0.55], mood: 'asombro', hF: [0.46, 0.85], hB: [0.34, 0.81]};
      near.set(p, t).at(0, 0, 0);
      camera.fov = 30; aim(camera, [lerp(0.58, 0.5, k), 1.36, lerp(2.1, 1.75, k)], [0.19, 1.13, 0], t, 0.004);
      look.focus = camera.position.distanceTo(new THREE.Vector3(0.1, 1.25, 0)); look.focusRange = 0.3; look.dof = 0.9; look.shafts = 0.25; look.exposure = 0.95; look.aoRadius = 0.2;
      const pulse = 0.85 + Math.sin(t * 9) * 0.15; gold.position.set(0.42, 0.92, 0.3); gold.intensity = 1.1 * pulse; d.lampS.intensity = 0.3; sunL.intensity = 1; fill.intensity = 0.8;
    }
  }};
};
