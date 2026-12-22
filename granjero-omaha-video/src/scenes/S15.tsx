// 62.95–69.4 · «Lo llamaron la Bestia de Omaha. Él creía haber alcanzado a más de mil hombres. Muchos historiadores lo dudan.»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, box, concrete, cyl, fog, mat, mist, point, room, spot, wood} from '../kit';
import {Stick, stand} from '../stick';
import {fill, halo} from './_lib';

type P = [number, number];
// media silueta (de los pies a la coronilla): la del hombre y la de la bestia, punto a punto
const MAN: P[] = [[0.22, 0], [0.2, 0.45], [0.31, 0.6], [0.34, 0.7], [0.39, 0.68], [0.37, 0.73], [0.4, 0.75], [0.37, 0.78], [0.35, 0.84], [0.33, 1.08], [0.25, 1.36], [0.19, 1.39], [0.09, 1.42], [0.17, 1.52], [0.21, 1.65], [0.18, 1.73], [0.15, 1.78], [0.09, 1.82], [0, 1.84]];
const BEAST: P[] = [[0.5, 0], [0.34, 0.75], [0.6, 1.05], [0.95, 1.2], [1.3, 0.7], [1.2, 1.2], [1.72, 1.0], [1.32, 1.5], [1.24, 1.75], [1.55, 2.25], [1.12, 2.85], [1.0, 3.3], [0.36, 2.78], [0.45, 3.0], [0.4, 3.3], [0.55, 3.45], [1.12, 4.2], [0.22, 3.62], [0, 3.48]];
const WW = 6, WH = 5.6, PX = 170; // pared pintada: metros y píxeles por metro
const layer = () => {const c = document.createElement('canvas'); c.width = WW * PX; c.height = Math.round(WH * PX); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return {c, t, x: c.getContext('2d')!};};
const wallSpace = (x: CanvasRenderingContext2D) => {x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, WW * PX, WH * PX); x.setTransform(PX, 0, 0, -PX, (WW / 2) * PX, WH * PX);};

