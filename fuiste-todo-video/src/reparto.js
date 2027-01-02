// Ella (pelo cobrizo suelto, siempre con su cámara instantánea) y él (rizos negros). De perfil, con el modelo sencillo de los otros vídeos.
const n = require('./nucleo'), G = require('./gente');
const {TAU, INK, cl, lerp, ss, rad, mezcla, shade, line, circ, ell, poly, box, rr, fig, solve, mechon, tubo, C, TOR} = n, {enCabeza, falda, recto, caminar} = G;
const PIEL = '#fdfdff', COBRE = '#b5482a', BRILLO = '#ec8a55', NEGRO = '#1d1820';
const SE = 1.92, SL = 2.06; // tamaño de ella y de él

// ---------- cosas que llevan ----------
/** Cámara instantánea de perfil: el objetivo mira hacia +x. */
const camara = (c, x, y, r = 0, s = 1) => {c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); box(c, 6, -9, 13, 18, 4, '#2b2b38', 4); box(c, -14, -17, 22, 33, 5, '#f4ecd8', 4.5); c.fillStyle = '#e2533f'; c.fillRect(-11.5, 1, 17, 3.4); c.fillStyle = '#f2b632'; c.fillRect(-11.5, 4.4, 17, 3.4); c.fillStyle = '#3aa6a0'; c.fillRect(-11.5, 7.8, 17, 3.4); box(c, -6, -24, 11, 8, 2.5, '#2b2b38', 3.5); c.restore();};
/** Estuche del anillo. (x, y) = bisagra; ab = 0 cerrado … 1 abierto. */
const estuche = (c, x, y, r, s, ab, t) => {c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); c.save(); c.translate(-13, -8); c.rotate(-1.75 * ab); box(c, 0, -13, 27, 14, 5, '#a3203a', 4); c.fillStyle = '#c93a54'; c.fillRect(4, -10, 17, 3); c.restore(); if (ab > .25) {c.beginPath(); c.arc(1, -11, 6.5, 0, TAU); c.lineWidth = 5.6; c.strokeStyle = INK; c.stroke(); c.lineWidth = 2.6; c.strokeStyle = '#ffd35a'; c.stroke(); poly(c, [[1, -15], [-4, -20], [-1.5, -24], [3.5, -24], [6, -20]], '#d8f4ff', 2);} box(c, -13, -8, 27, 17, 5, '#a3203a', 4); c.fillStyle = '#7d1730'; c.fillRect(-10.5, 3, 22, 3.6); if (ab > .5) {const k = .6 + .4 * Math.sin(t * 6); for (const g of [0, Math.PI / 2]) line(c, [[1 - 15 * k * Math.cos(g), -21 - 15 * k * Math.sin(g)], [1 + 15 * k * Math.cos(g), -21 + 15 * k * Math.sin(g)]], 1.8, `rgba(255,252,230,${k})`);} c.restore();};
/** Maleta. (x, y) = centro del asa. */
const maleta = (c, x, y, s = 1) => {c.save(); c.translate(x, y); c.scale(s, s); c.beginPath(); c.moveTo(-15, 19); c.quadraticCurveTo(-15, 0, 0, 0); c.quadraticCurveTo(15, 0, 15, 19); c.lineWidth = 11; c.strokeStyle = INK; c.stroke(); c.lineWidth = 4.5; c.strokeStyle = '#7a4a2a'; c.stroke(); box(c, -52, 17, 104, 76, 10, '#c98a4a', 5); c.fillStyle = 'rgba(70,28,20,.24)'; c.fillRect(-49, 66, 98, 24); for (const X of [-34, 24]) box(c, X, 17, 11, 76, 1, '#8a5230', 3.4); box(c, -14, 34, 26, 17, 3, '#3aa6a0', 3); circ(c, -14, 70, 9.5, '#f2b632', 3); poly(c, [[2, 78], [13, 60], [20, 78]], '#e2533f', 3); c.restore();};
const taza = (c, x, y, s, col, t, vapor = 1) => {c.save(); c.translate(x, y); c.scale(s, s); c.beginPath(); c.arc(15, -13, 8, -1.4, 1.4); c.lineWidth = 9; c.strokeStyle = INK; c.stroke(); c.lineWidth = 3.4; c.strokeStyle = col; c.stroke(); box(c, -14, -27, 28, 27, 5, col, 4.5); c.fillStyle = 'rgba(255,255,255,.28)'; c.fillRect(-10, -23, 5, 18); if (vapor > 0) for (let i = 0; i < 2; i++) {const k = n.mod(t * .5 + i / 2, 1); c.beginPath(); c.moveTo(-5 + i * 9, -32 - 30 * k); c.quadraticCurveTo(1 + i * 9, -41 - 30 * k, -5 + i * 9, -50 - 30 * k); c.lineWidth = 3.4; c.lineCap = 'round'; c.strokeStyle = `rgba(255,250,240,${.5 * vapor * Math.sin(Math.PI * k)})`; c.stroke();} c.restore();};
const girasol = (c, x, y, r, s, t = 0) => {c.save(); c.translate(x, y); c.rotate(r + .03 * Math.sin(t * 2 + x)); c.scale(s, s); for (const e of [1, 0]) for (let i = 0; i < 13; i++) {c.save(); c.rotate(i * TAU / 13); c.beginPath(); c.ellipse(0, -25, 7.6 + 2.4 * e, 14 + 2.4 * e, 0, 0, TAU); c.fillStyle = e ? INK : i % 2 ? '#ffc928' : '#ffb01a'; c.fill(); c.restore();} circ(c, 0, 0, 16.5, '#6b3a1c', 4); circ(c, 0, 0, 9.5, '#4a2512'); for (let i = 0; i < 9; i++) circ(c, 12.5 * Math.cos(i * .7), 12.5 * Math.sin(i * .7), 1.5, '#a8642e'); c.restore();};
/** Paraguas abierto. (x, y) = puño. */
const paraguas = (c, x, y, r, s = 1) => {c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); line(c, [[0, 6], [0, -128]], 8, INK); line(c, [[0, 6], [0, -128]], 3.4, '#d9dfe8'); c.beginPath(); c.arc(6, 9, 6.5, -.2, Math.PI + .1); c.lineWidth = 9; c.strokeStyle = INK; c.stroke(); c.lineWidth = 4; c.strokeStyle = '#8a5230'; c.stroke(); const A = 104; for (let i = 0; i < 6; i++) {const a = lerp(-A, A, i / 6), b = lerp(-A, A, (i + 1) / 6); c.beginPath(); c.moveTo(a * .06, -134); c.quadraticCurveTo(a * .82, -128, a, -76); c.quadraticCurveTo((a + b) / 2, -91, b, -76); c.quadraticCurveTo(b * .82, -128, b * .06, -134); c.closePath(); c.fillStyle = i % 2 ? '#f7c437' : '#eda91f'; c.fill(); c.lineWidth = 4.5; c.lineJoin = 'round'; c.strokeStyle = INK; c.stroke();} line(c, [[0, -134], [0, -142]], 7, INK); c.restore();};

