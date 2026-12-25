// Las escenas. Cada una pinta el cuadro entero en el instante t (segundos de la música).
const n = require('./nucleo');
const {createCanvas, W, H, TAU, INK, B, D, beat, cl, lerp, ss, out, inn, back, mod, hash, kick, rad, layer, tile, lg, rg, glow, rr, box, poly, line, circ, ell, txt, shade, solve, mixJ, run, hipH, VEL, fase, mechon, coleta, limb, fig, gorro, alaespalda, RED, HAIR} = n;
const {mix2, SECO, nada} = n;
const GY = 1258; // altura del suelo en pantalla
const {LUZ, iluminar} = require('./luz');
/** Pinta un actor en su propia capa, iluminado por los focos de la escena, y lo coloca con sombra y, si toca, reflejo. */
const actor = (c, x, gy, S, dibuja, o = {}) => {
  if (SECO.on) {SECO.hd = null; dibuja(nada); if (SECO.hd) SECO.p = [x + S * SECO.hd[0], gy + S * SECO.hd[1]]; return;}
  iluminar(c, {x, gy, S, tinte: o.luz, sombra: o.sombra ?? .5, reflejo: o.reflejo, proyecta: o.sombra === 0 ? 0 : o.proyecta, pared: o.pared}, q => {q.translate(x, gy); q.scale(S * (o.flip ? -1 : 1), S); if (o.rot) q.rotate(o.rot); dibuja(q);});
};
const luz = (a, b, x0 = 0, y0 = 500, x1 = 1080, y1 = 1300) => c => lg(c, x0, y0, x1, y1, [[0, a], [1, b]]);
const uno = () => 1, cero = () => 0;
// polvo o nieve que levanta cada pisada
const pisadas = (c, t, x, gy, S, col, vel, d0 = -1e9) => {for (let k = Math.floor((t - D) / (B / 2)); k > Math.floor((t - D) / (B / 2)) - 3; k--) {const tk = D + k * B / 2 + .06, a = t - tk; if (a < 0 || a > .5 || tk < d0) continue; for (let i = 0; i < 7; i++) {const h1 = hash(k, i), h2 = hash(k, i + 20), r = (3 + 8 * h1) * S * (1 - a * 1.6); if (r <= 0) continue; circ(c, x - 30 * S - a * vel * (.35 + .5 * h2) - 20 * h1, gy - 4 - (60 + 260 * h2) * a * S * .5 + 330 * a * a * S * .5, r * .75, `rgba(${col},${.75 * (1 - a * 2)})`);}}};
const lluvia = (c, t, N, vx, vy, len, col, w, y1 = H) => {c.strokeStyle = col; c.lineCap = 'round'; const L = Math.hypot(vx, vy); for (let i = 0; i < N; i++) {const z = .45 + .75 * hash(i, 1), x = mod(hash(i, 2) * 1400 + vx * z * t, 1400) - 160, y = mod(hash(i, 3) * (y1 + 200) + vy * z * t, y1 + 200) - 100; c.lineWidth = w * z; c.globalAlpha = .25 + .6 * hash(i, 4); c.beginPath(); c.moveTo(x, y); c.lineTo(x - vx / L * len * z, y - vy / L * len * z); c.stroke();} c.globalAlpha = 1;};
const globo = (c, s, x, y, tipX, tipY, k, ver) => {if (k <= 0) return; const ls = s.split('\n'); c.save(); c.translate(tipX, tipY); c.scale(k, k); c.translate(-tipX, -tipY); c.font = '600 43px "Inter Display"'; const w = Math.max(...ls.map(l => c.measureText(l).width)) + 66, h = ls.length * 54 + 42; c.globalAlpha = cl(k * 1.5); c.shadowColor = 'rgba(0,0,0,.45)'; c.shadowBlur = 26; c.shadowOffsetY = 8; rr(c, x - w / 2, y - h / 2, w, h, 22); c.fillStyle = '#0c0c13'; c.fill(); c.shadowColor = 'transparent'; c.lineWidth = 2.6; c.strokeStyle = 'rgba(255,250,240,.75)'; c.stroke(); c.beginPath(); c.moveTo(tipX - 17, y + h / 2 - 2.5); c.lineTo(tipX, tipY); c.lineTo(tipX + 17, y + h / 2 - 2.5); c.fillStyle = '#0c0c13'; c.fill(); c.beginPath(); c.moveTo(tipX - 17, y + h / 2); c.lineTo(tipX, tipY); c.lineTo(tipX + 17, y + h / 2); c.stroke(); if (ver !== undefined) {c.font = '600 43px "Inter Display"'; txt(c, s.slice(0, ver), x - c.measureText(s).width / 2, y + 1, 43, '#fdfaf3', {al: 'left'});} else ls.forEach((l, i) => txt(c, l, x, y + (i - (ls.length - 1) / 2) * 54 + 1, 43, '#fdfaf3')); c.restore();};
const cam = (c, z, fx, fy, tx = W / 2, ty = 960) => {SECO.cam = [z, fx, fy, tx, ty]; c.translate(tx, ty); c.scale(z, z); c.translate(-fx, -fy);};

// ---------- vestuarios ----------
const MAMA = {top: '#f3f0ec', sleeve: '#f7f5f2', legs: '#56699f', apron: '#7ba0d6', tails: true, edad: 1, shoe: '#fff'};
const JOVEN = {top: '#ffffff', legs: '#e5482f', jersey: '#e5482f', tails: true, edad: -1};
const HIJO = {top: '#f0a52a', sleeve: '#f5b02e', legs: '#3a4270', hair: '#2a2740', cap: true, shoe: '#f4f4fa'};
const hombro = (t, s) => Math.sin(t * 2.1 + s) * 1.3;
const parado = (t, o = {}) => ({hip: [(o.x || 0), -(o.h ?? 124) + hombro(t, o.s || 0) * .5], lean: rad(o.lean ?? 5), tilt: rad(o.tilt ?? 0), look: o.look === undefined ? undefined : rad(o.look), lN: {p: o.pN || [14, -9]}, lF: {p: o.pF || [-16, -9]}, aN: o.aN || {a: [8, 26]}, aF: o.aF || {a: [2, 30]}});

// ---------- cocina ----------
const cocinaFondo = () => layer('cocina', 1300, H, (c, w) => {
  c.fillStyle = lg(c, 0, 0, 0, 1235, [[0, '#1a110d'], [.35, '#4a321f'], [.7, '#7a5637'], [1, '#6a4a30']]); c.fillRect(0, 0, w, 1235);
  c.globalAlpha = .1; for (let x = 0; x < w; x += 92) {c.fillStyle = '#000'; c.fillRect(x, 0, 3, 1235);} c.globalAlpha = 1;
  c.fillStyle = lg(c, 0, 980, 0, 1235, [[0, '#4a3222'], [1, '#3b271b']]); c.fillRect(0, 985, w, 250); c.fillStyle = '#5d412c'; c.fillRect(0, 975, w, 14); c.fillStyle = 'rgba(0,0,0,.4)'; c.fillRect(0, 989, w, 5);
  c.fillStyle = lg(c, 0, 1235, 0, H, [[0, '#5b3c27'], [.4, '#33211a'], [1, '#0c0809']]); c.fillRect(0, 1235, w, H - 1235); c.fillStyle = '#26180f'; c.fillRect(0, 1228, w, 12);
  c.strokeStyle = 'rgba(0,0,0,.28)'; c.lineWidth = 3; for (let i = -12; i <= 12; i++) {c.beginPath(); c.moveTo(540 + i * 95, 1240); c.lineTo(540 + i * 330, H); c.stroke();} for (const y of [1282, 1345, 1440, 1590]) {c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke();}
  // ventana
  box(c, 52, 690, 226, 262, 4, '#0f1c44', 0); c.fillStyle = lg(c, 0, 690, 0, 950, [[0, '#0b1537'], [1, '#22427f']]); c.fillRect(52, 690, 226, 262);
  for (let i = 0; i < 26; i++) circ(c, 60 + hash(i, 5) * 210, 700 + hash(i, 6) * 140, .8 + hash(i, 7) * 1.4, 'rgba(255,255,255,.8)');
  glow(c, 214, 752, 90, '190,210,255', .7); circ(c, 214, 752, 21, '#f7f5e8');
  for (let i = 0; i < 7; i++) {const h = 50 + hash(i, 9) * 80; c.fillStyle = '#0a1230'; c.fillRect(52 + i * 33, 952 - h, 31, h); for (let j = 0; j < 6; j++) if (hash(i * 9 + j, 3) > .55) {c.fillStyle = 'rgba(255,214,120,.75)'; c.fillRect(58 + i * 33 + (j % 2) * 12, 960 - h + Math.floor(j / 2) * 20, 5, 7);}}
  c.strokeStyle = '#3c2618'; c.lineWidth = 12; c.strokeRect(52, 690, 226, 262); c.lineWidth = 7; c.beginPath(); c.moveTo(165, 690); c.lineTo(165, 952); c.moveTo(52, 820); c.lineTo(278, 820); c.stroke();
  for (const [x, s] of [[26, 1], [304, -1]]) {poly(c, [[x, 672], [x + s * 74, 672], [x + s * 58, 800], [x + s * 66, 968], [x - s * 8, 968]], lg(c, x, 0, x + s * 74, 0, [[0, '#7c3022'], [.5, '#a8452f'], [1, '#6f2a1e']]), 5); for (const k of [18, 38, 56]) line(c, [[x + s * k, 680], [x + s * k * .8, 960]], 3, 'rgba(0,0,0,.22)');} line(c, [[8, 672], [322, 672]], 10, '#2a1a10');
  // reloj, dibujos del niño
  circ(c, 520, 742, 37, '#f6efe0', 6, '#7a4a24'); for (let i = 0; i < 12; i++) line(c, [[520 + Math.sin(i * TAU / 12) * 29, 742 + Math.cos(i * TAU / 12) * 29], [520 + Math.sin(i * TAU / 12) * 32, 742 + Math.cos(i * TAU / 12) * 32]], 2, '#6b4a30'); line(c, [[520, 742], [511, 725]], 5, '#3a2618'); line(c, [[520, 742], [526, 716]], 3.4, '#3a2618');
  const hoja = (x, y, r, f) => {c.save(); c.translate(x, y); c.rotate(r); c.shadowColor = 'rgba(0,0,0,.4)'; c.shadowBlur = 10; c.shadowOffsetY = 5; c.fillStyle = '#f5efe2'; c.fillRect(-42, -52, 84, 104); c.shadowColor = 'transparent'; f(); circ(c, 0, -46, 4, '#d4483a'); c.restore();};
  hoja(402, 838, -.05, () => {circ(c, 24, -24, 10, '#f6c231'); circ(c, -10, -14, 9, null, 3.4, '#d9473a'); line(c, [[-10, -5], [-10, 20]], 3.4, '#d9473a'); line(c, [[-26, 4], [6, 2]], 3.4, '#d9473a'); line(c, [[-22, 40], [-10, 20], [4, 40]], 3.4, '#d9473a'); line(c, [[-18, -18], [-32, -10]], 3, '#d9473a');});
  hoja(650, 846, .06, () => {poly(c, [[-24, 2], [0, -26], [24, 2]], '#f0a32e'); c.fillStyle = '#a9c4e6'; c.fillRect(-18, 2, 36, 28); c.fillStyle = '#7a4a24'; c.fillRect(-5, 12, 10, 18);});
  // mueble y fregadero
  box(c, -30, 1010, 262, 228, 2, lg(c, 0, 1010, 0, 1238, [[0, '#6b4730'], [1, '#4a2f20']]), 5); for (const x of [6, 122]) {box(c, x, 1046, 98, 172, 4, '#5a3a27', 4, '#2c1b12'); circ(c, x + (x < 100 ? 84 : 14), 1130, 5, '#c9a063');} box(c, -40, 990, 288, 26, 4, lg(c, 0, 990, 0, 1016, [[0, '#b08158'], [1, '#7c5537']]), 5);
  line(c, [[160, 988], [160, 938], [128, 938], [128, 954]], 15, INK); line(c, [[160, 988], [160, 938], [128, 938], [128, 954]], 7, '#c5ccd6'); for (let i = 0; i < 4; i++) box(c, 24, 976 - i * 10, 70, 11, 5, '#f1ece2', 3);
});
const percha = () => layer('percha', 400, 200, c => {box(c, 10, 30, 380, 30, 5, lg(c, 0, 30, 0, 60, [[0, '#8a5c38'], [1, '#5c3a22']]), 5); for (const x of [60, 170, 290]) {line(c, [[x, 44], [x, 74], [x + 18, 74], [x + 20, 62]], 11, INK); line(c, [[x, 44], [x, 74], [x + 18, 74], [x + 20, 62]], 5, '#d2a146');}});
const chaqueta = (c, x, y, s, rot = 0) => {c.save(); c.translate(x, y); c.scale(s, s); c.rotate(rot);
  for (const k of [-1, 1]) poly(c, [[k * 40, 14], [k * 74, 46], [k * 88, 214], [k * 56, 220], [k * 44, 90]], lg(c, k * 40, 0, k * 88, 0, [[0, '#d9d4c8'], [1, '#f6f1e6']]), 5);
  for (const k of [-1, 1]) poly(c, [[k * 88, 200], [k * 56, 206], [k * 56, 224], [k * 90, 218]], '#f0a52a', 4);
  poly(c, [[-22, 0], [22, 0], [50, 20], [56, 226], [-56, 226], [-50, 20]], lg(c, -56, 0, 56, 0, [[0, '#263a74'], [.5, '#3553a0'], [1, '#22356b']]), 5); c.fillStyle = '#f0a52a'; c.fillRect(-54, 206, 108, 18); c.strokeStyle = INK; c.lineWidth = 4; c.strokeRect(-56, 206, 112, 20); line(c, [[0, 10], [0, 204]], 4, '#17244d'); for (const yy of [50, 90, 130, 170]) circ(c, 7, yy, 4, '#f3e6c0'); poly(c, [[-22, 0], [22, 0], [0, 26]], '#f0a52a', 4); txt(c, 'C', -27, 72, 38, '#f0a52a', {w: 900}); c.restore();};
const lampara = (c, sw) => {c.save(); c.translate(560, 0); c.rotate(sw); line(c, [[0, -40], [0, 560]], 5, '#1b120c'); poly(c, [[-26, 552], [26, 552], [70, 622], [-70, 622]], lg(c, -70, 0, 70, 0, [[0, '#a35d2a'], [.5, '#f0b468'], [1, '#a35d2a']]), 5); ell(c, 0, 624, 66, 9, '#fff3cc'); c.restore();};
const mesa = (c, t, plato = 1) => {
  for (const x of [452, 700]) box(c, x, 1112, 17, 146, 3, '#6e472c', 4.5); box(c, 418, 1092, 326, 24, 7, lg(c, 0, 1092, 0, 1116, [[0, '#b27a49'], [1, '#7f5432']]), 5);
  if (plato) {const x = 602, y = 1090; ell(c, x, y - 1, 60, 10, INK); ell(c, x, y - 3, 55, 7.5, '#f7f4ee'); c.beginPath(); c.arc(x - 5, y - 6, 27, Math.PI, TAU); c.closePath(); c.fillStyle = lg(c, 0, y - 34, 0, y, [[0, '#ffbe58'], [1, '#d97d24']]); c.fill(); c.lineWidth = 4.5; c.strokeStyle = INK; c.stroke(); circ(c, x + 32, y - 12, 9, '#6fae4c', 4); circ(c, x + 19, y - 9, 6, '#d9473a', 3.4);
    for (let i = 0; i < 3; i++) {const p = []; for (let k = 0; k < 9; k++) p.push([x - 20 + i * 18 + Math.sin(k * .8 - t * 2.4 + i * 2) * (3 + k), y - 46 - k * 9]); for (let k = 0; k < 8; k++) line(c, [p[k], p[k + 1]], 7 - k * .5, `rgba(255,240,215,${.17 * Math.sin((k + .6) / 8 * Math.PI)})`);}}
};
const silla = (c, x) => {box(c, x - 6, 960, 15, 298, 5, '#7a5133', 4.5); box(c, x - 2, 1128, 92, 17, 5, '#92623c', 4.5); box(c, x + 70, 1140, 14, 118, 4, '#7a5133', 4.5); box(c, x - 12, 956, 27, 62, 9, '#a06d44', 4.5);};
const luzCocina = c => lg(c, 0, 640, 0, 1280, [[0, 'rgba(255,196,110,.16)'], [.55, 'rgba(120,60,20,.12)'], [1, 'rgba(30,14,20,.42)']]);
/** m, h: función que pinta a la madre y al hijo; el resto es decorado. */
const cocina = (c, t, o) => {
  c.drawImage(cocinaFondo(), 0, 0); c.drawImage(percha(), 838, 796);
  if (o.medalla) {const s = Math.sin(t * 3.1) * .06 * Math.exp(-(t - 31) * .5); c.save(); c.translate(1016, 868); c.rotate(s); c.save(); medalla(c, 0, 0, .3); c.restore(); c.restore(); glow(c, 1016, 990, 90, '255,206,90', .3 + .12 * Math.sin(t * 2.3));}
  if (o.chaqueta) {line(c, [[1008, 1070], [1008, 1126]], 13, INK); line(c, [[1008, 1070], [1008, 1124]], 7, RED); chaqueta(c, 1008, 866, 1.02, o.jr || 0);}
  c.save(); c.globalCompositeOperation = 'screen'; poly(c, [[500, 622], [620, 622], [930, 1236], [190, 1236]], lg(c, 0, 622, 0, 1236, [[0, 'rgba(255,196,104,.42)'], [1, 'rgba(255,170,80,.05)']])); c.restore();
  silla(c, 372); if (o.detras) o.detras(); mesa(c, t); if (o.m) o.m(); if (o.h) o.h();
  lampara(c, Math.sin(t * 1.1) * .012); glow(c, 560, 640, 430, '255,178,84', .5 + .02 * Math.sin(t * 9)); glow(c, 560, 636, 120, '255,236,180', .75);
  for (let i = 0; i < 22; i++) {const x = 260 + hash(i, 1) * 620 + Math.sin(t * .4 + i) * 26, y = 640 + mod(hash(i, 2) * 560 - t * 9, 560); circ(c, x, y, 1.2 + hash(i, 3) * 1.8, `rgba(255,226,170,${.12 + .28 * hash(i, 4)})`);}
};
const S0 = 1.86;
const E1 = (c, t) => { // «Tú no sabes lo que es difícil» / «Eres solo mi mamá»
  cam(c, 1 + .10 * ss(1.6, 4.2, t), 560, 1010, 540, 1000);
  const friega = 1 - ss(2.35, 2.75, t), baja = ss(2.45, 3.3, t), g = Math.sin(t * 9) * 5 * friega, g2 = Math.cos(t * 9) * 5 * friega, gest = (a, b) => ss(a, a + .16, t) * (1 - ss(b - .25, b, t));
  const g1 = gest(.15, 2.0), gg = gest(2.3, 4.6), em = Math.sin(t * 11) * 6;
  cocina(c, t, {chaqueta: 1,
    m: () => actor(c, 300, GY, S0, q => fig(q, solve(parado(t, {lean: 12 + baja * 4, h: 121, tilt: 6 + baja * 13, look: 10 + baja * 24, aN: {h: [64 + g * (1 - baja), -132 + g2 + baja * 9], s: -1}, aF: {h: [70 - g * (1 - baja), -126 - g2 + baja * 8], s: -1}})), MAMA, {t, hair: {hang: .16 - baja * .3, pull: s => .22 * Math.exp(-Math.pow((s - 2.75) / .22, 2)) - .12 * Math.exp(-Math.pow((s - 3.2) / .25, 2))}}), {flip: 1, luz: luzCocina}),
    h: () => actor(c, 800, GY, S0, q => fig(q, solve(parado(t, {s: 2, lean: 3 + 7 * Math.max(g1, gg), tilt: 2 + em * .25 * Math.max(g1, gg), look: 4, aN: {h: mix2([-14, -120], [66 + em * .8, -166 - em], Math.max(g1, gg * .35)), s: -1}, aF: {h: mix2([-10, -118], [58 - em * .5, -190 + em], gg), s: -1}})), HIJO, {t}), {flip: 1, luz: luzCocina})});
  globo(c, 'Tú no sabes\nlo que es difícil.', 716, 600, 770, 716, back(.12, .38, t) * (1 - ss(1.98, 2.12, t)));
  globo(c, 'Eres solo mi mamá.', 690, 622, 770, 716, back(2.3, 2.52, t) * (1 - ss(4.6, 4.7, t)));
};