// grupos de cinco, en orden salteado desde el centro
const G = Array.from({length: 150}, (_, i) => {const col = i % 10, row = Math.floor(i / 10); return {x: -2.45 + col * 0.52 + (rnd(i, 1) - 0.5) * 0.09, y: 0.25 + row * 0.33 + (rnd(i, 2) - 0.5) * 0.06, o: Math.hypot((col - 4.5) * 0.5, (row - 6) * 0.3) + rnd(i, 3) * 1.4, i};}).sort((a, b) => a.o - b.o);
const tallies = (x: CanvasRenderingContext2D, n: number) => {
  x.lineCap = 'round';
  G.forEach((g, k) => {const left = n - k * 5; if (left <= 0) return;
    for (let s = 0; s < 5; s++) {const f = clamp(left - s); if (f <= 0) break; const j = (m: number) => (rnd(g.i * 7 + s, m) - 0.5) * 0.025;
      const a: P = s < 4 ? [g.x + s * 0.08 + j(1), g.y + 0.22 + j(2)] : [g.x - 0.05, g.y + 0.04 + j(3)], b: P = s < 4 ? [g.x + s * 0.08 + j(4), g.y + j(5)] : [g.x + 0.3, g.y + 0.19 + j(6)];
      for (const [w, al, d] of [[0.022, 0.92, 0], [0.01, 0.5, 0.012]]) {x.strokeStyle = `rgba(236,234,224,${al})`; x.lineWidth = w; x.beginPath(); x.moveTo(a[0] + d, a[1]); x.lineTo(lerp(a[0], b[0], f) + d, lerp(a[1], b[1], f)); x.stroke();}}});
};
const QM: P[] = (() => {const p: P[] = []; for (let i = 0; i <= 40; i++) {const a = lerp(Math.PI * 1.05, -Math.PI * 0.42, i / 40); p.push([Math.cos(a) * 0.54, 3.24 + Math.sin(a) * 0.46]);} const e = p[p.length - 1]; for (let i = 1; i <= 16; i++) {const k = i / 16; p.push([lerp(e[0], 0.02, k) * (1 - 0.1 * Math.sin(k * 3.14)), lerp(e[1], 2.52, k * k * 0.4 + k * 0.6)]);} return p;})();

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(38, 0.5625, 0.1, 100);
  room(scene, '#6a7490', '#141418', 0.22); fog(scene, '#0e1018', 0.028);
  const cm = concrete('#8c8a86', 2.5), floor = concrete('#5c5a58', 3);
  scene.add(box(10, 0.2, 14, floor, [0, -0.1, 3]), box(10, 8, 0.3, cm, [0, 4, -2.17]));
  for (const s of [-1, 1]) {scene.add(box(0.3, 8, 7, cm, [s * 2.85, 4, 1.4], [0, s * -0.16, 0])); scene.add(cyl(0.05, 0.05, 8, mat('#2a2624', 0.5, {metalness: 0.6}), [s * 2.25, 4, -1.9]));}
  for (const y of [1.6, 3.6]) for (let x = -2; x <= 2; x += 1) scene.add(cyl(0.025, 0.025, 0.04, mat('#1a1816', 0.8), [x, y, -2.01], [Math.PI / 2, 0, 0], 8));
  for (let i = 0; i < 70; i++) scene.add(box(0.03 + rnd(i) * 0.1, 0.02 + rnd(i, 1) * 0.05, 0.03 + rnd(i, 2) * 0.09, cm, [(rnd(i, 3) - 0.5) * 4.6, 0.02, -1.9 + rnd(i, 4) * (i < 50 ? 0.7 : 4)], [rnd(i, 5), rnd(i, 6) * 6, 0]));
  scene.add(box(0.5, 0.05, 0.45, wood('#4a3424'), [1.45, 0.48, -0.9])); for (const [x, z] of [[1.25, -1.08], [1.65, -1.08], [1.25, -0.72], [1.65, -0.72]]) scene.add(box(0.05, 0.48, 0.05, wood('#4a3424'), [x, 0.24, z])); scene.add(box(0.5, 0.55, 0.05, wood('#4a3424'), [1.45, 0.78, -1.1]));
  const overlay = (tex: THREE.Texture, z: number, o: {add?: boolean; glow?: number} = {}) => {const m = new THREE.Mesh(new THREE.PlaneGeometry(WW, WH), new THREE.MeshBasicMaterial({map: tex, transparent: true, depthWrite: false, blending: o.add ? THREE.AdditiveBlending : THREE.NormalBlending})); if (o.glow) m.material.color.setScalar(o.glow); m.position.set(0, WH / 2, z); scene.add(m); return m;};
  const sh = layer(), chalk = layer(), red = layer(), eyes = layer();
  const shM = overlay(sh.t, -2.0), chalkM = overlay(chalk.t, -1.995, {glow: 0.6}), redM = overlay(red.t, -1.985, {glow: 1.5}), eyeM = overlay(eyes.t, -1.99, {add: true, glow: 3});
  const sides = [-1, 1].map((s) => {const m = new THREE.Mesh(new THREE.PlaneGeometry(WW, WH), new THREE.MeshBasicMaterial({map: chalk.t, transparent: true, depthWrite: false})); m.material.color.setScalar(0.4); m.rotation.y = s * -(Math.PI / 2 + 0.16); m.position.set(s * 2.68, WH / 2, 1.4); scene.add(m); return m;});
  // lámpara colgante y su cono
  const lampG = new THREE.Group(); lampG.position.set(0, 4.7, 0.3); lampG.add(cyl(0.008, 0.008, 1.6, mat('#111'), [0, 0, 0]), cyl(0.08, 0.3, 0.2, mat('#2c3430', 0.4, {metalness: 0.6, side: THREE.DoubleSide}), [0, -0.9, 0])); const bulb = halo(lampG, '#ffe0a8', 0.7, 2, [0, -1.0, 0]); scene.add(lampG);
  const key = spot(scene, [0, 4, 1.2], [0, 0.6, 0], '#ffe4bc', 34, 0.42, 0.7);
  const wallL = spot(scene, [0.2, 0.3, 3.2], [0, 2.0, -2], '#c8b8a0', 44, 0.6, 1, false);
  const rimL = point(scene, [-1.6, 2.2, -0.9], '#6888d8', 5, 6);
  fill(scene, [1, 1, 5], '#8090b0', 0.25);
  const bm = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, vertexShader: 'varying vec2 u; varying vec3 n,v; void main(){u=uv; vec4 m=modelViewMatrix*vec4(position,1.); n=normalMatrix*normal; v=-m.xyz; gl_Position=projectionMatrix*m;}', fragmentShader: 'varying vec2 u; varying vec3 n,v; void main(){float f=pow(abs(dot(normalize(n),normalize(v))),2.5); gl_FragColor=vec4(1.,.85,.62,f*(.1+.9*u.y*u.y)*.07);}'});
  const cone = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 1.35, 3.8, 32, 1, true), bm); cone.position.set(0, 1.9, 0.3); scene.add(cone);
  const H = new Stick('abrigo', 1, {ppm: 480, glow: 0.1}); H.rim = {color: '#9ab8ff', side: -1, k: 0.8}; scene.add(H.mesh); H.mesh.material.color.set('#8c8a90');
  const motes = new Puffs(scene, 70, {add: true}), dust = new Puffs(scene, 90, {light: '#e8e4d8', shade: '#8a8680', order: 6}), haze = new Puffs(scene, 14, {light: '#8a90a8', shade: '#282a36'});
  const ER: [number, number, number, number][] = [[67.85, -1.55, 2.2, 0.62], [68.05, 1.45, 3.3, 0.7], [68.25, 1.7, 1.35, 0.55], [68.5, -1.5, 3.85, 0.6], [68.7, -1.85, 0.8, 0.5], [68.9, 1.05, 4.3, 0.55]];
  const look = {exposure: 1.1, sun: null, shafts: 0, bloom: 0.5, threshold: 1, ao: 1, aoRadius: 0.6, focus: 7, focusRange: 1.5, dof: 0.25, sat: 0.92, contrast: 1.14, shadows: '#1c2444', highlights: '#ffdcb0', tint: 0.4, vignette: 0.75, grain: 0.06};
  return {scene, camera, look, update(t) {
    // --- cámara ---
    const a = ramp(t, 62.95, 65.0, (x) => x), b = ramp(t, 65.0, 67.7, (x) => x), c = ramp(t, 67.6, 69.6);
    const ang = Math.sin(b * Math.PI * 1.25) * 0.2 * (1 - c), dist = lerp(lerp(7.5, 6.8, a), 7.0, b) - c * 1.1;
    camera.fov = 38; aim(camera, [Math.sin(ang) * dist + lerp(-0.25, 0.1, a) * (1 - b), lerp(0.85, 1.25, a) - c * 0.25, Math.cos(ang) * dist], [0, lerp(lerp(1.2, 1.15, a), 1.27, c), -0.6], t, 0.012, Math.sin(b * Math.PI) * 0.16 - c * 0.02);
    // --- sombra de la bestia ---
    const k = ramp(t, 63.15, 64.55), gone = ramp(t, 65.0, 65.7), br = Math.sin(t * 2.6) * k;
    const x = sh.x; wallSpace(x);
    if (gone < 1) {
      const pts = MAN.map((m, i) => {const q = BEAST[i], grow = 1.12; let px = lerp(m[0] * grow, q[0], k), py = lerp(m[1] * grow, q[1], k) * (1 + br * 0.025 * (i > 1 ? 1 : 0)); px *= 1 + br * 0.04 * (i > 2 && i < 12 ? 1 : 0); if (i >= 3 && i <= 8) py += Math.sin(t * 3.3 + i * 0.3) * 0.07 * k; return [px, py] as P;});
      const sway = noise1(t * 0.8, 5) * 0.08 * k;
      x.filter = `blur(${lerp(3, 4.5, k)}px)`; x.fillStyle = `rgba(2,2,6,${0.97 * (1 - gone)})`; x.beginPath();
      pts.forEach((p, i) => x[i ? 'lineTo' : 'moveTo'](p[0] + sway * p[1] * 0.4, p[1])); for (let i = pts.length - 2; i >= 0; i--) x.lineTo(-pts[i][0] * (1 + 0.05 * k) + sway * pts[i][1] * 0.4, pts[i][1] * (1 + 0.02 * k)); x.closePath(); x.fill(); x.filter = 'none';
    }
    sh.t.needsUpdate = true;
    const e = eyes.x; wallSpace(e); const eo = ramp(t, 64.15, 64.45) * (1 - gone);
    if (eo > 0) for (const s of [-1, 1]) {const cx = s * 0.2 + noise1(t * 0.8, 5) * 0.11, cy = 3.08 * (1 + br * 0.025); e.fillStyle = `rgba(255,90,30,${eo})`; e.shadowColor = 'rgba(255,60,10,1)'; e.shadowBlur = 22; e.beginPath(); e.moveTo(cx - s * 0.13, cy - 0.045); e.lineTo(cx + s * 0.15, cy + 0.085); e.lineTo(cx + s * 0.07, cy - 0.055); e.closePath(); e.fill();}
    eyes.t.needsUpdate = true;
    // --- tiza ---
    const n = 750 * Math.pow(ramp(t, 65.05, 67.55, (q) => q), 1.7);
    const C = chalk.x; wallSpace(C); tallies(C, n);
    C.globalCompositeOperation = 'destination-out';
    for (const [t0, ex, ey, r] of ER) {const g = ramp(t, t0, t0 + 0.5, easeOut); if (g <= 0) continue; for (let i = 0; i < 16; i++) {const rr = r * g * (0.35 + rnd(i, ex * 9) * 0.4); C.fillStyle = 'rgba(0,0,0,.8)'; C.beginPath(); C.arc(ex + (rnd(i, ey) - 0.5) * r * 1.3, ey + (rnd(i, ey + 3) - 0.5) * r, rr * 0.7, 0, 7); C.fill();}}
    // se aparta la tiza detrás del interrogante
    const q = ramp(t, 67.65, 68.55, (v) => v); if (q > 0) {C.lineCap = 'round'; C.strokeStyle = 'rgba(0,0,0,.95)'; C.lineWidth = 0.5; C.beginPath(); const m = Math.max(1, Math.floor(q * (QM.length - 1))); for (let i = 0; i <= m; i++) C[i ? 'lineTo' : 'moveTo'](QM[i][0], QM[i][1]); C.stroke();}
    C.globalCompositeOperation = 'source-over'; chalk.t.needsUpdate = true;
    const R = red.x; wallSpace(R);
    if (q > 0) {R.lineCap = R.lineJoin = 'round'; const m = q * (QM.length - 1); for (const [w, al, off] of [[0.2, 0.95, 0], [0.07, 0.6, 0.09], [0.04, 0.5, -0.11]]) {R.strokeStyle = `rgba(214,52,38,${al})`; R.lineWidth = w; R.beginPath(); for (let i = 0; i <= Math.floor(m); i++) R[i ? 'lineTo' : 'moveTo'](QM[i][0] + off + (rnd(i, w * 100) - 0.5) * 0.02, QM[i][1] + (rnd(i, w * 70) - 0.5) * 0.02); R.stroke();}
      const dk = ramp(t, 68.55, 68.72, easeOut); if (dk > 0) {R.fillStyle = 'rgba(214,52,38,.96)'; R.beginPath(); R.arc(0.02, 2.23, 0.14 * dk, 0, 7); R.fill();}
      R.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 900; i++) {R.fillStyle = 'rgba(0,0,0,.55)'; R.fillRect(-0.9 + rnd(i, 41) * 1.8, 1.7 + rnd(i, 42) * 2.1, 0.012, 0.012);} R.globalCompositeOperation = 'source-over';}
    red.t.needsUpdate = true;
    chalkM.visible = n > 0.01; sides.forEach((s) => (s.visible = n > 0.01)); redM.visible = q > 0; shM.visible = gone < 1; eyeM.visible = eo > 0;
    // --- luz ---
    const flick = 1 - (noise1(t * 17, 2) > 0.6 && t > 63.2 && t < 64.5 ? 0.3 : 0);
    key.intensity = 34 * flick; bulb.material.opacity = flick; wallL.intensity = 44 * flick * (1 + k * 0.25 * (1 - gone)); rimL.color.set(gone < 0.5 ? '#6888d8' : q > 0 ? '#d86858' : '#7890c8'); rimL.intensity = 5 + q * 4;
    lampG.rotation.z = Math.sin(t * 1.3) * 0.015;
    // --- Heinrich ---
    const turnBack = ramp(t, 63.6, 64.1) * (1 - ramp(t, 64.8, 65.2)), over = ramp(t, 68.0, 68.8), lookUp = ramp(t, 65.3, 65.8);
    const p = stand(t);
    H.set({...p, helmet: false, face: 1, turn: lerp(0.15, -0.6, turnBack) + Math.sin(t * 2.3) * 0.25 * b * (1 - c), lean: lerp(0.06, -0.04, c) + turnBack * -0.05, head: -0.04 * turnBack - 0.16 * over + lookUp * -0.06,
      hF: [lerp(lerp(0.13, 0.3, turnBack), 0.27, over), lerp(lerp(0.8, 1.0, turnBack), 1.62, over)], hB: [lerp(lerp(-0.14, -0.05, turnBack), -0.28, over), lerp(lerp(0.8, 1.05, turnBack), 1.62, over)],
      fF: [0.14 + c * 0.03, 0], fB: [-0.13 - c * 0.04, 0], hip: [p.hip[0], p.hip[1] - over * 0.05], mood: t < 63.6 ? 'triste' : t < 65.2 ? 'miedo' : t < 67.9 ? 'asombro' : t < 68.9 ? 'miedo' : 'llanto', look: [lerp(0, -0.8, turnBack) + Math.sin(t * 4) * 0.5 * b * (1 - c), lerp(-0.2, 0.9, Math.max(turnBack, lookUp))]}, t).at(0, 0.02, 0.15, camera);
    // --- polvo ---
    for (let i = 0; i < 70; i++) {const u = (rnd(i, 1) + t * 0.05) % 1; motes.set(i, {p: [(rnd(i, 2) - 0.5) * 1.8 + noise1(t * 0.4 + i) * 0.2, u * 3.6, 0.3 + (rnd(i, 3) - 0.5) * 1.4], s: 0.012 + rnd(i, 4) * 0.018, a: 0.6 * Math.sin(Math.PI * u), c: '#ffdcae', e: 2});}
    for (let i = 0; i < 90; i++) {const [t0, ex, ey, r] = ER[i % 6], d = t - t0 - rnd(i, 5) * 0.3; if (d < 0 || d > 1.3) {dust.hide(i); continue;} dust.set(i, {p: [ex + (rnd(i, 6) - 0.5) * r * 1.4 + (rnd(i, 7) - 0.5) * d * 0.5, ey - d * d * 0.7 - d * 0.2 + (rnd(i, 8) - 0.5) * r * 0.7, -1.85 + d * 0.4 * rnd(i, 9)], s: 0.07 + d * 0.35 * rnd(i, 10), a: 0.75 * (1 - d / 1.3), rot: i, c: '#d8d4c8'});}
    mist(haze, t, {from: [-2.6, 0.05, -1.6], to: [2.6, 0.6, 1.2], size: 1.6, a: 0.28, color: '#7c84a0', wind: 0.25});
    look.focus = camera.position.distanceTo(H.mesh.position); look.focusRange = 2.6;
  }};
};