// ---------- pelo ----------
const remate = (k, col, lw = 4.5) => {k.fillStyle = col; k.fill(); k.lineWidth = lw; k.lineJoin = 'round'; k.strokeStyle = INK; k.stroke();};
const hebras = (k, col, lw, Q) => {k.lineCap = 'round'; k.strokeStyle = col; k.lineWidth = lw; for (const q of Q) {k.beginPath(); k.moveTo(q[0], q[1]); k.quadraticCurveTo(q[2], q[3], q[4], q[5]); k.stroke();}};
/** Melena larga y ondulada que se mueve con el viento (w = 0..1). */
const melena = (c, J, t, w, len) => {const s = Math.sin(J.ha), k = Math.cos(J.ha), at = (x, y) => [J.hd[0] + x * k - y * s, J.hd[1] + x * s + y * k], f = typeof w === 'function' ? w : () => w;
  const M = [[-4, -24, 1, 18, 0], [-18, -20, 1.06, 21, .8], [-27, -6, 1, 21, -.7], [-24, 8, .9, 19, 1.6], [-14, 18, .78, 15, 2.5]].map(([x, y, q, d, ph]) => ({p: mechon(...at(x, y), len * q, t, f, ph, {hang: .1, sway: .9}), f: u => d * (.82 + .4 * Math.sin(Math.PI * Math.pow(u, .7))) * (1 - .78 * Math.pow(u, 2.4))}));
  for (const m of M) tubo(c, m.p, m.f, 9, INK); M.forEach((m, i) => tubo(c, m.p, m.f, 0, i % 2 ? shade(COBRE, -.16) : COBRE)); for (const [m, d] of [[M[0], 2], [M[1], 4], [M[2], -3], [M[2], 5], [M[3], 1]]) line(c, m.p.slice(3, 18).map(p => [p[0] + d, p[1]]), 2.1, BRILLO);};