// ---------- estadio ----------
const gradas = v => (c, w, h) => {c.fillStyle = lg(c, 0, 0, 0, h, [[0, '#4a1f33'], [1, '#2c1428']]); c.fillRect(0, 0, w, h); const cs = ['#f6cf8a', '#ea5a3c', '#f2b13a', '#c98fa0', '#fbe6c4', '#8c4a63', '#8c4a63', '#a85e6e']; for (let r = 0; r < 7; r++) for (let i = 0; i < 60; i++) {const s = r * 97 + i, x = i * w / 60 + (r % 2) * 9, y = 18 + r * 27 + (hash(s, 5) > .5 ? 1 : -1) * v * 3.4 * hash(s, 6); circ(c, x, y + 9, 9.5, shade(cs[Math.floor(hash(s, 2) * 8)], -.45)); circ(c, x, y, 7.6, cs[Math.floor(hash(s) * 8)]);}};
const estadio = (c, d, t, o = {}) => {
  c.fillStyle = lg(c, 0, 0, 0, 1000, [[0, '#160d1f'], [.25, '#4a2036'], [.55, '#c4472c'], [.78, '#f58a35'], [1, '#ffd56a']]); c.fillRect(-300, -300, W + 600, 1100 + 600);
  const sx = 830 - d * .012; glow(c, sx, 720, 620, '255,170,70', .75); glow(c, sx, 720, 260, '255,232,150', .9); circ(c, sx, 720, 58, '#fff6cf');
  tile(c, 'nubes1', 1500, 420, 250, d * .02 + 200, (q, w) => {for (let i = 0; i < 9; i++) {const x = 90 + i * 150, y = 60 + hash(i, 1) * 290, r = 90 + hash(i, 2) * 130; q.fillStyle = `rgba(255,${120 + hash(i, 3) * 60},90,.16)`; for (let k = 0; k < 5; k++) {q.beginPath(); q.ellipse(x + (k - 2) * r * .42, y + hash(k, i) * 16, r * .5, r * .1, 0, 0, TAU); q.fill();}}});
  tile(c, 'focos', 1240, 520, 372, d * .1 + 700, q => {q.fillStyle = '#160f1c'; q.fillRect(296, 60, 10, 470); box(q, 236, 14, 130, 66, 6, '#241a2a', 5); for (let i = 0; i < 8; i++) {const x = 254 + (i % 4) * 31, y = 32 + Math.floor(i / 4) * 30; glow(q, x, y, 34, '255,240,200', .5); circ(q, x, y, 11, '#fff7df');}});
  const v = Math.floor(t * 9) % 2; tile(c, 'gr' + v, 1320, 204, 800, d * .2, gradas(v ? 1 : -1));
  for (let i = 0; i < 5; i++) {const k = mod(t * 2.3 + hash(i, 8), 1); if (k < .22) glow(c, mod(hash(i + Math.floor(t * 2.3 + hash(i, 8)) * 7, 1) * W, W), 830 + hash(i, 3) * 130, 46, '255,255,255', .9 * Math.sin(k / .22 * Math.PI));}
  tile(c, 'valla', 960, 40, 1000, d * .5, q => {const k = ['#f2ece2', '#2c4f98', '#f2ece2', '#c43a2c']; for (let i = 0; i < 8; i++) {q.fillStyle = k[i % 4]; q.fillRect(i * 120, 0, 120, 32);} q.fillStyle = 'rgba(0,0,0,.35)'; q.fillRect(0, 26, 960, 10); q.fillStyle = 'rgba(255,255,255,.35)'; q.fillRect(0, 0, 960, 4);});
  c.fillStyle = lg(c, 0, 1034, 0, H, [[0, '#d8602f'], [.3, '#b8431f'], [.65, '#6e2417'], [1, '#1d0a0d']]); c.fillRect(-300, 1034, W + 600, H);
  const ys = o.ys || [1058, 1110, 1186, 1292, 1436, 1640], sc = [.62, .72, .86, 1, 1.35, 1.8]; ys.forEach((y, i) => {c.fillStyle = `rgba(255,228,204,${.85 - i * .07})`; c.fillRect(-300, y, W + 600, 3 + i * 1.3);
    tile(c, 'mota' + i, 1400, 60, y + 14, d * sc[i], q => {for (let k = 0; k < 16; k++) {q.fillStyle = k % 2 ? 'rgba(255,190,150,.16)' : 'rgba(40,0,0,.16)'; q.beginPath(); q.ellipse(hash(k, i) * 1340 + 30, 6 + hash(k, i + 9) * 44, 16 + hash(k, 4) * 46, 2 + hash(k, 6) * 2.5, 0, 0, TAU); q.fill();}});});
};
const luzSol = c => lg(c, 200, 700, 1000, 1250, [[0, 'rgba(70,10,50,.30)'], [.55, 'rgba(255,120,50,.10)'], [1, 'rgba(255,214,120,.24)']]);
const RIV = [{top: '#2f63ad', legs: '#27467f', hair: '#7a4d2a', tails: 0, jersey: 0, skin: '#f1dfdc'}, {top: '#2b8a68', legs: '#1e6650', hair: '#1e1a24', tails: 0, skin: '#ead7dd'}];
// las rivales llevan una coleta sencilla sin lazo
const cola = (len, col, ph) => (c, J, t, w) => {const a = [J.hd[0] - 28, J.hd[1] - 10], p = mechon(...a, len, t, w, ph, {amp: .8}); for (const [e, k] of [[8, INK], [0, col]]) for (let i = 0; i < p.length - 1; i++) {const u = i / 22; line(c, [p[i], p[i + 1]], 15 * (1 - .75 * u) + e, k);}};
const rival = (c, x, gy, S, i, J, t, w) => actor(c, x, gy, S, q => fig(q, J, RIV[i], {t, w, behind: (k, j) => cola(74, RIV[i].hair, i * 2)(k, j, t, w)}), {luz: luzSol, sombra: .35});
const TACO = {hip: [-26, -78], lean: rad(66), tilt: rad(-24), look: rad(22), lN: {p: [6, -9], ft: 88}, lF: {p: [-92, -12], ft: 40}, aN: {h: [66, -10], s: -1}, aF: {h: [76, -10], s: -1}};
const LISTA = {...TACO, hip: [-16, -118], lean: rad(84), tilt: rad(-46), look: rad(14)};
const DISP = 5.06;
const E2 = (c, t) => { // tacos → disparo → carrera → meta
  const run0 = ss(DISP, DISP + .5, t), d = t < DISP ? 0 : VEL * 1.95 * (t - DISP - .25 * (1 - Math.exp(-(t - DISP) * 4))), fin = 6.82, kf = ss(fin + .05, fin + .5, t);
  const slow = t > fin ? VEL * 1.95 * ((t - fin) - .5 * .55 * Math.exp(0) * 0) : 0; const dd = t < fin ? d : (VEL * 1.95 * (fin - DISP - .25)) + VEL * 1.95 * .28 * (1 - Math.exp(-(t - fin) / .28));
  cam(c, t < DISP ? 1.08 + .26 * ss(4.1, DISP, t) : lerp(1.24, RS / 1.95, out(DISP, DISP + .4, t)), 540, 1100, 540, 1100);
  estadio(c, dd, t);
  const w = s => t < 0 ? 0 : ss(DISP + .02, DISP + .3, s) * (1 - .72 * ss(fin + .1, fin + .75, s)), set = ss(4.62, 4.86, t), sale = out(DISP, DISP + .22, t);
  const base = mixJ(solve(TACO), solve(LISTA), set), p = fase(t - DISP + D - .2), R = (q, o) => t < DISP ? base : mixJ(base, solve(run(q, o)), sale);
  if (t > DISP) {rival(c, 250 - 130 * run0 - 40 * ss(6, 6.9, t) - 200 * kf, 1150, 1.6, 0, R(p + .3), t, w); rival(c, 610 - 210 * out(DISP + .2, 6.5, t) - 250 * kf, 1180, 1.68, 1, R(p + .62), t + .3, w);}
  else {rival(c, 220, 1150, 1.6, 0, base, t, w); rival(c, 760, 1180, 1.66, 1, base, t + .3, w);}
  // cinta de meta
  const xm = 610 + (fin - t) * VEL * 1.95; if (t < fin + .02 && xm < 1300) {for (const [x, y] of [[xm + 26, 1130], [xm - 14, 1290]]) {line(c, [[x, y], [x, y - 330]], 16, INK); line(c, [[x, y], [x, y - 330]], 9, '#f6f2ea');} line(c, [[xm - 14, 985], [xm + 26, 835]], 12, INK); line(c, [[xm - 14, 985], [xm + 26, 835]], 7, RED);}
  const corre = run(p, {}), gana = {hip: [0, -122 - 5 * Math.abs(Math.sin((t - fin) * 9))], lean: rad(-9), tilt: rad(-14), look: rad(-16), lN: {p: [26, -9]}, lF: {p: [-24, -9]}, aN: {a: [150 + 5 * Math.sin(t * 16), 158]}, aF: {a: [-160 - 5 * Math.sin(t * 16), -168]}};
  const J = t < DISP ? base : mixJ(R(p), solve(gana), kf);
  if (t > DISP) pisadas(c, t - DISP + D - .2, 520, GY + 8, 1.95, '232,130,86', kf > .4 ? 60 : 1500, D - .1);
  J.ha = lerp(J.ha, HA, (t < DISP ? 0 : sale) * (1 - kf)); actor(c, 510 + 20 * run0, GY, 1.95, q => fig(q, J, JOVEN, {t, w, over: (k, j) => {if (t < fin) return; for (const s of [-1, 1]) {const a = [j.sh[0] + 10, j.sh[1] + 42], p2 = mechon(a[0], a[1] + s * 7, 150, t, z => .9 * (1 - .6 * ss(fin + .2, fin + 1, z)), s * 1.5, {amp: .9}); line(k, p2, 13, INK); line(k, p2, 7, RED);} line(k, [[j.sh[0] - 14, j.sh[1] + 42], [j.sh[0] + 28, j.sh[1] + 42]], 13, INK); line(k, [[j.sh[0] - 14, j.sh[1] + 42], [j.sh[0] + 28, j.sh[1] + 42]], 7, RED);}}), {luz: luzSol});
  if (t > fin) confeti(c, t - fin, 80);
};
const confeti = (c, a, N) => {const k = ['#ffd34d', '#ff5a40', '#fff', '#6fb4ff', '#f58ab0']; for (let i = 0; i < N; i++) {const v = 500 + 900 * hash(i, 1), g = -1.2 - .9 * (hash(i, 2) - .5) * 2, x = 540 + (hash(i, 6) - .5) * 900 + Math.cos(g) * v * (1 - Math.exp(-a * 2)) * .35, y = 1230 + Math.sin(g) * v * (1 - Math.exp(-a * 2.4)) * .7 + 200 * a * a; c.save(); c.translate(x, y); c.rotate(a * 9 * (hash(i, 3) - .5) + i); c.scale(1, Math.cos(a * 12 + i)); c.fillStyle = k[i % 5]; c.globalAlpha = .9; c.fillRect(-7, -4, 14, 8); c.restore();}};