const fleco = (k, t, w) => {const v = 2.5 * Math.sin(t * 2.3) * (1 + 2 * w) - 7 * w; k.beginPath(); k.moveTo(-35, 16); k.bezierCurveTo(-47, -14, -35, -46, -4, -47); k.bezierCurveTo(24, -49, 43, -30, 37, -5); k.quadraticCurveTo(33, -17, 20, -23); k.quadraticCurveTo(10, -14, 5, 2); k.quadraticCurveTo(1, 20, -3 + v, 42); k.quadraticCurveTo(-9 + v, 38, -12, 26); k.quadraticCurveTo(-18, 36, -25, 34); k.quadraticCurveTo(-28, 24, -35, 16); k.closePath(); remate(k, COBRE); hebras(k, BRILLO, 2.4, [[-25, -14, -18, -36, 2, -39], [16, -28, 2, -22, -4, 8], [22, -34, 32, -28, 34, -16], [8, -36, -10, -28, -14, 4], [-27, 4, -26, -6, -20, -16]]);};
const boina = k => {k.beginPath(); k.ellipse(-9, -38, 38, 17, -.2, 0, TAU); remate(k, '#e0a52c', 5); k.beginPath(); k.ellipse(-15, -43, 20, 6, -.25, 0, TAU); k.fillStyle = 'rgba(255,236,170,.4)'; k.fill(); line(k, [[-15, -54], [-17, -61]], 6, INK); line(k, [[-34, -22], [0, -34], [33, -27]], 9.5, INK); line(k, [[-34, -22], [0, -34], [33, -27]], 4.5, '#b9801c');};
/** Rizos de él: bolitas apretadas; con los años (a) salen canas. mojado = pegados a la cabeza. */
const RIZ = [[-30, 6, 11], [-35, -7, 12], [-33, -21, 13], [-23, -34, 14], [-8, -41, 15], [8, -42, 14], [22, -35, 13], [32, -24, 10.5], [-20, -12, 14], [-6, -25, 16], [12, -27, 13], [-22, 14, 8]];
const rizos = (k, a, t, mojado = 0, v = 0) => {const col = mezcla(NEGRO, '#a9a5ae', a), cla = mezcla('#5b4a5c', '#efecf2', a), R = RIZ.map(([x, y, r], i) => {const q = 1 - .2 * mojado; return [x * q - v * 5 * (.5 - y / 60) + .9 * Math.sin(t * 2.6 + i), y * q + 1.4 * mojado, r * (1 - .12 * mojado)];}); for (const [x, y, r] of R) circ(k, x, y, r + 4.4, INK); for (const [x, y, r] of R) circ(k, x, y, r, col); k.lineCap = 'round'; k.lineWidth = 2.3; k.strokeStyle = cla; for (const [x, y, r] of R.slice(0, 11)) {k.beginPath(); k.arc(x, y, r * .58, 3.5, 5.3); k.stroke();}};
const sombrero = k => {k.beginPath(); k.ellipse(0, -22, 58, 11, -.1, 0, TAU); remate(k, '#e9c06a', 5); k.beginPath(); k.moveTo(-31, -24); k.bezierCurveTo(-31, -60, 26, -64, 29, -30); k.closePath(); remate(k, '#f2cf80', 5); line(k, [[-29, -32], [28, -37]], 8, '#b5482a'); hebras(k, '#c99a48', 2, [[-20, -44, -6, -54, 10, -52], [-45, -20, -20, -15, 10, -18]]);};