// ---------- cuarto de noche ----------
const carta = (c, x, y, s, r = 0) => {c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); c.shadowColor = 'rgba(0,0,0,.35)'; c.shadowBlur = 12; c.shadowOffsetY = 6; c.fillStyle = '#fbf7ec'; c.fillRect(-60, -80, 120, 160); c.shadowColor = 'transparent'; c.strokeStyle = INK; c.lineWidth = 4 / Math.max(.5, s); c.strokeRect(-60, -80, 120, 160); txt(c, 'BECA', 0, -56, 23, '#cf3a2c', {w: 800}); txt(c, 'COMPLETA', 0, -35, 16.5, '#cf3a2c', {w: 800}); for (let i = 0; i < 7; i++) line(c, [[-44, -12 + i * 12], [i === 6 ? 4 : 44 - hash(i, 4) * 14, -12 + i * 12]], 2.6, '#9aa0b4'); circ(c, 34, 62, 9, '#e0a63a'); c.restore();};
const cuartoFondo = () => layer('cuarto', W, H, c => {
  c.fillStyle = lg(c, 0, 0, 0, 1235, [[0, '#070a1c'], [.5, '#16224c'], [1, '#22336a']]); c.fillRect(0, 0, W, 1235); c.fillStyle = lg(c, 0, 1235, 0, H, [[0, '#1b2a5a'], [.4, '#0e1636'], [1, '#04060f']]); c.fillRect(0, 1235, W, H); c.fillStyle = '#0d1432'; c.fillRect(0, 1224, W, 14);
  c.globalAlpha = .06; c.fillStyle = '#fff'; for (let x = 30; x < W; x += 76) for (let y = 380; y < 1200; y += 76) circ(c, x + (Math.floor(y / 76) % 2) * 38, y, 5, '#fff'); c.globalAlpha = 1;
  c.fillStyle = lg(c, 0, 640, 0, 930, [[0, '#1c3b86'], [1, '#3e74c6']]); c.fillRect(600, 640, 290, 290); for (let i = 0; i < 22; i++) circ(c, 612 + hash(i) * 264, 652 + hash(i, 2) * 200, .8 + hash(i, 3) * 1.7, 'rgba(255,255,255,.85)'); glow(c, 812, 716, 130, '200,220,255', .8); circ(c, 812, 716, 27, '#fbf8ea');
  c.strokeStyle = '#0c1330'; c.lineWidth = 15; c.strokeRect(600, 640, 290, 290); c.lineWidth = 8; c.beginPath(); c.moveTo(745, 640); c.lineTo(745, 930); c.moveTo(600, 785); c.lineTo(890, 785); c.stroke();
  for (const [x, y, r] of [[250, 690, -.04], [390, 670, .05]]) {c.save(); c.translate(x, y); c.rotate(r); c.fillStyle = '#d8dcec'; c.fillRect(-44, -58, 88, 116); circ(c, 0, -18, 9, '#8b5a3a'); line(c, [[0, -8], [4, 14], [-14, 34]], 6, '#c5553a'); line(c, [[4, 14], [20, 30]], 6, '#c5553a'); line(c, [[-14, -4], [14, 6]], 5, '#c5553a'); c.restore();}
  c.save(); c.globalCompositeOperation = 'screen'; poly(c, [[600, 930], [890, 930], [800, 1500], [330, 1500]], lg(c, 0, 930, 0, 1500, [[0, 'rgba(110,150,240,.22)'], [1, 'rgba(110,150,240,0)']])); c.restore();
});
const NOCHE = {top: '#7fa3dc', sleeve: '#8fb1e6', legs: '#4a5e9c', tails: true, edad: -1};
const luzLuna = c => lg(c, 150, 800, 900, 1250, [[0, 'rgba(255,170,80,.16)'], [.4, 'rgba(20,30,100,.20)'], [1, 'rgba(60,100,210,.26)']]);
const E3 = (c, t) => { // la beca y la cuna
  cam(c, 1 + .06 * ss(7.7, 9.6, t), 560, 1050, 540, 1050); c.drawImage(cuartoFondo(), 0, 0);
  box(c, 40, 1120, 250, 20, 5, '#6b4a34', 5); for (const x of [58, 254]) box(c, x, 1138, 16, 120, 3, '#54382a', 4.5); box(c, 106, 1094, 50, 26, 6, '#2c4f98', 4.5); poly(c, [[96, 1040], [168, 1040], [186, 1088], [78, 1088]], '#f5a742', 5); 
  const up = ss(8.62, 9.02, t), deja = ss(8.5, 8.75, t), paso = ss(8.95, 9.6, t), llora = Math.sin(t * 34);
  box(c, 330, 1160, 100, 18, 5, '#7a5133', 4.5); for (const x of [342, 404]) box(c, x, 1176, 14, 82, 3, '#5e3e28', 4.5);
  if (deja >= 1) carta(c, 246, 1100, .55, 1.4);
  // cuna
  const kx = 800, cuna = f => {if (!f) {box(c, kx - 125, 1172, 250, 16, 4, '#8a6a4a', 4.5); box(c, kx - 122, 1154, 244, 24, 10, '#dfe4f4', 4.5);} else {for (let i = 0; i <= 7; i++) box(c, kx - 125 + i * 34, 1066, 12, 160, 4, '#d9b88c', 4); box(c, kx - 140, 1054, 282, 18, 8, '#ecca9c', 5); box(c, kx - 140, 1216, 282, 16, 6, '#c7a274', 5); for (const x of [kx - 132, kx + 118]) circ(c, x + 6, 1246, 12, '#3b2a24', 4.5);}}; cuna(0);
  c.save(); c.translate(kx, 1138 + llora * 2.5); c.rotate(.06 * llora); limb(c, [[-32, 6], [66, 10]], 44, '#f5b02e'); circ(c, -58, 0, 27, '#fdfdff', 4.5); gorro(c, -58, 0, 27, -1.2, '#f5b02e'); limb(c, [[-20, -6], [-8, -34 - 8 * llora]], 12, '#f5b02e'); c.restore(); cuna(1);
  for (let i = 0; i < 3; i++) {const k = mod(t * 2.2 + i / 3, 1); c.strokeStyle = `rgba(220,232,255,${.75 * (1 - k)})`; c.lineWidth = 5; c.lineCap = 'round'; c.beginPath(); c.arc(kx - 58, 1100, 44 + k * 74, -2.25, -.95); c.stroke();}
  const s = {hip: [-10, -76], lean: rad(9), tilt: rad(14), look: rad(24), lN: {p: [54, -9]}, lF: {p: [44, -9]}, aN: {h: [66, -122], s: -1}, aF: {h: [70, -112], s: -1}}, pz = Math.sin(t * 11) * (paso > 0 && paso < 1 ? 1 : 0), de = {hip: [18, -124], lean: rad(9), tilt: rad(6), look: rad(16), lN: {p: [38 + 26 * pz, -9 - 6 * Math.max(0, pz)]}, lF: {p: [8 - 26 * pz, -9 - 6 * Math.max(0, -pz)]}, aN: {h: [58, -140], s: -1}, aF: {h: [66, -132], s: -1}}, lado = {...s, aN: {h: [-58, -86], s: 1}, lean: rad(-4), look: rad(-8)};
  const J = t < 8.76 ? mixJ(solve(s), solve(lado), deja) : mixJ(solve(lado), solve(de), up);
  actor(c, 390 + 150 * paso, GY, 1.8, q => fig(q, J, NOCHE, {t, front: (k, j) => {if (deja < 1) carta(k, j.aN[1][0] + 4, j.aN[1][1] - 26, .56, .08 + deja * 1.2);}, hair: {hang: .1, pull: z => .3 * (ss(8.6, 8.9, z) - ss(8.95, 9.4, z))}}), {luz: luzLuna});
  glow(c, 132, 1080, 420, '255,170,80', .55); glow(c, 132, 1086, 130, '255,226,160', .6);
};
const E4 = (c, t) => { // él se va y la puerta se cierra
  const T = 10.5, cierra = inn(10.02, T, t), ab = 1 - cierra, sh = t > T ? Math.exp(-(t - T) * 7) * Math.sin((t - T) * 70) * 13 : 0;
  c.save(); cam(c, 1 + .12 * ss(9.6, 11.1, t), 480, 1060, 510 + sh, 1060 + sh * .5);
  c.fillStyle = lg(c, 0, 0, 0, 1235, [[0, '#05060f'], [.6, '#141a38'], [1, '#1c2348']]); c.fillRect(-90, -100, 1300, 1335); c.fillStyle = lg(c, 0, 1235, 0, H, [[0, '#171d3d'], [.5, '#0a0d20'], [1, '#030409']]); c.fillRect(-90, 1235, 1300, 900); c.fillStyle = '#090c1e'; c.fillRect(-90, 1226, 1300, 12);
  const x0 = 640, x1 = 900, y0 = 742;
  c.save(); c.beginPath(); c.rect(x0, y0, x1 - x0, GY - 20 - y0); c.clip(); c.fillStyle = lg(c, 0, y0, 0, 1240, [[0, '#8fc3ee'], [.7, '#e6f4ff'], [1, '#ffffff']]); c.fillRect(x0, y0, 300, 520); 
  const ex = 760 + 210 * ss(9.62, 10.35, t), pp = (t - 9.6) * 1.7, m = Math.sin(pp * TAU); c.save(); c.translate(ex, 1240); c.scale(1.62, 1.62); const JJ = solve({hip: [0, -122], lean: rad(5), lN: {p: [34 * m, -9 - 14 * Math.max(0, Math.cos(pp * TAU))], ft: 90}, lF: {p: [-34 * m, -9 - 14 * Math.max(0, -Math.cos(pp * TAU))], ft: 90}, aN: {a: [6 - 8 * m, 14 - 8 * m]}, aF: {a: [18 * m, 24 + 18 * m]}}); box(c, JJ.aN[1][0] - 34, JJ.aN[1][1] + 6, 68, 48, 6, '#131a34', 0); fig(c, JJ, {top: '#1a2342', legs: '#1a2342'}, {t, sil: '#1a2342'}); c.fillStyle = '#1a2342'; c.beginPath(); c.arc(JJ.hd[0], JJ.hd[1] - 4, 36, Math.PI, TAU); c.fill(); c.fillRect(JJ.hd[0], JJ.hd[1] - 9, 52, 8); c.restore(); c.restore();
  c.strokeStyle = '#2b2030'; c.lineWidth = 20; c.strokeRect(x0 - 8, y0 - 8, x1 - x0 + 16, 1240 - y0 + 8);
  if (ab > .002) {c.save(); c.globalCompositeOperation = 'screen'; const wx = (x1 - x0) * ab; poly(c, [[x0, 1238], [x0 + wx, 1238], [x0 - 130 + wx * 1.15, 1620], [x0 - 560, 1620]], lg(c, 0, 1238, 0, 1620, [[0, `rgba(170,214,255,${.62 * ab})`], [1, 'rgba(130,180,255,0)']])); poly(c, [[x0, y0], [x0, 1238], [-60, 1238], [-60, 300]], lg(c, x0, 0, 0, 0, [[0, `rgba(130,180,255,${.24 * ab})`], [1, 'rgba(110,160,255,0)']])); c.restore();}
  // hoja de la puerta: gira cerrándose hacia la izquierda
  const wl = (x1 - x0) * cierra + 34 * ab, sk = 46 * ab * (1 - ab) * 4 * .5 + 20 * ab; poly(c, [[x1, y0], [x1 - wl, y0 - sk + (ab < .01 ? 0 : 0)], [x1 - wl, 1238 + sk], [x1, 1238]], lg(c, x1 - wl, 0, x1, 0, [[0, '#6a4636'], [1, '#432c28']]), 6); if (cierra > .35) {const k = wl; for (const [a, b] of [[.1, .42], [.52, .92]]) poly(c, [[x1 - k * .86, lerp(y0, 1238, a)], [x1 - k * .14, lerp(y0, 1238, a)], [x1 - k * .14, lerp(y0, 1238, b)], [x1 - k * .86, lerp(y0, 1238, b)]], 'rgba(0,0,0,.16)', 4); circ(c, x1 - k * .88, 1010, 10, '#e2b24a', 4);}
  if (t > T) for (let i = 0; i < 26; i++) {const a = t - T, h1 = hash(i, 1); circ(c, x0 + hash(i, 2) * 262, y0 + 6 + 300 * a * a + 60 * a * h1 + hash(i, 3) * 20, 3 + 3 * h1, `rgba(214,196,190,${.6 * cl(1 - a * 1.7)})`);}
  const tiem = t > T ? Math.exp(-(t - T) * 9) : 0, cae = ss(10.6, 11.05, t);
  actor(c, 330, GY, 1.86, q => fig(q, solve(parado(t, {lean: 3 - 4 * tiem + 5 * cae, tilt: 12 * cae - 6 * tiem, look: 5 + 24 * cae, aN: {h: [48, -146], s: -1}, aF: {h: [54, -138], s: -1}})), NOCHE, {t, over: (k, j) => {const x = j.aN[1][0] - 4, y = j.aN[1][1] - 20; limb(k, [[x - 34, y + 8], [x + 6, y - 3]], 32, '#f5b02e'); circ(k, x - 12, y + 16, 11.5, '#fdfdff', 4); circ(k, x + 27, y - 15, 21, '#fdfdff', 4.5); gorro(k, x + 27, y - 15, 21, .95, '#f5b02e');}, w: z => .55 * Math.exp(-Math.pow((z - T - .16) / .13, 2)), hair: {hang: .12}}), {luz: q => lg(q, 180, 0, 640, 0, [[0, 'rgba(6,8,40,.55)'], [1, `rgba(170,210,255,${.05 + .3 * ab})`]])});
  c.restore();
};
const E5 = (c, t) => { // fiebre
  cam(c, 1 + .08 * ss(11.1, 12.4, t), 560, 1050, 540, 1050);
  c.fillStyle = lg(c, 0, 0, 0, 1235, [[0, '#080915'], [.6, '#1f2148'], [1, '#2c2b58']]); c.fillRect(-20, -100, 1200, 1340); c.fillStyle = lg(c, 0, 1235, 0, H, [[0, '#231f40'], [.5, '#100e20'], [1, '#040408']]); c.fillRect(-20, 1235, 1200, 800); c.fillStyle = '#0d0c1e'; c.fillRect(-20, 1226, 1200, 12);
  c.fillStyle = lg(c, 0, 740, 0, 950, [[0, '#17326f'], [1, '#2f5aa4']]); c.fillRect(70, 740, 170, 220); c.strokeStyle = '#0c1030'; c.lineWidth = 13; c.strokeRect(70, 740, 170, 220); c.lineWidth = 7; c.beginPath(); c.moveTo(155, 740); c.lineTo(155, 960); c.stroke();
  for (let i = 0; i < 11; i++) {const x = 620 + hash(i, 4) * 270, y = 700 + hash(i, 5) * 200, r = 8 + 8 * hash(i, 6); c.save(); c.translate(x, y); c.rotate(hash(i) * 2); c.globalAlpha = .5 + .4 * Math.sin(t * 3 + i * 2); c.fillStyle = '#f2c95c'; c.beginPath(); for (let k = 0; k < 10; k++) {const a = k * TAU / 10, q = k % 2 ? r * .45 : r; c.lineTo(Math.sin(a) * q, -Math.cos(a) * q);} c.fill(); c.restore();}
  const res = Math.sin(t * 7); glow(c, 800, 1040, 330, '255,84,50', .34 + .1 * res);
  ell(c, 690, 1256, 260, 14, 'rgba(0,0,0,.45)');
  iluminar(c, {x: 690, gy: 1258, S: 1, caja: [440, 940, 500, 330], proyecta: 0}, c => {
    box(c, 890, 960, 22, 298, 6, '#6b4632', 5); box(c, 470, 1072, 20, 186, 6, '#6b4632', 5); box(c, 470, 1150, 436, 44, 8, '#7d543c', 5); box(c, 486, 1114, 408, 42, 12, '#e9e6f2', 5);
    // almohada mullida, apoyada en el cabecero
    c.beginPath(); c.moveTo(738, 1118); c.quadraticCurveTo(722, 1066, 760, 1062); c.quadraticCurveTo(824, 1066, 868, 1036); c.quadraticCurveTo(894, 1030, 890, 1072); c.lineTo(886, 1112); c.quadraticCurveTo(820, 1132, 738, 1118); c.closePath(); c.fillStyle = lg(c, 0, 1036, 0, 1124, [[0, '#ffffff'], [1, '#c9cbe2']]); c.fill(); c.lineWidth = 5; c.strokeStyle = INK; c.stroke();
    // tumbado boca arriba: hombros, cabeza y gorro hacia el cabecero
    limb(c, [[748, 1104], [640, 1112]], 44, '#f5b02e'); const hx = 790, hy = 1076 - res * .8; ell(c, hx + 8, hy + 32, 42, 9, 'rgba(60,60,110,.35)'); circ(c, hx, hy, 35, '#ffdcd2', 5); c.fillStyle = 'rgba(255,90,70,.45)'; c.beginPath(); c.ellipse(hx - 14, hy - 8, 7, 9, .2, 0, TAU); c.fill(); gorro(c, hx, hy, 35, 1.25, '#f5b02e');
    // la almohada cede y tapa la nuca
    c.save(); c.beginPath(); c.moveTo(752, 1122); c.quadraticCurveTo(776, 1096, 808, 1106); c.quadraticCurveTo(844, 1108, 886, 1084); c.lineTo(886, 1116); c.quadraticCurveTo(820, 1132, 752, 1122); c.closePath(); c.fillStyle = '#d6d8ea'; c.fill(); c.restore(); line(c, [[782, 1104], [808, 1106], [836, 1104]], 3.5, 'rgba(30,30,70,.45)');
    // manta hasta la barbilla, con su embozo
    c.beginPath(); c.moveTo(484, 1152); c.quadraticCurveTo(494, 1090 - res * 2, 610, 1078 - res * 4); c.quadraticCurveTo(700, 1062 - res * 4, 752, 1084 - res); c.quadraticCurveTo(772, 1112, 764, 1152); c.closePath(); c.fillStyle = lg(c, 0, 1070, 0, 1150, [[0, '#5f8bd2'], [1, '#395a9c']]); c.fill(); c.lineWidth = 5; c.strokeStyle = INK; c.stroke();
    c.beginPath(); c.moveTo(722, 1070 - res * 2); c.quadraticCurveTo(752, 1072 - res, 758, 1086 - res); c.quadraticCurveTo(774, 1114, 766, 1152); c.lineTo(730, 1152); c.quadraticCurveTo(740, 1108, 722, 1070 - res * 2); c.closePath(); c.fillStyle = '#eef1fa'; c.fill(); c.stroke(); for (const q of [540, 610, 676]) line(c, [[q, 1096 - res * 2], [q - 8, 1140]], 3, 'rgba(20,34,90,.28)');
  });
  for (let i = 0; i < 3; i++) {const p = []; for (let k = 0; k < 8; k++) p.push([770 + i * 24 + Math.sin(k * .9 - t * 5 + i) * 7, 1020 - k * 10]); line(c, p, 4, `rgba(255,140,110,${.34 + .14 * res})`);}
  const toca = ss(11.3, 11.65, t);
  actor(c, 478, GY, 1.86, q => fig(q, mixJ(solve({hip: [-14, -74], lean: rad(12), tilt: rad(6), look: rad(16), lN: {p: [34, -9]}, lF: {p: [-72, -10], ft: 40}, aN: {h: [60, -96], s: -1}, aF: {h: [66, -92], s: -1}}), solve({hip: [2, -78], lean: rad(38), tilt: rad(-4), look: rad(20), lN: {p: [44, -9]}, lF: {p: [-62, -10], ft: 40}, aN: {h: [148, -121], s: -1}, aF: {h: [92, -100], s: -1}}), toca), NOCHE, {t, hair: {hang: .05, pull: z => .35 * Math.exp(-Math.pow((z - 11.6) / .16, 2))}}), {luz: q => lg(q, 300, 0, 800, 0, [[0, 'rgba(20,20,90,.34)'], [1, 'rgba(255,90,50,.22)']])});
  const kb = back(11.62, 11.86, t); if (kb > 0) {c.save(); c.translate(690, 640); c.scale(kb, kb); c.shadowColor = 'rgba(255,60,40,.8)'; c.shadowBlur = 34; box(c, -104, -46, 208, 92, 20, '#170b10', 4, '#ff6a50'); c.shadowColor = 'transparent'; txt(c, '40,1°', 0, 2, 58, '#ff6a50', {w: 700}); c.restore();}
};

// ---------- calle nevada ----------
const casas = q => {q.clearRect(0, 0, 2040, 620); for (let i = 0; i < 6; i++) {const x = i * 340, y = 210 + (i % 2) * 34, w = 330; q.fillStyle = lg(q, 0, y - 120, 0, 600, [[0, '#13214f'], [1, '#22366e']]); q.beginPath(); q.moveTo(x + 14, 620); q.lineTo(x + 14, y); q.lineTo(x + w / 2, y - 118); q.lineTo(x + w - 4, y); q.lineTo(x + w - 4, 620); q.fill(); q.fillStyle = '#0d1838'; q.fillRect(x + w * .68, y - 120, 30, 70); line(q, [[x - 4, y + 12], [x + w / 2, y - 112], [x + w + 14, y + 12]], 19, '#dfeaff'); line(q, [[x - 4, y + 18], [x + w / 2, y - 105], [x + w + 14, y + 18]], 5, '#8fa9dd');
  for (const k of [54, 204]) {const on = hash(i * 3 + k, 2) > .25; if (on) glow(q, x + k + 34, y + 104, 110, '255,206,96', .4); q.fillStyle = on ? '#ffe28a' : '#182a5c'; q.fillRect(x + k, y + 66, 68, 78); q.strokeStyle = '#0d1636'; q.lineWidth = 7; q.strokeRect(x + k, y + 66, 68, 78); q.lineWidth = 5; q.beginPath(); q.moveTo(x + k + 34, y + 66); q.lineTo(x + k + 34, y + 144); q.stroke(); line(q, [[x + k - 5, y + 147], [x + k + 73, y + 147]], 9, '#e8f0ff');}}};
const nieve = (c, d, t, o = {}) => {
  c.fillStyle = lg(c, 0, 0, 0, 1080, [[0, '#040818'], [.4, '#0c1b45'], [1, '#28509a']]); c.fillRect(-300, -300, 1700, 1500);
  tile(c, 'lomas', 1800, 300, 760, d * .06, q => {q.fillStyle = '#152c63'; q.beginPath(); q.moveTo(0, 300); for (let x = 0; x <= 1800; x += 20) q.lineTo(x, 110 + 60 * Math.sin(x / 1800 * TAU * 2) + 34 * Math.sin(x / 1800 * TAU * 5 + 1)); q.lineTo(1800, 300); q.fill();});
  tile(c, 'casas', 2040, 620, 560, d * .3, casas);
  if (o.ext) o.ext();
  tile(c, 'farol', 1180, 900, 380, d * .55 + 380, q => {q.save(); q.globalCompositeOperation = 'source-over'; poly(q, [[560, 226], [640, 226], [900, 790], [330, 790]], lg(q, 0, 226, 0, 790, [[0, 'rgba(255,232,170,.36)'], [1, 'rgba(255,232,170,0)']])); q.restore(); line(q, [[700, 790], [700, 208], [620, 200]], 15, '#0c1230'); poly(q, [[572, 196], [652, 196], [664, 224], [560, 224]], '#0f1738', 4); ell(q, 612, 226, 46, 8, '#fff8dc'); glow(q, 612, 232, 170, '255,232,160', .85, 'source-over');});
  tile(c, 'banco', 1600, 140, 1010, d * .7, q => {q.fillStyle = lg(q, 0, 0, 0, 140, [[0, '#f2f7ff'], [1, '#b9d0f5']]); q.beginPath(); q.moveTo(0, 140); for (let x = 0; x <= 1600; x += 16) q.lineTo(x, 48 + 20 * Math.sin(x / 1600 * TAU * 4) + 12 * Math.sin(x / 1600 * TAU * 9 + 2)); q.lineTo(1600, 140); q.fill();});
  c.fillStyle = lg(c, 0, 1100, 0, H, [[0, '#bcd2f7'], [.22, '#8dabe2'], [.55, '#3c5596'], [.85, '#0c1534'], [1, '#050917']]); c.fillRect(-300, 1100, 1700, 1200);
  tile(c, 'calle', 1700, 460, 1130, d, q => {for (let i = 0; i < 9; i++) {const y = 20 + hash(i, 3) * 400, x = 120 + i * 175; q.fillStyle = `rgba(232,241,255,${.5 - y / 1100})`; q.beginPath(); q.ellipse(x, y, 90 + 70 * hash(i, 5), 13 + y * .07, 0, 0, TAU); q.fill();} for (let i = 0; i < 26; i++) line(q, [[hash(i, 7) * 1600, 10 + hash(i, 8) * 420], [hash(i, 7) * 1600 + 50 + 60 * hash(i, 9), 10 + hash(i, 8) * 420]], 3, 'rgba(60,92,160,.28)');});
};
/** Coche a escala de ella (900 × 370 px; ella mide unos 555). x = parte trasera; lx = faros 0..1. */
const coche = (c, x, t, lx) => {
  ell(c, x + 450, GY - 26, 510, 30, 'rgba(6,10,36,.62)'); iluminar(c, {x: x + 450, gy: GY - 26, S: 1.25, caja: [x - 30, GY - 430, 980, 420], proyecta: .8}, c => {c.save(); c.translate(x, GY - 26);
  const caja = () => {c.beginPath(); c.moveTo(12, -66); c.lineTo(6, -186); c.quadraticCurveTo(8, -216, 44, -220); c.lineTo(136, -230); c.quadraticCurveTo(196, -350, 262, -362); c.lineTo(516, -366); c.quadraticCurveTo(568, -362, 664, -238); c.lineTo(846, -216); c.quadraticCurveTo(890, -208, 895, -160); c.lineTo(898, -66); c.closePath();};
  caja(); c.fillStyle = lg(c, 0, -366, 0, -60, [[0, '#a9cbbb'], [.45, '#86ad9d'], [1, '#4f7a6c']]); c.fill(); c.save(); c.clip(); c.fillStyle = 'rgba(16,40,44,.28)'; c.fillRect(0, -118, 900, 60); c.fillStyle = 'rgba(255,255,255,.22)'; c.fillRect(0, -206, 900, 9); c.restore(); caja(); c.lineWidth = 8; c.lineJoin = 'round'; c.strokeStyle = INK; c.stroke();
  const vid = lg(c, 0, -345, 0, -228, [[0, '#24407c'], [1, '#101d44']]); poly(c, [[186, -232], [250, -334], [368, -339], [368, -232]], vid, 7); poly(c, [[392, -232], [392, -340], [510, -340], [616, -232]], vid, 7);
  for (const q of [[[232, -240], [282, -328], [306, -329], [258, -240]], [[440, -240], [486, -332], [512, -332], [468, -240]]]) poly(c, q, 'rgba(200,222,255,.2)');
  line(c, [[380, -226], [380, -84]], 5, '#2d4a42'); line(c, [[166, -222], [172, -160]], 5, '#2d4a42'); line(c, [[628, -226], [622, -84]], 5, '#2d4a42'); for (const q of [330, 560]) {line(c, [[q - 24, -190], [q + 12, -190]], 13, INK); line(c, [[q - 24, -190], [q + 12, -190]], 6, '#dfe6ea');}
  box(c, 596, -252, 40, 28, 8, '#86ad9d', 5); // espejo
  box(c, -14, -112, 62, 32, 10, '#c3cbd3', 6); box(c, 852, -112, 62, 32, 10, '#c3cbd3', 6); box(c, 4, -186, 26, 50, 6, '#c8342a', 5); box(c, 858, -186, 34, 46, 10, lx > .1 ? '#fff6c8' : '#c9c6b4', 6);
  for (const q of [178, 716]) {c.beginPath(); c.arc(q, -76, 96, Math.PI, TAU); c.closePath(); c.fillStyle = '#121a26'; c.fill(); circ(c, q, -72, 74, '#1c1d28', 7); circ(c, q, -72, 44, '#aeb6c2', 5); circ(c, q, -72, 13, '#59616e', 4); for (let i = 0; i < 6; i++) circ(c, q + 28 * Math.cos(i * TAU / 6), -72 + 28 * Math.sin(i * TAU / 6), 4.5, '#59616e');}
  // nieve encima
  for (const q of [[[262, -372], [380, -378], [514, -374]], [[676, -240], [760, -234], [840, -222]], [[44, -226], [128, -236]]]) {line(c, q, 27, INK); line(c, q, 19, '#f3f7ff');}
  c.restore();}); if (lx > .02) {c.save(); c.globalCompositeOperation = 'screen'; poly(c, [[x + 890, GY - 200], [x + 1500, GY - 380], [x + 1500, GY + 60], [x + 890, GY - 168]], lg(c, x + 890, 0, x + 1400, 0, [[0, `rgba(255,238,180,${.6 * lx})`], [1, 'rgba(255,238,180,0)']])); c.restore(); glow(c, x + 876, GY - 188, 190, '255,240,190', lx);}
};
const ABRIGO = {top: '#c4553f', sleeve: '#cf6450', legs: '#4c5e98', tails: true, edad: -1};
const conNino = (t, o = {}) => ({pre: (c, J) => alaespalda(c, J, t, 2.5 * Math.sin(TAU * 2 * fase(t) + 1)), ...o});
const luzNieve = c => lg(c, 200, 700, 900, 1260, [[0, 'rgba(20,40,130,.30)'], [.6, 'rgba(20,40,120,.12)'], [1, 'rgba(210,228,255,.18)']]);
const E6 = (c, t) => { // el coche no arranca
  const tos = t < 13 ? Math.max(0, Math.sin((t - 12.4) * 26)) * (1 - ss(12.75, 12.98, t)) : 0, sac = tos * 5, mira = ss(12.86, 13.12, t);
  cam(c, 1 + .07 * ss(12.35, 13.24, t), 540, 1060, 540, 1060); nieve(c, 400, t);
  coche(c, 96 + sac * Math.sin(t * 90), t, tos * .9 + .5 * (1 - ss(12.5, 12.98, t)));
  for (let i = 0; i < 8; i++) {const a = mod(t * 1.1 + i / 8, 1); circ(c, 92 - a * 90, GY - 70 - a * 130, 18 + a * 46, `rgba(190,200,225,${.3 * (1 - a) * (1 - mira)})`);}
  actor(c, 372, GY + 14, 1.86, q => fig(q, solve(parado(t, {lean: 10 - 6 * mira, tilt: 8 - 14 * mira, look: 18 - 20 * mira, aN: {h: mix2([72, -112], [30, -70], mira), s: -1}, aF: {h: mix2([76, -108], [22, -66], mira), s: -1}})), {...ABRIGO}, {t, w: () => .16, pre: (k, J) => alaespalda(k, J, t), hair: {hang: .3}}), {luz: luzNieve});
  lluvia(c, t, 120, -260, 520, 7, '#eef4ff', 6);
};
// ---------- los tres golpes ----------
const G1 = 13.235, G2 = 13.465, G3 = 13.69, G4 = 14.12;
const fondoDetalle = c => {c.fillStyle = lg(c, 0, 0, 0, H, [[0, '#060a1c'], [.45, '#1c3168'], [1, '#070b1d']]); c.fillRect(-300, -300, 1700, 2600); glow(c, 760, 560, 760, '255,206,130', .42);};
const golpe = (c, x, y, t, r0, r1) => {const a = cl(t / .2); if (a >= 1) return; for (let i = 0; i < 14; i++) {const g = i * TAU / 14 + .2, k = out(0, 1, a), q = r0 + (r1 - r0) * k, l = (r1 - r0) * .4 * (1 - a) * (.6 + .6 * hash(i, 2)); line(c, [[x + Math.cos(g) * q, y + Math.sin(g) * q], [x + Math.cos(g) * (q + l), y + Math.sin(g) * (q + l)]], 11 * (1 - a) + 2, `rgba(255,248,228,${.95 * (1 - a)})`);}};
const mano = (c, x, y, a, col, r = 52) => {c.save(); c.translate(x, y); c.rotate(a); line(c, [[-168, 0], [-720, 0]], 236, INK); line(c, [[-168, 0], [-720, 0]], 208, shade(col, -.16)); line(c, [[-168, -14], [-720, -14]], 156, col); box(c, -112, -92, 44, 184, 18, shade(col, .1), 13); rr(c, -78, -r, 118, r * 2, 46); c.fillStyle = '#fff'; c.fill(); c.lineWidth = 13; c.strokeStyle = INK; c.stroke(); for (const k of [-.36, 0, .36]) line(c, [[8, k * r * 1.5], [36, k * r * 1.5]], 8, INK); c.restore();};
const E7 = (c, t) => { // 1 · los zapatos
  const a = t - G1, k = back(G1 - .015, G1 + .1, t, 1.6), z = 1.0 + .05 * k + .02 * a; cam(c, z, 540, 1000, 540 + 9 * Math.sin(a * 90) * Math.exp(-a * 18), 960); fondoDetalle(c);
  c.fillStyle = lg(c, 0, 1240, 0, 1700, [[0, '#dbe7ff'], [.4, '#7f9cd6'], [1, '#101a3c']]); c.fillRect(-200, 1246, 1500, 900);
  iluminar(c, {x: 560, gy: 1246, S: 3.4, caja: [0, 0, W, H], proyecta: 0}, c => {
  poly(c, [[262, 380], [622, 360], [600, 768], [296, 786]], lg(c, 262, 0, 622, 0, [[0, '#3b4a80'], [.35, '#4c5e98'], [1, '#6174b4']]), 15);
  c.beginPath(); c.moveTo(286, 772); c.quadraticCurveTo(440, 738, 610, 756); c.quadraticCurveTo(640, 880, 740, 950); c.quadraticCurveTo(900, 1000, 912, 1120); c.lineTo(914, 1190); c.lineTo(250, 1190); c.quadraticCurveTo(232, 960, 286, 772); c.closePath(); c.fillStyle = lg(c, 0, 760, 0, 1190, [[0, '#ffffff'], [.7, '#eef1f8'], [1, '#c3cade']]); c.fill(); c.lineWidth = 15; c.strokeStyle = INK; c.lineJoin = 'round'; c.stroke();
  c.beginPath(); c.moveTo(810, 988); c.quadraticCurveTo(770, 1080, 800, 1186); c.lineWidth = 7; c.strokeStyle = '#aeb6cc'; c.stroke(); poly(c, [[300, 1000], [470, 1080], [640, 1010], [480, 1140]], '#d9473a', 0);
  box(c, 242, 1176, 694, 72, 20, lg(c, 0, 1176, 0, 1248, [[0, '#ee5a45'], [1, '#a92c22']]), 15);
  for (let i = 0; i < 4; i++) {const x = 604 + i * 52, y = 846 + i * 38; line(c, [[x - 38, y + 40], [x + 40, y - 6]], 24, INK); line(c, [[x - 38, y + 40], [x + 40, y - 6]], 12, '#fff');}
  const nx = 600, ny = 812, L = lerp(80, 372, k), lo = lerp(1.25, .8, k), hands = [[nx - L * .84, ny - L * .56, .59], [nx + L * .8, ny - L * .6, Math.PI - .64]];
  for (const [i, h] of hands.entries()) {const sg = 26 * (1 - k); line(c, [[nx, ny], [lerp(nx, h[0], .5), lerp(ny, h[1], .5) + sg], [h[0], h[1]]], 24, INK); line(c, [[nx, ny], [lerp(nx, h[0], .5), lerp(ny, h[1], .5) + sg], [h[0], h[1]]], 12, '#fff'); c.save(); c.translate(nx, ny); c.rotate(i ? .35 : -.35); c.scale(lo, lo); for (const [w, col] of [[26, INK], [12, '#fff']]) {c.beginPath(); c.ellipse((i ? 1 : -1) * 68, 12, 66, 32, 0, 0, TAU); c.lineWidth = w; c.strokeStyle = col; c.stroke();} c.restore();}
  circ(c, nx, ny, 25, '#fff', 12); for (const h of hands) mano(c, h[0], h[1], h[2], '#cf6450', 68);
  });
  golpe(c, 600, 812, a, 120, 420);
};
const E8 = (c, t) => { // 2 · el niño, bien sujeto
  const a = t - G2, k = back(G2 - .015, G2 + .1, t, 1.7); cam(c, 1 + .05 * k + .02 * a, 540, 980, 540 + 9 * Math.sin(a * 90) * Math.exp(-a * 18), 960); fondoDetalle(c);
  const S2 = 4.7, J = solve({hip: [0, -124], lean: rad(9 - 5 * k), tilt: rad(10 - 6 * k), look: rad(14 - 6 * k), lN: {p: [14, -9]}, lF: {p: [-14, -9]}, aN: {h: mix2([34, -160], [92, -148], k), s: 1}, aF: {h: mix2([34, -188], [66, -200], k), s: -1}});
  const tira = (z, p, q) => {for (const [w, col] of [[19, INK], [12, '#d9473a'], [3, '#f07a5c']]) line(z, [p, q], w, col);};
  iluminar(c, {x: 560, gy: 1500, S: 3.4, caja: [0, 0, W, H], proyecta: 0}, c => {c.translate(505, 1930); c.scale(S2, S2); fig(c, J, ABRIGO, {t, w: () => .1, hair: {hang: .55, pull: z => .5 * Math.exp(-Math.pow((z - G2 - .12) / .09, 2))},
    mid: (z, j) => tira(z, [j.sh[0] + 10, j.sh[1] + 14], j.aF[1]),
    pre: (z, j) => {z.save(); z.translate(3 * k, (1 - k) * 9); alaespalda(z, j, t); z.restore();},
    front: (z, j) => tira(z, [j.hip[0] + 12, j.hip[1] - 28 + (1 - k) * 8], j.aN[1])});});
  c.save(); c.translate(505, 1930); c.scale(S2, S2); golpe(c, J.hip[0] + 6, J.hip[1] - 48, a, 34, 92); c.restore();
};
const E9 = (c, t) => { // 3 · las coletas: ella misma, con sus brazos y su cuerpo
  const a = t - G3, k = back(G3 - .015, G3 + .11, t, 1.9), S = 4.3; cam(c, 1.0 + .05 * k + .10 * a, 560, 900, 560 + 9 * Math.sin(a * 90) * Math.exp(-a * 16), 930); fondoDetalle(c);
  const viento = z => .10 + .32 * Math.exp(-Math.pow((z - G3 - .2) / .12, 2)) + .5 * ss(G3 + .25, G4 + .15, z), P = {hip: [0, -124], lean: rad(5), tilt: rad(9 - 7 * k), look: rad(9 - 9 * k), lN: {p: [14, -9]}, lF: {p: [-14, -9]}, aN: {a: [0, 0]}, aF: {a: [0, 0]}}, J0 = solve(P);
  const q = [Math.cos(J0.ha), Math.sin(J0.ha)], kn = [J0.hd[0] - 26 * q[0] + 10 * q[1], J0.hd[1] - 26 * q[1] - 10 * q[0]], hN = [kn[0] - lerp(9, 36, k), kn[1] + lerp(8, 17, k)], hF = [kn[0] + lerp(8, 30, k), kn[1] - lerp(9, 27, k)];
  const J = solve({...P, aN: {h: hN, s: 1}, aF: {h: hF, s: 1}}), cinta = (z, p) => {line(z, [kn, p], 12, INK); line(z, [kn, p], 7.5, RED);};
  const pone = c => {c.translate(590 - S * J.hd[0], 800 - S * J.hd[1]); c.scale(S, S);};
  iluminar(c, {x: 560, gy: 1450, S: 3.2, caja: [0, 0, W, H], proyecta: 0}, c => {pone(c); fig(c, J, ABRIGO, {t, w: viento, hair: {hang: .42}, pre: (z, j) => alaespalda(z, j, t), front: z => cinta(z, hN),
    over: z => {
      cinta(z, hF); circ(z, hF[0], hF[1], 11.5, '#d5d6e2', 4);
      const lz = lerp(1.5, 1.05, k); z.save(); z.translate(kn[0], kn[1]); z.rotate(-.55); for (const s of [-1, 1]) {z.beginPath(); z.moveTo(0, 0); z.bezierCurveTo(s * 7 * lz, -13 * lz, s * 21 * lz, -9 * lz, s * 17 * lz, 0); z.bezierCurveTo(s * 21 * lz, 8 * lz, s * 7 * lz, 9 * lz, 0, 0); z.fillStyle = RED; z.fill(); z.lineWidth = 3.4; z.strokeStyle = INK; z.stroke(); line(z, [[s * 4, 0], [s * 12, -2]], 1.8, '#a81a1c');} rr(z, -5.5, -6, 11, 12, 4); z.fillStyle = '#ff5140'; z.fill(); z.stroke(); z.restore();
      circ(z, hN[0], hN[1], 11.5, '#fdfdff', 4);
    }});});
  c.save(); pone(c); golpe(c, kn[0], kn[1], a, 30, 96); c.restore();
};
const E10 = (c, t) => { // en sus marcas
  const k = ss(G4, 14.5, t); c.save(); cam(c, 1.12 + .42 * k * k, 520, 1120, 540, 1080); nieve(c, 380, t); coche(c, -600, t, 0); for (const [i, y] of [1150, 1196, 1262, 1356, 1500].entries()) {c.fillStyle = `rgba(255,255,255,${(.5 - i * .05) * ss(G4, G4 + .2, t)})`; c.fillRect(-100, y, 1300, 4 + i * 1.6);}
  actor(c, 510, GY, 1.86, q => fig(q, mixJ(solve(TACO), solve(LISTA), ss(14.2, 14.44, t)), ABRIGO, {t, w: z => .12 + .25 * ss(14.1, 14.5, z), pre: (z, J) => alaespalda(z, J, t), hair: {hang: .3}}), {luz: luzNieve}); lluvia(c, t, 120, -300, 480, 8, '#eef4ff', 6); c.restore();
  c.fillStyle = `rgba(2,3,10,${.32 - .15 * k})`; c.fillRect(0, 0, W, H); if (t > 14.5) {c.fillStyle = '#000'; c.fillRect(0, 0, W, H);}
};