// ---------- ropa ----------
const enTorso = (c, J, k, f) => {const a = Math.atan2(J.hip[0] - J.sh[0], J.hip[1] - J.sh[1]); C.dentroLado(c, J, TOR, {k}, () => {c.save(); c.translate(...J.sh); c.rotate(-a); f(c); c.restore();});};
const ROPA = {
  abrigo: {top: '#2f8f93', sleeve: '#2f8f93', legs: '#2b2a3c', shoe: '#7a3b2a', sole: '#4a2018', falda: ['#2f8f93', 46], boina: 1, cuello: '#f6efe2'},
  vestido: {top: '#fff4e2', sleeve: '#fff4e2', legs: PIEL, shoe: '#c9573c', sole: '#8a3420', falda: ['#e0654a', 54]},
  feria: {top: '#f2a7b5', sleeve: '#5b7fb8', legs: '#39456b', shoe: PIEL, sole: '#dcdce8'},
  lluvia: {top: '#7c5bb0', sleeve: '#7c5bb0', legs: PIEL, shoe: '#e0453a', sole: '#8a1f1c', falda: ['#3b2f5e', 42]},
  campo: {top: '#8fc3a2', sleeve: '#8fc3a2', legs: '#4b5f8f', shoe: '#f3ead6', sole: '#b9a98a'},
  sueter: {top: '#4f7f4c', sleeve: '#4f7f4c', legs: '#4a3a34', shoe: '#8a5a34', sole: '#4a2c18', punto: '#6ba065', cuello: '#3c653b'},
  peto: {top: '#3f67a3', sleeve: '#f7ead0', legs: '#3f67a3', shoe: '#8a5a34', sole: '#4a2c18', peto: '#f7ead0'},
  cazadora: {top: '#8a3a3a', sleeve: '#8a3a3a', legs: '#2f3350', shoe: PIEL, sole: '#dcdce8', cuello: '#e8dcc6'},
  camisa: {top: '#e9eef6', sleeve: '#e9eef6', legs: '#37415f', shoe: '#5a3a28', sole: '#2e1a10'},
  hilo: {top: '#e4b15c', sleeve: '#e4b15c', legs: '#5a4636', shoe: '#8a5a34', sole: '#4a2c18'}
};
const pinta = (k, j, L) => {
  if (L.punto) enTorso(k, j, 1, q => {q.lineWidth = 3; q.strokeStyle = L.punto; for (let y = 14; y < 92; y += 12) {q.beginPath(); for (let x = -22; x <= 22; x += 7) q.lineTo(x, y + ((x / 7 | 0) % 2 ? 4 : 0)); q.stroke();}});
  if (L.peto) enTorso(k, j, 1, q => {q.fillStyle = L.peto; q.fillRect(-30, -12, 60, 42); q.fillStyle = L.top; q.fillRect(1, 12, 30, 30); q.fillRect(-12, -12, 9, 46); circ(q, 8, 18, 3, '#ffd35a');});
  if (L.falda) falda(j, L.falda[0], L.falda[1])(k);
  if (L.cuello) line(k, [[j.sh[0] - 8, j.sh[1] - 4], [j.sh[0] + 9, j.sh[1] - 2]], 15, L.cuello);
};
/** Ella. o: w viento, cam 'cuello' | 'ojo', boina, + lo de fig. */
const ella = (c, J, ropa, t, o = {}) => {const L = {...ROPA[ropa], hair: COBRE, rubor: 1, br: .88, tk: .9, pk: .9, ms: .95}, w = o.w ?? .12; fig(c, J, L, {t, ...o,
  pre: (k, j) => {pinta(k, j, L); if (o.cam === 'cuello') {line(k, [[j.sh[0] - 9, j.sh[1]], [j.sh[0] + 13, j.sh[1] + 44]], 6, '#4a2018'); camara(k, j.sh[0] + 21 + (o.bam || 0), j.sh[1] + 56, .05, .92);} if (o.pre) o.pre(k, j);},
  melena: (k, j) => melena(k, j, t, w, o.largo || 92),
  front: (k, j) => {enCabeza(k, j, q => {fleco(q, t, typeof w === 'function' ? w(t) : w); if (o.boina ?? L.boina) boina(q);}); if (o.front) o.front(k, j);},
  over: (k, j) => {if (o.cam === 'ojo') camara(k, j.aN[1][0] - 2, j.aN[1][1] - 6, j.ha, .98); if (o.cam === 'ojo') circ(k, j.aN[1][0] - 6, j.aN[1][1] + 9, 10.5, PIEL, 4); if (o.over) o.over(k, j);}});};
/** Él. a = canas y barba (0 joven … 1 mayor); o: mojado, v viento, sombrero. */
const el = (c, J, ropa, t, o = {}) => {const a = o.a || 0, L = {...ROPA[ropa], hair: mezcla(NEGRO, '#a9a5ae', a), barba: ss(.25, .6, a), ...o.L}; fig(c, J, L, {t, ...o,
  pre: (k, j) => {pinta(k, j, L); if (o.pre) o.pre(k, j);},
  front: (k, j) => {enCabeza(k, j, q => {rizos(q, a, t, o.mojado, o.v || 0); if (o.sombrero) sombrero(q);}); if (o.front) o.front(k, j);}});};
const sentado = (S, alto, o = {}) => ({hip: [0, -alto / S], lean: rad(o.lean ?? 2), tilt: rad(o.tilt ?? 4), lN: {a: [86, 3, 90]}, lF: {a: [80, -4, 90]}, aN: o.aN || {a: [30, 92]}, aF: o.aF || {a: [24, 86]}});
/** Mano a la espalda, escondiendo algo. */
const detras = (o = {}) => recto({...o, aN: {h: [-31 + (o.dx || 0), -139 + (o.dy || 0)]}, aF: o.aF || {a: [3, 8]}});
const mezclaP = (A, B, k) => n.mixJ(solve(A), solve(B), k);
module.exports = {PIEL, COBRE, SE, SL, ROPA, camara, estuche, maleta, taza, girasol, paraguas, ella, el, sentado, detras, mezclaP, rizos, recto, caminar};