// ---------- la carrera de su vida ----------
const HA = rad(7), RX = 555, RS = 2.02, V = VEL * RS;
/** Los años pasan mientras corre: −1 (muy joven) en la nieve, casi 1 cuando corre él. */
const EDAD = t => -1 + 1.95 * cl((t - beat(4)) / (21 * B));
const corredora = (c, t, L, o = {}) => {
  const p = fase(t), J = solve(run(p, o.run || {})); pisadas(c, t, (o.x || RX), GY + 6, RS, o.polvo || '230,230,240', V, D);
  const JF = o.J ? o.J(J) : {...J}; JF.ha = HA; if (!SECO.on && LUZ.aire) glow(c, (o.x || RX) + 20, GY - 300, 520, LUZ.aire[0], LUZ.aire[1]);
  actor(c, o.x || RX, o.gy || GY, RS, q => fig(q, JF, {tails: true, ...L, edad: EDAD(t)}, {t, w: o.w || uno, ...o.fig}), {luz: o.luz, reflejo: o.reflejo, sombra: .5, proyecta: o.proyecta, pared: o.pared});
};
const dist = t => (t - D) * V;
const cartel = (c, x, y, w, h, s, bg, fg, size, lw = 5) => {box(c, x, y, w, h, 9, bg, lw); txt(c, s, x + w / 2, y + h / 2 + 1, size, fg, {w: 800, ls: 1.5});};
const F = {};
F.nieve = (c, t) => {
  const d = dist(t); nieve(c, d + 380, t, {ext: () => {const x = 1500 - (d - 1450) * .3 * 3.1; if (x < 1200) {c.fillStyle = '#1c2c5e'; c.fillRect(x, 560, 420, 560); for (let i = 0; i < 20; i++) {c.fillStyle = hash(i, 3) > .3 ? '#f3f6ff' : '#6d86bf'; c.fillRect(x + 34 + (i % 4) * 92, 592 + Math.floor(i / 4) * 76, 56, 44);} cartel(c, x - 20, 960, 300, 70, 'URGENCIAS', '#d9372a', '#fff', 41);}}});
  const s0 = 14.6; if (t < s0 + .8) coche(c, -600 - (t - s0) * V * .9, t, 0);
  corredora(c, t, ABRIGO, {luz: luzNieve, polvo: '245,249,255', w: z => ss(D - .02, D + .22, z) * 1.02, fig: conNino(t), J: J => mixJ(solve(LISTA), J, out(D - .04, D + .16, t))});
  lluvia(c, t, 190, -1650, 520, 62, '#e6eeff', 4.4);
};
F.hospital = (c, t) => {
  const d = dist(t); c.fillStyle = lg(c, 0, 0, 0, 1180, [[0, '#04201f'], [.35, '#0f5a57'], [1, '#2ba39a']]); c.fillRect(-300, -300, W + 600, 1540);
  tile(c, 'hosp', 1360, 1180, 60, d * .8, q => {for (const x of [170, 850]) {glow(q, x + 100, 400, 330, '190,255,245', .55, 'source-over'); box(q, x, 388, 210, 20, 8, '#effffb', 0);} for (const x of [60, 720]) {box(q, x + 40, 640, 250, 500, 4, '#dff5f2', 6, '#0c4a48'); line(q, [[x + 165, 640], [x + 165, 1140]], 6, '#0c4a48'); for (const k of [62, 190]) box(q, x + k, 700, 74, 130, 6, '#2d6f78', 5, '#0c4a48');} cartel(q, 80, 552, 270, 62, 'URGENCIAS', '#d9372a', '#fff', 36); cartel(q, 790, 552, 190, 62, 'PEDIATRÍA', '#1c6fb3', '#fff', 28); box(q, 470, 700, 130, 130, 10, '#f7fffd', 5, '#0c4a48'); q.fillStyle = '#d9372a'; q.fillRect(522, 722, 26, 86); q.fillRect(492, 752, 86, 26); q.fillStyle = '#167b75'; q.fillRect(0, 960, 1360, 12);});
  c.fillStyle = lg(c, 0, 1200, 0, H, [[0, '#3fb3aa'], [.3, '#1f736f'], [.7, '#0a2c2c'], [1, '#031010']]); c.fillRect(-300, 1200, W + 600, H); c.fillStyle = '#0c4a48'; c.fillRect(-300, 1192, W + 600, 12); tile(c, 'hsuelo', 900, 60, 1340, d * 1.1, q => {for (let i = 0; i < 4; i++) {q.fillStyle = 'rgba(230,255,250,.55)'; q.fillRect(i * 225, 20, 120, 7);}});
  const nx = 1330 - (d - dist(beat(4))) * .62; if (nx > -200) actor(c, nx, 1236, 1.8, q => fig(q, solve(parado(t, {lean: -4, aN: {a: [40 + 20 * Math.sin(t * 12), 120]}, aF: {a: [20, 90]}})), {top: '#58c4d6', sleeve: '#6bd0e0', legs: '#4fb4c6', hair: '#3fa3b6', cap: true}, {t}), {flip: 1, reflejo: .16});
  corredora(c, t, ABRIGO, {fig: conNino(t), reflejo: .2, luz: luz('rgba(10,70,80,.28)', 'rgba(200,255,250,.16)'), polvo: '220,250,245'});
};
F.bus = (c, t) => {
  const d = dist(t), a = t - beat(6); c.fillStyle = lg(c, 0, 0, 0, 1100, [[0, '#1a0b26'], [.5, '#7a2a5c'], [.8, '#e0607a'], [1, '#ffab7a']]); c.fillRect(-300, -300, W + 600, 1540);
  tile(c, 'skyb', 1500, 600, 620, d * .12, q => {for (let i = 0; i < 15; i++) {const h = 160 + 330 * hash(i, 2); q.fillStyle = i % 2 ? '#4a1f4e' : '#3a1840'; q.fillRect(i * 100, 600 - h, 104, h);}}); tile(c, 'skyc', 1600, 520, 720, d * .32, q => {for (let i = 0; i < 9; i++) {const h = 190 + 260 * hash(i, 12), x = i * 178; q.fillStyle = '#251033'; q.fillRect(x, 520 - h, 170, h); for (let k = 0; k < 18; k++) if (hash(i * 31 + k, 4) > .5) {q.fillStyle = 'rgba(255,206,110,.9)'; q.fillRect(x + 18 + (k % 4) * 36, 540 - h + Math.floor(k / 4) * 46, 18, 24);}}});
  c.fillStyle = '#3d2140'; c.fillRect(-300, 1176, W + 600, 40); c.fillStyle = lg(c, 0, 1206, 0, H, [[0, '#5a3050'], [.4, '#2c1730'], [1, '#0b0610']]); c.fillRect(-300, 1206, W + 600, H); tile(c, 'raya', 700, 60, 1400, d * 1.25, q => {for (let i = 0; i < 2; i++) box(q, i * 350, 20, 190, 15, 4, '#f2c46a', 0);});
  const bx = 800 + 70 * a + 260 * a * a, by = 1236 + 3 * Math.sin(t * 40); ell(c, bx + 330, by + 8, 400, 26, 'rgba(10,0,20,.55)'); iluminar(c, {x: bx + 330, gy: by, S: 1.4, caja: [bx - 40, by - 440, 860, 470], proyecta: 0}, c => {c.save(); c.translate(bx, by); box(c, 0, -400, 760, 370, 28, lg(c, 0, -400, 0, -30, [[0, '#fbf6ea'], [1, '#cfc6bb']]), 7); c.fillStyle = '#d9473a'; c.fillRect(4, -176, 752, 34); c.fillStyle = '#2c4f98'; c.fillRect(4, -142, 752, 14); for (let i = 0; i < 4; i++) {box(c, 34 + i * 176, -350, 150, 134, 12, lg(c, 0, -350, 0, -216, [[0, '#ffe9a8'], [1, '#ffc766']]), 6); if (i !== 1) {circ(c, 100 + i * 176, -258, 26, '#4a2f4c'); c.fillStyle = '#4a2f4c'; c.fillRect(72 + i * 176, -240, 56, 22);}} txt(c, 'RUTA 24 · CENTRO', 330, -88, 38, '#3a2438', {w: 800}); for (const x of [130, 600]) {circ(c, x, -26, 48, '#17131c', 6); circ(c, x, -26, 20, '#a9a4b0', 5);} box(c, -8, -150, 20, 44, 5, '#ff4a36', 5); c.restore();}); glow(c, bx, by - 128, 150, '255,60,40', .8); for (let i = 0; i < 9; i++) {const k = mod(a * 2.4 + i / 9, 1); circ(c, bx - 20 - k * 230, by - 40 - k * 60, 12 + k * 40, `rgba(60,40,66,${.42 * (1 - k)})`);}
  corredora(c, t, MAMA, {x: 470, polvo: '200,150,170', luz: luz('rgba(70,10,80,.30)', 'rgba(255,150,100,.22)'), J: J => {const q = {...J}; const s = solve({hip: J.hip, lean: Math.atan2(J.sh[0] - J.hip[0], J.hip[1] - J.sh[1]), lN: {a: [0, 0, 0]}, lF: {a: [0, 0, 0]}, aN: {a: [100 + 10 * Math.sin(t * 20), 118 + 16 * Math.sin(t * 20)]}, aF: {a: [0, 0]}}); q.aN = s.aN; return q;}});
};
F.cafe = (c, t) => {
  const d = dist(t); c.fillStyle = lg(c, 0, 0, 0, 1040, [[0, '#1c0820'], [.4, '#5c1a48'], [1, '#b8386a']]); c.fillRect(-300, -300, W + 600, 1540);
  tile(c, 'cafe', 1300, 1180, 0, d * .5, q => {for (const x of [40, 690]) {box(q, x + 40, 580, 470, 300, 14, lg(q, 0, 580, 0, 880, [[0, '#101a3c'], [1, '#2a4a80']]), 9, '#f0c9d4'); for (let i = 0; i < 16; i++) circ(q, x + 70 + hash(i, x) * 410, 700 + hash(i, 5) * 160, 5 + 9 * hash(i, 6), ['rgba(255,190,90,.7)', 'rgba(110,230,230,.6)', 'rgba(255,110,140,.6)'][i % 3]);} q.save(); q.shadowColor = '#5ff2ee'; q.shadowBlur = 26; txt(q, 'ABIERTO 24 H', 315, 650, 58, '#c9fffb', {w: 700, ls: 3}); q.restore(); q.save(); q.shadowColor = '#ff7aa0'; q.shadowBlur = 26; txt(q, 'CAFETERÍA', 965, 650, 62, '#ffd3df', {w: 700, ls: 4}); q.restore();
    q.fillStyle = lg(q, 0, 960, 0, 1180, [[0, '#e35a80'], [1, '#8f2650']]); q.fillRect(0, 966, 1300, 214); q.fillStyle = '#f7f1ea'; q.fillRect(0, 950, 1300, 20); q.fillStyle = '#56c9c6'; q.fillRect(0, 1010, 1300, 12); for (let i = 0; i < 5; i++) {const x = 110 + i * 260; box(q, x - 8, 1060, 16, 120, 3, '#cfd6e2', 4.5); ell(q, x, 1056, 66, 17, INK); ell(q, x, 1052, 60, 13, '#e8402f');}
    for (const x of [325, 975]) {line(q, [[x, 0], [x, 420]], 5, '#1a0b1c'); poly(q, [[x - 30, 420], [x + 30, 420], [x + 78, 474], [x - 78, 474]], '#4fc4c0', 5); ell(q, x, 474, 74, 9, '#fff4cf'); glow(q, x, 500, 260, '255,226,170', .6, 'source-over');}});
  c.fillStyle = '#170a18'; c.fillRect(-300, 1178, W + 600, H); const z = [1178, 1204, 1240, 1290, 1360, 1460, 1600, 1800, 1940]; for (let r = 0; r < 8; r++) {const y0 = z[r], y1 = z[r + 1], w0 = 70 + (y0 - 1178) * .42, w1 = 70 + (y1 - 1178) * .42, off = d * .85; for (let i = -9; i < 10; i++) {const g = i + mod(-off / 140, 2) - 1; if (mod(i + r, 2)) continue; poly(c, [[540 + g * w0, y0], [540 + (g + 1) * w0, y0], [540 + (g + 1) * w1, y1], [540 + g * w1, y1]], `rgba(238,220,226,${.62 - r * .075})`);}}
  const L = {top: '#f29ab6', sleeve: '#f7adc4', legs: '#f4eef4', apron: '#ffffff'}, bal = Math.sin(TAU * 2 * fase(t)) * 4;
  corredora(c, t, L, {luz: luz('rgba(80,10,70,.30)', 'rgba(255,190,190,.16)'), polvo: '255,220,230', run: {aN: {a: [118, 172]}}, reflejo: .12, fig: {over: (k, j) => {const [x, y] = j.aN[1]; k.save(); k.translate(x + 6, y - 14); k.rotate(rad(bal)); ell(k, 0, 0, 66, 9.5, INK); ell(k, 0, -2, 61, 6.5, '#d3d9e4'); for (const [u, v] of [[-34, '#ffbe58'], [2, '#f7f4ee'], [36, '#d97d5a']]) {k.beginPath(); k.arc(u, -6, 15, Math.PI, TAU); k.closePath(); k.fillStyle = v; k.fill(); k.lineWidth = 4; k.strokeStyle = INK; k.stroke();} k.restore();}}});
};
F.oficina = (c, t) => {
  const d = dist(t); c.fillStyle = lg(c, 0, 0, 0, 1180, [[0, '#030816'], [1, '#12275c']]); c.fillRect(-300, -300, W + 600, 1540);
  tile(c, 'ofi', 1500, 700, 480, d * .14, q => {for (let i = 0; i < 13; i++) {const h = 260 + 400 * hash(i, 2), x = i * 116; q.fillStyle = i % 2 ? '#0b1839' : '#0f2149'; q.fillRect(x, 700 - h, 112, h); for (let k = 0; k < 40; k++) if (hash(i * 41 + k, 4) > .55) {q.fillStyle = hash(k, i) > .5 ? 'rgba(255,214,120,.85)' : 'rgba(160,200,255,.65)'; q.fillRect(x + 14 + (k % 4) * 24, 720 - h + Math.floor(k / 4) * 32, 12, 16);}}});
  tile(c, 'vent', 640, 860, 340, d * .7, q => {q.fillStyle = '#060d22'; q.fillRect(0, 0, 26, 860); q.fillRect(320, 0, 14, 860); q.fillRect(0, 822, 640, 38); q.fillRect(0, 0, 640, 14); q.save(); q.globalAlpha = .07; poly(q, [[60, 14], [180, 14], [20 + 60, 822], [26, 822], [26, 200]], '#cfe0ff'); q.restore();});
  c.fillStyle = lg(c, 0, 1190, 0, H, [[0, '#1c3a7c'], [.3, '#0f2048'], [.8, '#050b1c'], [1, '#02040b']]); c.fillRect(-300, 1190, W + 600, H); tile(c, 'brillo', 900, 300, 1200, d * .9, q => {for (let i = 0; i < 5; i++) ell(q, 90 + i * 180, 60 + (i % 3) * 60, 60, 7, 'rgba(150,190,255,.16)');});
  const b = 3 * Math.sin(TAU * 2 * fase(t)); ell(c, 850, 1252, 140, 13, 'rgba(0,0,0,.45)'); iluminar(c, {x: 850, gy: 1244, S: .9, caja: [690, 700, 380, 560]}, c => {c.save(); c.translate(770, 1240 + b * .4); line(c, [[116, -150], [156, -420]], 19, INK); line(c, [[116, -150], [156, -420]], 10, '#d9b88c'); for (let i = 0; i < 7; i++) line(c, [[156, -418], [122 + i * 12 - 8, -490 - 14 * Math.sin(i / 6 * Math.PI) + 5 * Math.sin(t * 14 + i)]], 17, INK); for (let i = 0; i < 7; i++) line(c, [[156, -418], [122 + i * 12 - 8, -490 - 14 * Math.sin(i / 6 * Math.PI) + 5 * Math.sin(t * 14 + i)]], 9, '#eef1f8'); line(c, [[-46, -210], [0, -150]], 19, INK); line(c, [[-46, -210], [0, -150]], 10, '#8f98ab'); box(c, 8, -186, 74, 40, 6, '#7ec4ee', 5); box(c, -6, -152, 186, 124, 12, lg(c, 0, -152, 0, -28, [[0, '#ffcb3d'], [1, '#d6921c']]), 7); txt(c, '⚠', 86, -88, 1, '#000'); poly(c, [[86, -124], [122, -62], [50, -62]], '#1b1b26', 0); txt(c, '!', 86, -82, 42, '#ffcb3d', {w: 900}); for (const x of [30, 148]) {circ(c, x, -10, 24, '#17171f', 5); circ(c, x, -10, 9, '#8f98ab');} c.restore();});
  corredora(c, t, {top: '#4f8a68', sleeve: '#5c9a76', legs: '#3f7056'}, {x: 520, reflejo: .2, luz: luz('rgba(10,20,90,.34)', 'rgba(150,190,255,.16)'), polvo: '170,200,255', run: {lean: 21, aN: {h: [96, -108 - 0], s: -1}, aF: {h: [98, -112], s: -1}}, J: J => J});
};
F.almacen = (c, t) => {
  const d = dist(t); c.fillStyle = lg(c, 0, 0, 0, 1180, [[0, '#1c0d06'], [.4, '#7a3f12'], [1, '#d9862a']]); c.fillRect(-300, -300, W + 600, 1540);
  tile(c, 'alm', 1200, 900, 330, d * .55, q => {for (let r = 0; r < 6; r++) for (let i = 0; i < 12; i++) if (hash(r * 13 + i, 2) > .2) {const w = 60 + 34 * hash(i, r), h = 52 + 40 * hash(i, r + 5); box(q, i * 100 + 6, 120 + r * 140 - h, w, h, 3, ['#b8783a', '#a56a30', '#c98a48', '#94602c'][Math.floor(hash(i * r + i, 8) * 4)], 4, '#4a2810'); q.fillStyle = 'rgba(255,230,180,.35)'; q.fillRect(i * 100 + 6 + w * .42, 122 + r * 140 - h, w * .16, h - 4);} for (let r = 0; r < 6; r++) {q.fillStyle = '#e8862c'; q.fillRect(0, 120 + r * 140, 1200, 17); q.fillStyle = '#7a3c10'; q.fillRect(0, 134 + r * 140, 1200, 6);} for (const x of [30, 630]) {box(q, x, 0, 26, 900, 2, lg(q, x, 0, x + 26, 0, [[0, '#2f6cb0'], [1, '#5fa0dc']]), 5);}});
  tile(c, 'alml', 900, 800, 330, d * .4, q => {poly(q, [[410, 150], [490, 150], [760, 800], [140, 800]], lg(q, 0, 150, 0, 800, [[0, 'rgba(255,230,150,.5)'], [1, 'rgba(255,230,150,0)']])); poly(q, [[424, 110], [476, 110], [506, 150], [394, 150]], '#3a220f', 5); glow(q, 450, 156, 150, '255,240,190', .9, 'source-over');});
  c.fillStyle = lg(c, 0, 1196, 0, H, [[0, '#b8742c'], [.3, '#6e4018'], [.75, '#1f1007'], [1, '#0a0502']]); c.fillRect(-300, 1196, W + 600, H); tile(c, 'almr', 420, 40, 1390, d * 1.2, q => {poly(q, [[30, 4], [190, 4], [170, 30], [10, 30]], '#ffc93a');});
  const b = 4 * Math.sin(TAU * 2 * fase(t) + .5);
  corredora(c, t, {top: '#ea8a2c', sleeve: '#f29a3e', legs: '#4a5a90'}, {luz: luz('rgba(90,30,0,.26)', 'rgba(255,226,140,.18)'), polvo: '255,214,150', x: 500, run: {lean: 10, aN: {h: [84, -142 + b], s: -1}, aF: {h: [84, -150 + b], s: -1}}, fig: {front: (k, j) => {const [x, y] = j.aN[1]; k.save(); k.translate(x - 12, y - 52); k.rotate(.03 * b); box(k, 0, 0, 104, 82, 4, lg(k, 0, 0, 0, 82, [[0, '#d9a05c'], [1, '#a8702f']]), 5.5); k.fillStyle = '#f2dcae'; k.fillRect(42, 3, 20, 76); k.strokeStyle = '#6b4214'; k.lineWidth = 3; k.strokeRect(70, 52, 22, 18); k.restore();}}});
};
F.bici = (c, t) => {
  const d = dist(t) * .8, a = t - beat(14), suelta = ss(.42, .6, a); c.fillStyle = lg(c, 0, 0, 0, 1100, [[0, '#5a3412'], [.35, '#d98a34'], [.7, '#ffe08a'], [1, '#fff3c4']]); c.fillRect(-300, -300, W + 600, 1540); glow(c, 560, 780, 640, '255,250,210', .8);
  tile(c, 'cerro', 1500, 330, 880, d * .08, q => {q.fillStyle = '#e8a24a'; q.beginPath(); q.moveTo(0, 330); for (let x = 0; x <= 1500; x += 20) q.lineTo(x, 110 + 60 * Math.sin(x / 1500 * TAU * 2) + 20 * Math.sin(x / 1500 * TAU * 5)); q.lineTo(1500, 330); q.fill();});
  tile(c, 'arbol', 1400, 800, 420, d * .4, q => {for (let i = 0; i < 4; i++) {const x = 180 + i * 350, s = .85 + .35 * hash(i, 5); box(q, x - 17 * s, 380, 34 * s, 420, 5, '#5e3518', 5); for (const [u, v, r, k] of [[-80, 330, 96, '#d86a22'], [84, 340, 90, '#e8872c'], [0, 240, 118, '#f0a035'], [-50, 200, 70, '#f7b84a']]) circ(q, x + u * s, v, r * s, k, 0); for (let k = 0; k < 14; k++) circ(q, x + (hash(k, i) - .5) * 260 * s, 200 + hash(k, i + 4) * 200, 13, 'rgba(255,226,130,.4)');}});
  c.fillStyle = lg(c, 0, 1120, 0, H, [[0, '#d99a3c'], [.35, '#9a5f22'], [.8, '#2c1708'], [1, '#100804']]); c.fillRect(-300, 1130, W + 600, H); c.fillStyle = '#f6dca0'; c.fillRect(-300, 1206, W + 600, 78); tile(c, 'hojas', 1200, 160, 1190, d, q => {for (let i = 0; i < 26; i++) ell(q, hash(i) * 1170, hash(i, 2) * 150, 12, 5, ['#d8571e', '#f0a035', '#b8401a'][i % 3], hash(i, 4) * 3);});
  const bx = 800 + 330 * inn(.5, 1.1, a), gy = GY - 4; ell(c, bx, gy + 6, 120, 12, 'rgba(60,30,0,.5)'); iluminar(c, {x: bx, gy, S: .85, caja: [bx - 180, gy - 380, 380, 400]}, c => {c.save(); c.translate(bx, gy); c.scale(1.5, 1.5); const pd = d / 45; for (const x of [-48, 48]) {circ(c, x, -26, 26, null, 9); circ(c, x, -26, 26, null, 4, '#e8e4dc'); for (let i = 0; i < 6; i++) line(c, [[x, -26], [x + 24 * Math.cos(pd + i * TAU / 6), -26 + 24 * Math.sin(pd + i * TAU / 6)]], 2, '#4a4a58');} for (const [w, k] of [[14, INK], [7, '#e5482f']]) {line(c, [[-48, -26], [-8, -26], [36, -62], [-18, -62], [-48, -26]], w, k); line(c, [[-8, -26], [-20, -74]], w, k); line(c, [[48, -26], [34, -84], [22, -88]], w, k);}
  const pa = pd * .5, bb = [-8, -26], P1 = [bb[0] + 14 * Math.cos(pa), bb[1] + 14 * Math.sin(pa) - 9], P2 = [bb[0] - 14 * Math.cos(pa), bb[1] - 14 * Math.sin(pa) - 9]; c.save(); c.translate(-18, -84); c.scale(.52, .52); const o = p => [(p[0] + 18) / .52, (p[1] + 84) / .52]; fig(c, solve({hip: [0, 4], lean: rad(20), lN: {p: o(P1)}, lF: {p: o(P2)}, aN: {h: o([24, -86]), s: -1}, aF: {h: o([28, -86]), s: -1}}), {top: '#f0a52a', sleeve: '#f5b02e', legs: '#4c5e98', hs: 1.35, gorro: '#f5b02e'}, {t}); c.restore(); c.restore();});
  corredora(c, t, {top: '#f7f4ee', sleeve: '#fbf9f5', legs: '#4c6cae'}, {x: 470, S: 1.95, polvo: '240,200,130', luz: luz('rgba(150,60,0,.18)', 'rgba(255,240,170,.22)'), J: J => {const l = Math.atan2(J.sh[0] - J.hip[0], J.hip[1] - J.sh[1]), z = {lN: {a: [0, 0, 0]}, lF: {a: [0, 0, 0]}, hip: J.hip, lean: l}, q = solve({...z, aN: {h: [138, -98], s: -1}, aF: {h: [140, -100], s: -1}}), u = solve({...z, aN: {a: [140 + 9 * Math.sin(t * 15), 158]}, aF: {a: [-168 - 9 * Math.sin(t * 15), 170]}}); return {...J, aN: mixJ({k: q.aN}, {k: u.aN}, suelta).k, aF: mixJ({k: q.aF}, {k: u.aF}, suelta).k};}});
  for (let i = 0; i < 16; i++) {const x = mod(hash(i) * 1300 - t * 620 * (.6 + hash(i, 3)), 1300) - 100, y = 620 + mod(hash(i, 2) * 640 + t * 120, 640); ell(c, x, y, 13, 6, ['#d8571e', '#f0a035', '#b8401a'][i % 3], t * 6 + i);}
};
F.lluvia = (c, t) => {
  const d = dist(t); c.fillStyle = lg(c, 0, 0, 0, 1180, [[0, '#050a12'], [.5, '#162a3e'], [1, '#2f536e']]); c.fillRect(-300, -300, W + 600, 1540);
  tile(c, 'esc', 1500, 700, 520, d * .35, q => {box(q, 120, 180, 1180, 520, 4, lg(q, 0, 180, 0, 700, [[0, '#1b3145'], [1, '#294a62']]), 0); poly(q, [[560, 180], [710, 70], [860, 180]], '#223c52'); box(q, 104, 168, 1212, 22, 4, '#3c6480', 0); for (let i = 0; i < 9; i++) if (i !== 4) {glow(q, 208 + i * 128, 420, 120, '255,220,120', .4, 'source-over'); box(q, 164 + i * 128, 350, 88, 124, 4, '#ffe79a', 6, '#12222f'); line(q, [[208 + i * 128, 350], [208 + i * 128, 474]], 5, '#12222f');} box(q, 660, 400, 104, 300, 4, '#16283a', 6, '#0d1a26'); cartel(q, 480, 222, 460, 70, 'ESCUELA PRIMARIA', '#0f2333', '#ffe79a', 40);});
  tile(c, 'senal', 1150, 760, 470, d * .72 + 500, q => {line(q, [[560, 760], [560, 330]], 15, '#0c1620'); q.save(); q.translate(560, 280); q.rotate(Math.PI / 4); box(q, -62, -62, 124, 124, 10, '#ffbe2c', 7); q.restore(); for (const x of [-20, 20]) {circ(q, 560 + x, 252, 10, '#14141c'); line(q, [[560 + x, 268], [560 + x, 294], [560 + x - 10, 318]], 7, '#14141c'); line(q, [[560 + x, 294], [560 + x + 10, 318]], 7, '#14141c');}});
  c.fillStyle = lg(c, 0, 1190, 0, H, [[0, '#456c86'], [.3, '#223d52'], [.75, '#0a141e'], [1, '#03070b']]); c.fillRect(-300, 1190, W + 600, H); tile(c, 'charco', 1300, 330, 1230, d, q => {for (let i = 0; i < 6; i++) ell(q, 130 + i * 210, 30 + hash(i, 3) * 230, 130, 16 + 10 * hash(i, 5), 'rgba(170,210,235,.32)');});
  const kp = fase(t) * 1 + .3, kx = 790, KS = 1.12; actor(c, kx, GY, KS, q => fig(q, solve(run(kp)), {top: '#ffcf33', sleeve: '#ffd94f', legs: '#f0b81f', shoe: '#e5482f', hs: 1.3, gorro: '#ffcf33'}, {t}), {reflejo: .2, luz: luzNieve});
  corredora(c, t, {top: '#4c78a4', sleeve: '#5a88b6', legs: '#3c4c78'}, {x: 470, reflejo: .2, polvo: '200,226,245', luz: luz('rgba(10,30,70,.34)', 'rgba(170,210,240,.14)'), run: {aN: {h: [88, -196], s: -1}}, fig: {over: (k, j) => {const [x, y] = j.aN[1]; k.save(); k.translate(x, y); k.rotate(.42 + .04 * Math.sin(t * 13)); line(k, [[0, 14], [0, -92]], 9, INK); line(k, [[0, 14], [0, -92]], 4, '#d9dde6'); k.beginPath(); k.moveTo(-92, -76); k.quadraticCurveTo(-78, -152, 0, -158); k.quadraticCurveTo(78, -152, 92, -76); for (let i = 0; i < 4; i++) k.quadraticCurveTo(92 - 46 * i - 23, -94, 92 - 46 * (i + 1), -76); k.closePath(); k.fillStyle = lg(k, -92, 0, 92, 0, [[0, '#a8231c'], [.55, '#ee4434'], [1, '#ff7560']]); k.fill(); k.lineWidth = 5; k.strokeStyle = INK; k.stroke(); for (const u of [-46, 0, 46]) {k.beginPath(); k.moveTo(0, -156); k.quadraticCurveTo(u * .9, -140, u, -78); k.lineWidth = 3; k.stroke();} line(k, [[0, -158], [0, -168]], 6, INK); k.restore();}}});
  lluvia(c, t, 210, -900, 2200, 74, '#cfe6f7', 3.4);
};
F.escalera = (c, t) => {
  const d = dist(t) * .72, m = .5; c.fillStyle = lg(c, 0, 0, 0, H, [[0, '#04100c'], [.45, '#1d5540'], [1, '#07160f']]); c.fillRect(-300, -300, W + 600, H + 600); glow(c, 560, 560, 620, '190,255,200', .34);
  c.save(); const ox = -mod(d * .8, 1200), oy = -ox * m; for (let i = -1; i < 3; i++) {const x = ox + i * 1200 + 60, y = 640 - i * 600 + oy; if (y < -500 || y > 1700) continue; box(c, x, y, 330, 420, 4, '#8a5a34', 7); line(c, [[x + 165, y], [x + 165, y + 420]], 7, INK); cartel(c, x + 10, y + 90, 310, 66, 'NO FUNCIONA', '#fbf7ec', '#cf3a2c', 38); cartel(c, x + 480, y + 40, 130, 90, `${mod(i + Math.floor(d * .8 / 1200) + 3, 9) + 2}.º`, '#0f3326', '#c9f0d8', 50);} c.restore();
  const st = 78, sh = st * m, of = mod(d, st); poly(c, [[-200, GY + 20 + 760 * m], [1300, GY + 20 - 740 * m], [1300, H + 50], [-200, H + 50]], '#0c241a'); for (let i = -9; i < 11; i++) {const x = RX + i * st - of, y = GY + 12 - (i * st - of) * m; c.fillStyle = lg(c, 0, y, 0, y + 520, [[0, '#2c5c48'], [1, '#07150f']]); c.fillRect(x, y, st + 1, H - y); c.fillStyle = '#a9d8bd'; c.fillRect(x - 6, y, st + 10, 11); c.fillStyle = '#0a1c14'; c.fillRect(x - 6, y + 11, st + 6, 5);} 
  c.save(); for (let i = -9; i < 11; i++) {const x = RX + i * st * 1.5 - mod(d, st * 1.5), y = GY - 60 - (x - RX) * m; line(c, [[x, y], [x, y - 170]], 9, '#0a1c14');} line(c, [[-60, GY - 232 + (RX + 60) * m], [1140, GY - 232 - (1140 - RX) * m]], 24, INK); line(c, [[-60, GY - 232 + (RX + 60) * m], [1140, GY - 232 - (1140 - RX) * m]], 13, '#c4703a'); c.restore();
  const b = Math.sin(TAU * fase(t)) * 9, bolsa = (k, x, y) => {k.save(); k.translate(x, y); k.rotate(rad(b)); line(k, [[-14, 18], [0, 0], [14, 18]], 5, INK); circ(k, -9, 14, 11, '#6fae4c', 4); line(k, [[10, 18], [20, -12]], 13, INK); line(k, [[10, 18], [20, -12]], 7, '#e2b878'); box(k, -25, 18, 50, 56, 4, '#d9a05c', 5); k.restore();};
  corredora(c, t, {top: '#8a5aa8', sleeve: '#9a6ab8', legs: '#3f4f86'}, {gy: GY + 4, proyecta: 0, pared: [-120, 46, .5], luz: luz('rgba(0,40,30,.34)', 'rgba(200,255,210,.14)'), polvo: '190,230,205', run: {lean: 24, tilt: -14, aN: {a: [18 + b, 10 + b]}, aF: {a: [30 - b, 22 - b]}}, fig: {mid: (k, j) => bolsa(k, j.aF[1][0], j.aF[1][1]), over: (k, j) => bolsa(k, j.aN[1][0], j.aN[1][1])}});
};
const factura = (c, x, y, s, r, i) => {c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); box(c, -130, -84, 260, 168, 5, '#fbf5e8', 5); txt(c, ['RENTA', 'LUZ', 'HOSPITAL', 'AGUA', 'ESCUELA'][i % 5], -108, -52, 30, '#2a2430', {al: 'left', w: 800}); for (let k = 0; k < 4; k++) line(c, [[-106, -16 + k * 20], [30 + 60 * hash(k, i), -16 + k * 20]], 5, '#b9b0a8'); c.save(); c.translate(44, 18); c.rotate(-.2); c.strokeStyle = '#d9291c'; c.lineWidth = 7; c.strokeRect(-84, -30, 168, 60); txt(c, 'VENCIDA', 0, 1, 36, '#d9291c', {w: 900}); c.restore(); c.restore();};
F.facturas = (c, t) => {
  const d = dist(t), a = t - beat(19); c.fillStyle = lg(c, 0, 0, 0, H, [[0, '#160406'], [.5, '#a02a20'], [.66, '#5c1410'], [1, '#0c0203']]); c.fillRect(-300, -300, W + 600, H + 600); glow(c, 600, 900, 760, '255,110,70', .5); c.fillStyle = lg(c, 0, GY, 0, H, [[0, '#3a0d0c'], [1, '#080102']]); c.fillRect(-300, GY - 8, W + 600, H);
  const vu = (N, s0, s1, sp, sd) => {for (let i = 0; i < N; i++) {const x = mod(hash(i, sd) * 1900 - t * sp * (.8 + .4 * hash(i, sd + 1)), 1900) - 400, y = 420 + hash(i, sd + 2) * 860 + 40 * Math.sin(t * 5 + i); factura(c, x, y, lerp(s0, s1, hash(i, sd + 3)), (hash(i, sd + 4) - .5) * 1.4 + t * (hash(i, sd + 5) - .5) * 5, i);}}; vu(13, .4, .65, 1700, 1);
  corredora(c, t, {top: '#e8e4f0', sleeve: '#f3f0f8', legs: '#4c5e98'}, {luz: luz('rgba(110,0,0,.32)', 'rgba(255,150,110,.2)'), polvo: '255,170,140', run: {lean: 22}}); vu(6, .75, 1.15, 2900, 9);
};
F.pasillo = (c, t) => {
  const d = dist(t); c.fillStyle = lg(c, 0, 0, 0, 700, [[0, '#050a1c'], [1, '#2a5290']]); c.fillRect(-300, -300, W + 600, 800 + 600);
  tile(c, 'lock', 1260, 800, 420, d * .75, q => {for (const x of [150, 780]) {glow(q, x + 80, 40, 300, '210,230,255', .6, 'source-over'); box(q, x, 34, 170, 15, 6, '#fff', 0);} cartel(q, 350, 130, 470, 88, 'OBRA ESCOLAR · HOY 6 PM', '#fbf7ec', '#cf3a2c', 34); for (let i = 0; i < 12; i++) {const x = i * 105, k = i === 7 ? '#f0a52a' : i % 2 ? '#3565b4' : '#2d5aa6'; box(q, x, 280, 105, 500, 3, lg(q, x, 0, x + 105, 0, [[0, shade(k, -.12)], [.5, k], [1, shade(k, -.2)]]), 5, '#132a5a'); for (let j = 0; j < 4; j++) line(q, [[x + 30, 312 + j * 15], [x + 76, 312 + j * 15]], 5, '#132a5a'); box(q, x + 78, 520, 12, 44, 4, '#cfd8ea', 3, '#132a5a');}});
  c.fillStyle = lg(c, 0, 1196, 0, H, [[0, '#a9c8f0'], [.25, '#5f86c4'], [.7, '#12234c'], [1, '#050a18']]); c.fillRect(-300, 1196, W + 600, H); c.fillStyle = '#132a5a'; c.fillRect(-300, 1190, W + 600, 12); tile(c, 'psu', 800, 40, 1380, d * 1.15, q => {for (let i = 0; i < 3; i++) {q.fillStyle = 'rgba(255,255,255,.45)'; q.fillRect(i * 266, 8, 130, 8);}});
  corredora(c, t, {top: '#e79ac0', sleeve: '#f0aecf', legs: '#f0ecf4'}, {reflejo: .16, luz: luz('rgba(20,30,110,.28)', 'rgba(210,230,255,.16)'), polvo: '220,235,255', run: {aN: {h: [82, -168], s: -1}}, fig: {front: (k, j) => {const [x, y] = j.aN[1]; k.save(); k.translate(x + 4, y); k.rotate(.35); for (const [u, v, col] of [[-22, -50, '#ffd34d'], [22, -52, '#ff6d5a'], [0, -70, '#f7a6d0'], [-8, -40, '#8fc1ff'], [14, -36, '#ffb347']]) {line(k, [[0, 0], [u, v]], 5, '#3f8a4a'); for (let i = 0; i < 6; i++) circ(k, u + 9 * Math.cos(i * TAU / 6), v + 9 * Math.sin(i * TAU / 6), 8, col, 0); circ(k, u, v, 15.5, null, 3.4); circ(k, u, v, 6, '#fff3c0');} poly(k, [[-28, -30], [28, -30], [5, 28], [-5, 28]], '#6fc39a', 5); k.restore();}}});
};
F.metro = (c, t) => {
  const d = dist(t); c.fillStyle = '#05070b'; c.fillRect(-300, -300, W + 600, H + 600); tile(c, 'azul', 640, 330, 330, d * .5, q => {for (let i = 0; i < 16; i++) for (let j = 0; j < 7; j++) {q.fillStyle = `rgba(190,210,200,${.05 + .06 * hash(i, j)})`; q.fillRect(i * 40 + 2, j * 46 + 2, 36, 42);}});
  tile(c, 'tren', 1500, 560, 640, -t * 2300, q => {box(q, 4, 30, 1490, 500, 26, lg(q, 0, 30, 0, 530, [[0, '#a8b2bd'], [.5, '#dfe5ea'], [1, '#6b7580']]), 8); q.fillStyle = '#d9372a'; q.fillRect(8, 336, 1482, 40); for (let i = 0; i < 6; i++) {const x = 60 + i * 240; if (i % 3 === 1) {box(q, x, 90, 170, 430, 8, '#c5ced6', 6); box(q, x + 24, 120, 122, 180, 8, '#fff2b0', 5);} else {box(q, x, 110, 190, 190, 12, '#fff2b0', 7); circ(q, x + 60, 236, 26, '#3a4450'); q.fillStyle = '#3a4450'; q.fillRect(x + 30, 256, 62, 42);}}});
  c.save(); c.globalCompositeOperation = 'screen'; c.fillStyle = lg(c, 0, 640, 0, 1300, [[0, 'rgba(255,240,170,.18)'], [1, 'rgba(255,240,170,.02)']]); c.fillRect(-300, 640, W + 600, 700); c.restore();
  tile(c, 'colu', 760, 900, 330, d * .8, q => {box(q, 330, 0, 78, 860, 4, lg(q, 330, 0, 408, 0, [[0, '#1c242c'], [.5, '#4a5a66'], [1, '#161d24']]), 6); cartel(q, 300, 260, 138, 48, 'CENTRO', '#14181d', '#ffd34d', 27);});
  c.fillStyle = lg(c, 0, 1190, 0, H, [[0, '#66727c'], [.3, '#333c44'], [.75, '#0c1013'], [1, '#040506']]); c.fillRect(-300, 1190, W + 600, H); c.fillStyle = '#ffc93a'; c.fillRect(-300, 1186, W + 600, 24); tile(c, 'plat', 700, 60, 1390, d * 1.2, q => {for (let i = 0; i < 5; i++) line(q, [[i * 140, 20], [i * 140 + 80, 20]], 4, 'rgba(255,255,255,.16)');});
  corredora(c, t, {top: '#4f8a68', sleeve: '#5c9a76', legs: '#3f7056'}, {reflejo: .12, luz: luz('rgba(0,10,20,.36)', 'rgba(255,240,170,.18)'), polvo: '200,205,210', run: {lean: 21}});
};
F.caida = (c, t) => { // tropieza, cae agachada, sube a «listos» con el golpe y sale disparada
  const t0 = beat(22), arr = beat(23), g = beat(23.5), a = t - t0, d = V * (t < g ? .30 * (1 - Math.exp(-a / .16)) * 1 : .3 + Math.pow(Math.max(0, t - g), 1.5) * 1.4); 
  c.fillStyle = lg(c, -0, 0, 0, 1240, [[0, '#1c0508'], [.35, '#a82418'], [.75, '#f2622c'], [1, '#ffa24a']]); c.fillRect(-300, -300, 1700, 1800); glow(c, 600, 900, 700, '255,190,90', .7); circ(c, 600, 900, 300, '#ffe9a0'); glow(c, 600, 900, 420, '255,240,170', .6);
  tile(c, 'mont', 1500, 300, 1010, d * .1, q => {q.fillStyle = '#7a1c1c'; q.beginPath(); q.moveTo(0, 300); for (let x = 0; x <= 1500; x += 20) q.lineTo(x, 120 + 50 * Math.sin(x / 1500 * TAU * 2 + 1) + 22 * Math.sin(x / 1500 * TAU * 5)); q.lineTo(1500, 300); q.fill();}); tile(c, 'mont2', 1500, 800, 1150, d * .4, q => {q.fillStyle = '#2c080c'; q.beginPath(); q.moveTo(0, 800); for (let x = 0; x <= 1500; x += 20) q.lineTo(x, 50 + 16 * Math.sin(x / 1500 * TAU * 4)); q.lineTo(1500, 800); q.fill();}); c.fillStyle = '#0a0204'; c.fillRect(-300, GY - 2, 1700, 1200);
  const J0 = solve(run(fase(Math.min(t, t0 + .12)), {})), caido = solve({hip: [-34, -64], lean: rad(58), tilt: rad(20), look: rad(52), lN: {p: [-82, -10], ft: 40}, lF: {p: [-104, -12], ft: 36}, aN: {h: [58, -10], s: -1}, aF: {h: [84, -10], s: -1}}), J1 = solve(run(fase(t), {lean: 26})), k = ss(t0 + .05, t0 + .2, t), u = out(g - .02, g + .15, t);
  // de la caída a la salida de atletismo: manos en el suelo y rodilla atrás; luego cadera arriba y mirada al frente
  const marcas = solve(TACO), listos = solve({...LISTA, hip: [-14, -122], lean: rad(76), tilt: rad(-40), look: rad(8)}), m = ss(t0 + .2, t0 + .38, t), l = back(arr - .03, arr + .1, t, 1.2); J0.ha = J1.ha = HA;
  const J = mixJ(mixJ(mixJ(mixJ(J0, caido, k), marcas, m), listos, l), J1, u);
  for (let i = 0; i < 26; i++) {const e = t < g ? t - (t0 + .17) : t - g; if (e < 0) break; const v = 260 + 620 * hash(i, 1), an = -2.6 + 2.1 * hash(i, 2), r = (4 + 9 * hash(i, 3)) * cl(1 - e * 1.6); if (r > 0) circ(c, 560 + 60 * (hash(i, 4) - .5) + Math.cos(an) * v * e, GY - 6 + Math.sin(an) * v * e + 900 * e * e, r, '#1c0508');}
  actor(c, RX + 10, GY, RS, q => fig(q, J, {tails: true, top: '#0a0204', legs: '#0a0204', len: 128}, {t, w: z => 1 - .72 * ss(t0 + .1, t0 + .34, z) + .74 * ss(g, g + .22, z), sil: '#0c0305', silr: '#ff3b28', hair: {hang: .1}}), {sombra: 0});
};
F.valla = (c, t) => { // ahora corre él y ella no deja de correr a su lado
  const d = dist(t) * .8, t0 = beat(24), fin = beat(26.6), k = ss(fin + .02, fin + .4, t), dv = t < fin ? d : dist(fin) * .8 + V * .8 * .3 * (1 - Math.exp(-(t - fin) / .3));
  estadio(c, dv, t, {ys: [1056, 1084, 1118, 1160, 1700, 1800]});
  const w = z => 1 - .6 * ss(fin + .1, fin + .6, z), p = fase(t), gan = (x) => solve({hip: [0, -122 - 5 * Math.abs(Math.sin((t - fin) * 9))], lean: rad(-8), tilt: rad(-12), look: rad(-14), lN: {p: [26, -9]}, lF: {p: [-24, -9]}, aN: {a: [152 + 5 * Math.sin(t * 15), 160]}, aF: {a: [-160, -168]}});
  for (const [x, i, o] of [[460, 0, .2], [560, 1, .55]]) actor(c, x - 60 * ss(t0, fin, t) - 170 * k, 1108, 1.12, q => fig(q, solve(run(p + o)), {...RIV[i], hair: '#2a2230', cap: true}, {t}), {luz: luzSol, sombra: .3});
  const xm = 790 + (fin - t) * V * .8; if (t < fin + .02 && xm < 1300) {for (const [x, y] of [[xm + 14, 1084], [xm - 12, 1150]]) {line(c, [[x, y], [x, y - 200]], 11, INK); line(c, [[x, y], [x, y - 200]], 6, '#f6f2ea');} line(c, [[xm - 12, 1040], [xm + 14, 970]], 7, RED);}
  actor(c, 690 + 40 * ss(t0, fin, t), 1130, 1.22, q => fig(q, mixJ(solve(run(p + .5)), gan(), k), {top: '#f0a52a', legs: '#3a4270', hair: '#2a2740', cap: true, jersey: '#d8871c', num: '7'}, {t, over: (z, j) => {if (t < fin) return; for (const s of [-1, 1]) {const m = mechon(j.sh[0] + 6, j.sh[1] + 40 + s * 6, 120, t, w, s, {}); line(z, m, 11, INK); line(z, m, 6, RED);}}}), {luz: luzSol, sombra: .4});
  c.fillStyle = lg(c, 0, 1196, 0, H, [[0, '#4a2a1e'], [.3, '#2c1713'], [1, '#070304']]); c.fillRect(-300, 1200, W + 600, H);
  tile(c, 'reja', 600, 250, 965, dv * 1.0, q => {q.strokeStyle = 'rgba(230,225,230,.3)'; q.lineWidth = 2.4; for (let x = -240; x < 860; x += 24) {q.beginPath(); q.moveTo(x, 14); q.lineTo(x + 226, 240); q.moveTo(x, 240); q.lineTo(x + 226, 14); q.stroke();} line(q, [[0, 12], [600, 12]], 12, '#8f93a4'); line(q, [[300, 8], [300, 250]], 15, '#5e6274');});
  const L = {...MAMA, edad: EDAD(t)}, J = solve(run(p)), l = Math.atan2(J.sh[0] - J.hip[0], J.hip[1] - J.sh[1]), z = {lN: {a: [0, 0, 0]}, lF: {a: [0, 0, 0]}, hip: J.hip, lean: l}, br = solve({...z, aN: {a: [128 + 14 * Math.sin(t * 19), 158 + 10 * Math.sin(t * 19)]}, aF: {a: [30, 120]}}), al = ss(beat(25), beat(25.4), t);
  pisadas(c, t, 430, GY + 14, RS, '170,120,90', V * (1 - k), t0); const JJ = {...J, aN: mixJ({k: J.aN}, {k: br.aN}, al).k};
  JJ.ha = HA; actor(c, 440, GY + 12, RS, q => fig(q, mixJ(JJ, gan(), k), L, {t, w}), {luz: luzSol});
  if (t > fin) confeti(c, t - fin, 70);
};

// ---------- la vuelta a la cocina ----------
const E20 = (c, t) => { // «¿Ya comiste?»
  const t0 = 27.33, z = 1.10; cam(c, z, 580, 1010, 550, 1000); const da = ss(t0, t0 + .5, t), gira = ss(28.35, 28.65, t), saca = ss(28.68, 29.12, t);
  cocina(c, t, {chaqueta: 1, jr: .05 * saca * Math.sin(t * 30),
    m: () => actor(c, 330, GY, S0, q => fig(q, solve(parado(t, {lean: 8 + 8 * da, tilt: 4, look: 10, aN: {h: mix2([50, -128], [112, -112], da), s: -1}, aF: {h: mix2([56, -122], [104, -106], da), s: -1}})), MAMA, {t, w: s => .42 * (1 - ss(t0 - .1, t0 + .55, s)), hair: {hang: .06, pull: s => .2 * Math.exp(-Math.pow((s - 27.8) / .2, 2))}}), {luz: luzCocina}),
    h: () => {const f = gira > .5; actor(c, 836, GY, S0 * 1, q => {q.scale(Math.max(.25, Math.abs(1 - 2 * gira)), 1); fig(q, solve(parado(t, {s: 2, lean: 2 + 4 * saca, look: 4 - 8 * saca, tilt: -4 * saca, aN: {h: f ? mix2([20, -110], [66, -196], saca) : [-12, -118], s: -1}, aF: {h: f ? mix2([16, -108], [58, -186], saca * .6) : [-6, -114], s: -1}})), HIJO, {t});}, {flip: !f, luz: luzCocina});}});
  globo(c, '¿Ya comiste?', 384, 640, 372, 716, back(27.46, 27.72, t) * (1 - ss(29.0, 29.12, t)));
};
const medalla = (c, x, y, s, br = -1) => {c.save(); c.translate(x, y); c.scale(s, s); for (const [k, col] of [[-1, '#c9281e'], [1, '#ee4434']]) {poly(c, [[k * 16 - 20, 0], [k * 16 + 20, 0], [k * 6 + 24, 300], [k * 6 - 24, 300]], col, 8); poly(c, [[k * 16 - 6, 4], [k * 16 + 6, 4], [k * 6 + 7, 296], [k * 6 - 7, 296]], '#fbf5ea');} box(c, -20, 288, 40, 34, 8, '#e0a63a', 8);
  c.save(); c.translate(0, 442); circ(c, 0, 0, 136, rg(c, -40, -50, 230, [[0, '#ffe58c'], [.5, '#f3b93a'], [1, '#b9771a']]), 11); circ(c, 0, 0, 114, null, 5, '#a8690f'); circ(c, 0, 0, 111, null, 3, '#ffeeb0');
  c.save(); c.translate(-2, 30); c.scale(.43, .43); fig(c, solve(run(.21)), {top: '#8a5210', legs: '#8a5210', tails: true, len: 110}, {t: 3.02, w: uno, sil: '#8a5210', silr: '#8a5210'}); c.restore(); txt(c, 'CAMPEONA', 0, 55, 28, '#7a430a', {w: 900, ls: 1}); txt(c, '400 M', 0, 85, 25, '#7a430a', {w: 900, ls: 1});
  if (br >= 0 && br <= 1) {c.beginPath(); c.arc(0, 0, 131, 0, TAU); c.clip(); c.globalCompositeOperation = 'screen'; c.rotate(.5); const bx = lerp(-260, 260, br); c.fillStyle = lg(c, bx - 70, 0, bx + 70, 0, [[0, 'rgba(255,255,255,0)'], [.5, 'rgba(255,252,230,.85)'], [1, 'rgba(255,255,255,0)']]); c.fillRect(bx - 70, -260, 140, 520);} c.restore(); c.restore();};
const E21 = (c, t) => { // lo que había debajo de la chaqueta
  const T = 29.15, a = t - T, sac = inn(T - .06, T + .3, t), toca = ss(30.35, 30.8, t); cam(c, 1.12 - .08 * out(T, T + .5, t) + .10 * ss(29.6, 31.6, t), 520, 900, 520 + 10 * Math.sin(a * 60) * Math.exp(-a * 9) * (a > 0 ? 1 : 0), 900);
  c.drawImage(layer('tabla', 1300, H, q => {q.fillStyle = lg(q, 0, 0, 0, H, [[0, '#150d09'], [.4, '#6b4a30'], [.65, '#543823'], [1, '#100a07']]); q.fillRect(0, 0, 1300, H); for (let x = 0; x < 1300; x += 186) {q.fillStyle = 'rgba(0,0,0,.3)'; q.fillRect(x, 0, 6, H); q.fillStyle = 'rgba(255,220,170,.05)'; q.fillRect(x + 6, 0, 5, H);} box(q, -40, 470, 1400, 92, 8, lg(q, 0, 470, 0, 562, [[0, '#9a673e'], [1, '#5f3c22']]), 10); line(q, [[-20, 486], [1300, 486]], 4, 'rgba(255,226,180,.25)');}), -110, 0);
  glow(c, 420, 520, 760, '255,190,100', .42);
  const aire = Math.exp(-Math.max(0, a) * 1.6), an = a < 0 ? 0 : .32 * Math.sin(a * 7.4) * aire * (1 - toca) + .012 * Math.sin(t * 2);
  carta(c, 742, 890, 2.05, .07 + .03 * Math.sin(a * 9) * aire); circ(c, 736, 742, 10, '#d9473a', 5);
  c.save(); c.translate(462, 566); c.rotate(an); medalla(c, 0, 0, 1.0, (a - .55) / .55 < 1 ? (a - .55) / .55 : (a - 1.6) / .6); c.restore(); for (const [w, k] of [[40, INK], [20, '#d9a94a']]) line(c, [[462, 520], [462, 578], [500, 582], [506, 552]], w, k);
  if (toca > 0) {const hx = lerp(1010, 640, toca), hy = lerp(1420, 1096, toca); c.save(); mano(c, hx, hy, Math.PI + .72, '#f5b02e', 56); c.restore();}
  if (sac < 1) {c.save(); c.translate(490 + sac * 1100, 540 - 260 * Math.sin(sac * 2.2) * .5); c.rotate(-.05 + sac * .9); c.scale(3.5, 3.5); chaqueta(c, 0, 0, 1); c.restore();}
};
const E22 = (c, t) => { // no dice nada: se queda mirándola
  const t0 = 31.55, z = 1.05 + .19 * ss(t0, 38.6, t), baja = ss(33.2, 36.2, t); cam(c, z, lerp(596, 630, ss(t0, 38, t)), lerp(1010, 990, ss(t0, 38, t)), 550, 985);
  const w = Math.sin(t * 4.2), gx = 96 + 13 * w, vu = ss(t0 + .1, t0 + .85, t);
  cocina(c, t, {medalla: 1,
    m: () => actor(c, 330, GY, S0, q => fig(q, solve({hip: [-4, -121], lean: rad(20 + 1.2 * w), tilt: rad(7), look: rad(26), lN: {p: [14, -9]}, lF: {p: [-18, -9]}, aN: {h: [gx, -100 - 2 * Math.cos(t * 4.2)], s: -1}, aF: {h: [84, -98], s: -1}}), MAMA, {t, over: (k, j) => {const p = j.aN[1]; rr(k, p[0] - 9, p[1] + 4, 34, 11, 5); k.fillStyle = '#8fd0c4'; k.fill(); k.lineWidth = 4; k.strokeStyle = INK; k.stroke();}, hair: {hang: .02, sway: 1.6, pull: s => .11 * Math.sin(s * 4.2 - .9)}}), {luz: luzCocina}),
    h: () => actor(c, 812, GY, S0, q => {const J = solve(parado(t * .8, {s: 2, lean: 2 + 2 * baja, tilt: 1 + 6 * baja, look: lerp(-16, 5, vu) + 7 * baja, aN: {a: [6, 14]}, aF: {h: [-40, -104 + 6 * baja], s: 1}}));
      fig(q, J, HIJO, {t, behind: (k, j) => {const p = j.aF[1]; k.save(); k.translate(p[0] - 4, p[1] - 6); k.rotate(.05 + .03 * Math.sin(t * 1.6)); chaqueta(k, 0, 0, .4); k.restore();}});}, {flip: 1, luz: luzCocina})});
  // «Mamá, yo...»: se escribe despacio y los puntos caen uno a uno
  const M = 'Mamá, yo...', let8 = Math.floor(cl((t - 34.45) / .55) * 8), pts = [35.25, 35.65, 36.05].filter(q => t > q).length;
  globo(c, M, 742, 612, 806, 702, back(34.2, 34.45, t), let8 + pts);
};

// ---------- luces de cada escena ----------
// foco fijo; y foco de paso: lámparas que se repiten en el decorado y la barren mientras corre
const foco = (x, y, rgb, i, o = {}) => ({p: [x, y], rgb, i, ...o});
const paso = (per, x0, v, y, rgb, i, o = {}) => {const dx = mod(x0 - v + per / 2 - RX, per) - per / 2; return {p: [RX + dx, y], rgb, i: i * Math.exp(-Math.pow(dx / (per * (o.radio || .28)), 2)), ...o};};
const FAROL = '255,214,130', LUNA = '120,160,255', dn = t => t < D ? 380 : dist(t) + 380;
/** tono: [sombras, luces] sumadas en el etalonaje; foso: oscuridad alrededor; haz: rayos en pantalla {p, a, rgb, abre, n}. */
const noche = v => t => ({frio: '8,16,62', si: .56, suelo: '22,38,104', focos: [foco(60, 420, LUNA, .55, {sombra: 1, largo: .36, estira: 1.5}), paso(1180, 612, v(t) * .55 + 380, 606, FAROL, 1, {sombra: .95, largo: .42, estira: 1.15})], tono: [[-2, 2, 12], [10, 4, -8]], foso: [540, 900, '46,58,112', .8]});
const cocinaL = {frio: '34,14,20', si: .6, suelo: '46,22,16', focos: [foco(560, 560, '255,206,128', .95, {sombra: .9, largo: .26, estira: .8}), foco(120, 760, '120,160,255', .34)], tono: [[-4, 0, 8], [12, 4, -10]], foso: [560, 930, '104,72,62', .62], haz: {p: [560, 640], a: Math.PI / 2, rgb: '255,196,110', abre: .95, n: 6, f: .4}};
const cuartoL = (x, y, rgb, i, x2, y2, rgb2, i2, foso) => ({frio: '8,10,48', si: .6, suelo: '10,14,48', focos: [foco(x, y, rgb, i, {sombra: .85, largo: .3}), foco(x2, y2, rgb2, i2, {sombra: .4, largo: .26})], tono: [[-2, 1, 10], [8, 3, -6]], foso});
const estadioL = x => ({frio: '62,8,48', si: .62, suelo: '96,22,34', focos: [foco(x, 640, '255,206,118', 1, {sombra: .95, largo: .52, estira: 1.5, filo: 1.25}), foco(140, 380, '255,120,110', .34)], tono: [[4, -3, 10], [12, 4, -12]], foso: [620, 860, '116,64,84', .8], haz: {p: [x, 700], a: Math.PI * .8, rgb: '255,176,92', abre: 2.5, n: 11, f: .42}, aire: ['255,150,70', .16]});
const tubos = (per, x0, v, frio, suelo, rgb, foso, aire) => ({frio, si: .54, suelo, focos: [paso(per, x0, v, 470, rgb, 1.05, {sombra: .7, largo: .26, radio: .34}), foco(1000, 760, rgb, .4, {sombra: .9, largo: .36, estira: 1.2})], tono: [[-3, 2, 8], [6, 6, 2]], foso, aire});
const detalle = {frio: '10,14,62', si: .5, focos: [foco(1000, 260, '255,214,146', 1), foco(20, 900, LUNA, .4)], tono: [[-2, 2, 12], [10, 4, -8]], foso: [600, 860, '60,66,116', .75], haz: {p: [900, 300], a: Math.PI * .7, rgb: '255,210,140', abre: .8, n: 5, f: .2}};
const LUCES = {
  E1: () => cocinaL, E20: () => cocinaL, E22: () => cocinaL, E2: () => estadioL(815),
  E3: () => cuartoL(132, 1030, '255,178,92', .9, 800, 700, '150,186,255', .7, [420, 980, '64,66,120', .8]),
  E4: t => {const a = 1 - inn(10.02, 10.5, t); return cuartoL(860, 960, '190,224,255', .12 + .95 * a, 100, 600, '96,120,220', .4, [lerp(420, 640, a), 1000, '58,64,120', .8]);},
  E5: () => cuartoL(800, 1020, '255,120,76', .95, 110, 800, '120,160,255', .5, [640, 1020, '76,58,108', .82]),
  E6: noche(() => 400), E10: noche(() => 380), nieve: noche(dn), E7: () => detalle, E8: () => detalle, E9: () => detalle,
  hospital: t => tubos(680, 275, dist(t) * .8, '2,40,52', '10,70,72', '214,255,248', [540, 900, '56,104,108', .75], ['170,255,240', .12]),
  bus: t => ({frio: '44,8,66', si: .6, suelo: '48,14,60', focos: [foco(900, 900, '255,170,112', .9, {sombra: .8, largo: .46, estira: 1.3}), foco(120, 420, '255,110,170', .4)], tono: [[2, -3, 12], [12, 2, -6]], foso: [600, 900, '104,56,100', .8], aire: ['255,130,110', .18]}),
  cafe: t => ({frio: '52,6,58', si: .54, suelo: '44,8,50', focos: [paso(650, 325, dist(t) * .5, 440, '255,232,176', 1, {sombra: .85, largo: .3, radio: .34}), foco(1000, 800, '110,226,232', .42)], tono: [[2, -3, 10], [10, 4, -4]], foso: [540, 900, '108,60,98', .78], aire: ['255,170,170', .1]}),
  oficina: t => ({frio: '4,10,52', si: .62, suelo: '6,14,52', focos: [foco(980, 520, '150,196,255', .85, {sombra: .7, largo: .4, estira: 1.2}), paso(640, 180, dist(t) * .7, 400, '214,230,255', .7, {radio: .2})], tono: [[-4, 0, 14], [2, 6, 8]], foso: [580, 900, '52,66,124', .8], aire: ['90,140,255', .2]}),
  almacen: t => ({frio: '56,18,6', si: .58, suelo: '44,14,4', focos: [paso(900, 450, dist(t) * .4, 450, '255,234,164', 1.05, {sombra: 1, largo: .38, radio: .32}), foco(1000, 700, '255,180,90', .5, {sombra: 1, largo: .4, estira: 1.3})], tono: [[-2, 0, 10], [12, 5, -12]], foso: [540, 900, '112,78,58', .82], aire: ['255,200,110', .12]}),
  bici: () => ({frio: '110,40,20', si: .46, suelo: '112,52,16', focos: [foco(800, 520, '255,246,196', 1, {sombra: .85, largo: .46, estira: 1.6, filo: 1.2})], tono: [[4, 0, 6], [10, 6, -10]], foso: [560, 860, '150,104,74', .72], haz: {p: [820, 420], a: Math.PI * .72, rgb: '255,236,170', abre: 1.1, n: 8, f: .3}, aire: ['255,240,180', .16]}),
  lluvia: t => ({frio: '4,18,48', si: .6, suelo: '6,22,44', focos: [foco(1000, 640, '150,208,255', .72, {sombra: .5, largo: .4}), paso(1150, 300, dist(t) * .72 + 500, 900, '255,206,110', .8, {sombra: .5, largo: .36, radio: .22})], tono: [[-4, 2, 12], [6, 5, 0]], foso: [580, 900, '60,84,112', .78], aire: ['120,180,220', .16]}),
  escalera: () => ({frio: '0,26,22', si: .6, focos: [foco(840, 430, '222,255,206', .95), foco(100, 900, '70,190,150', .3)], tono: [[-4, 3, 4], [6, 8, -6]], foso: [600, 820, '58,96,80', .8], haz: {p: [820, 380], a: Math.PI * .66, rgb: '200,255,200', abre: .8, n: 5, f: .2}}),
  facturas: () => ({frio: '60,0,10', si: .62, suelo: '44,2,6', focos: [foco(900, 700, '255,150,96', .95, {sombra: .8, largo: .44, estira: 1.4}), foco(150, 500, '255,60,50', .45)], tono: [[4, -4, 4], [12, 2, -8]], foso: [580, 900, '118,50,52', .8], aire: ['255,120,70', .18]}),
  pasillo: t => tubos(630, 235, dist(t) * .75, '10,20,82', '30,52,120', '236,244,255', [540, 900, '66,86,136', .75], ['180,210,255', .1]),
  metro: t => ({frio: '2,12,26', si: .64, suelo: '8,16,24', focos: [foco(860, 760, '255,236,170', .82 + .1 * Math.sin(t * 21), {sombra: .7, largo: .5, estira: 1.3}), foco(220, 700, '255,226,160', .4)], tono: [[-4, 1, 8], [10, 6, -8]], foso: [560, 900, '70,78,92', .8], aire: ['255,230,160', .14]}),
  caida: () => ({frio: '20,0,8', si: 0, focos: [foco(1000, 560, '255,190,96', .85, {filo: .8, suave: 0}), foco(180, 560, '255,120,60', .55, {filo: .7, suave: 0})], tono: [[4, -3, 6], [10, 3, -10]], foso: [600, 860, '128,60,58', .7], haz: {p: [600, 900], a: -Math.PI / 2, rgb: '255,190,100', abre: 2.9, n: 10, f: .1}}),
  valla: () => estadioL(815),
};
const esc = (a, b, f, N = 1, o = {}) => ({a, b, f, N, ...o});
const ESC = [esc(0, 4.13, E1, 4), esc(4.13, 7.7, E2, 14, {sal: [7.45, 7.7], fija: t => ss(DISP, DISP + .32, t)}), esc(7.7, 9.6, E3, 5, {ent: .2}), esc(9.6, 11.1, E4, 8), esc(11.1, 12.36, E5, 5, {sal: [12.24, 12.36]}), esc(12.36, G1, E6, 8, {ent: .12}), esc(G1, G2, E7, 12), esc(G2, G3, E8, 12), esc(G3, G4, E9, 12), esc(G4, 14.57, E10, 6)];
const M = [['nieve', 0, 4], ['hospital', 4, 6], ['bus', 6, 8], ['cafe', 8, 10], ['oficina', 10, 12], ['almacen', 12, 14], ['bici', 14, 16], ['lluvia', 16, 18], ['escalera', 18, 19], ['facturas', 19, 20], ['pasillo', 20, 21], ['metro', 21, 22], ['caida', 22, 24], ['valla', 24, 28]];
for (const [k, a, b] of M) ESC.push(esc(a ? beat(a) : 14.57, b === 28 ? 27.33 : beat(b), F[k], 16, {golpe: a === 0 ? 1 : .55, k, fija: () => 1}));
ESC.push(esc(27.33, 29.12, E20, 4), esc(29.12, 31.55, E21, 10, {golpe: .5}), esc(31.55, 39, E22, 3));
for (const e of ESC) e.luces = LUCES[e.k || e.f.name] || (() => ({focos: [], frio: '10,12,40', si: 0}));
module.exports = {ESC, LUZ};
