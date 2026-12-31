// Toby vuelve: se cae de la mudanza y regresa siguiendo el olor de su niño. Tiempos en segundos de la música.
const n = require('../../perrito-video/src/nucleo'), d0 = require('../../perrito-video/src/decorados'), PP = require('../../perrito-video/src/perro');
const {W, H, TAU, INK, B, D, beat, cl, lerp, ss, out, inn, back, mod, hash, rad, layer, lg, rg, glow, rr, box, poly, line, circ, ell, txt, shade, solve, mixJ, mix2, run, fase, limb, fig, SECO} = n; const {sin, cos, PI, abs, exp, max, min, pow} = Math;
const {GY, LUZ, iluminar, actor, uno, pisadas, lluvia, globo, cam, golpe, V, foco, paso} = d0, {perro, galope, PIE, SENTADO, ECHADO, pose} = PP;
// de pie y derechos: piernas casi estiradas
const parado = (t, o = {}) => d0.parado(t, {h: ALTO, ...o});
const {bestia, nandu, ganso, conejo} = require('./fauna'), {camioneta, caja, PISO} = require('./camioneta'), lu = require('./lugares'), L = lu.L;

// ---------- personajes ----------
const ALTO = 134, ORO = '#ffb52e', NINO = {top: '#2fa58f', sleeve: '#49bfa6', legs: '#3c4a78', shoe: ORO, shoeF: '#cf8a1e', sole: '#ffffff', hs: 1.24, hair: '#2a1c18'};
const PAPA = {top: '#b8503c', sleeve: '#cf6a50', legs: '#39435e', shoe: '#5a3a2a', shoeF: '#40281c', hair: '#1c1416', cap: true};
const ABUELA = {top: '#7a4a9a', sleeve: '#8f5cb2', legs: '#4a3a5c', shoe: '#3a2a2c', shoeF: '#281c20', hair: '#a59fae', apron: '#5f3f80'};
const mezP = (a, b, k) => {const o = {}; for (const i in a) o[i] = Array.isArray(a[i]) ? mix2(a[i], b[i], k) : lerp(a[i], b[i], k); return o;};
const resp = (J, t, k = 1) => ({...J, s: [J.s[0], J.s[1] + 1.1 * k * sin(t * 2.6)], hd: [J.hd[0], J.hd[1] + 1.6 * k * sin(t * 2.6 - .5)]});
const parp = (t, s = 0) => mod(t + s, 2.7) < .11 ? 0 : 1;
/** Andar al paso: cada pata con su turno. v = pasos por segundo, k = amplitud. */
const paseo = (t, v, k = 1) => {const f = (o, x, al) => {const u = mod(t * v + o, 1), q = .62; if (u < q) return [x + lerp(24, -24, u / q) * k, -7]; const w = (u - q) / (1 - q); return [x + lerp(-24, 24, w * w * (3 - 2 * w)) * k, -7 - al * k * sin(PI * w)];}, y = 2.5 * k * sin(TAU * t * v * 2); return {...PIE, h: [-46, -82 + y], s: [40, -84 - y], hd: [82, -130 - y], tn: f(0, -50, 14), tf: f(.5, -40, 14), dn: f(.25, 42, 16), df: f(.75, 34, 16)};};
/** El olor del niño: una cinta de luz dorada que le entra por la nariz. */
const olor = (c, t, x0, y0, x1, y1, k, o = {}) => {
  if (SECO.on || k < .02) return; const P = [...Array(41)].map((_, i) => {const u = i / 40, a = (o.a || 34) * pow(sin(PI * min(1, u * .5 + .03)), .8); return [lerp(x0, x1, u), lerp(y0, y1, u) + a * sin(u * (o.f || 6.5) + t * 7) + a * .35 * sin(u * 13 + t * 11)];}), g = (a, col) => lg(c, x0, 0, x1, 0, [[0, `rgba(${col},0)`], [.1, `rgba(${col},${a})`], [.75, `rgba(${col},${a})`], [1, `rgba(${col},${o.fin ?? a})`]]);
  c.save(); c.globalCompositeOperation = 'screen'; for (const [w, a, col] of [[46, .16, '255,170,60'], [24, .3, '255,190,80'], [10, .75, '255,214,120'], [3.5, .95, '255,248,214']]) line(c, P, w, g(a * k, col)); const Q = P.map((p, i) => [p[0], p[1] + 20 * sin(i * .32 - t * 6)]); line(c, Q, 4, g(.55 * k, '255,214,120')); c.restore();
  for (let i = 0; i < 9; i++) {const u = mod(hash(i) - t * (.9 + .5 * hash(i, 2)), 1), p = P[Math.round(u * 40)]; circ(c, p[0], p[1] + 34 * (hash(i, 3) - .5), 2.5 + 3 * hash(i, 4), `rgba(255,236,170,${.9 * k * sin(PI * u)})`);}
};
const tenis = (c, x, y, r = 0) => {c.save(); c.translate(x, y); c.rotate(r); for (const [w, col] of [[25, INK], [15, ORO]]) {line(c, [[-13, 0], [13, 3]], w, col); line(c, [[-13, 0], [-13, -9]], w - 2, col);} line(c, [[-17, 9], [19, 10]], 5, '#fff'); for (const u of [-2, 5]) line(c, [[u, -6], [u + 5, -2]], 3, '#fff'); c.restore();};
const calcetin = (k, j) => {const f = j.lN[1], a = j.lN[2], q = [f[0] + sin(a) * 18, f[1] + cos(a) * 18]; line(k, [f, q], 27, INK); line(k, [f, q], 17, '#f4f6fc'); line(k, [[f[0], f[1] - 14], [f[0], f[1] - 8]], 5, '#e5482f');};

// ---------- la casa vieja ----------
const patio = () => layer('patio', 1500, H, c => {
  lu.cielo(c, [[0, '#2b6aa8'], [.5, '#8cc6e4'], [1, '#fdf0d4']]); c.save(); lu.loma(c, 'pt1', 860, 300, '#8fb88a', 40, 2, 1500); c.restore(); c.save(); c.translate(560, 300); c.scale(1.62, 1.62); lu.casita(c, 0, '#e6cf9c', '#a8503c', 380); c.restore(); box(c, 846, 996, 118, 246, 4, '#8a5236', 7);
  c.fillStyle = lg(c, 0, 1225, 0, H, [[0, '#7fb65c'], [.2, '#4f8a42'], [.6, '#1f4226'], [1, '#0b1810']]); c.fillRect(0, 1230, 1500, H); c.save(); lu.matas(c, 'ptm', 1246, 0, 1500, 90, 10, 30, ['#8fca62', '#5e9c48']); c.restore();
  line(c, [[330, 1240], [330, 960]], 20, INK); line(c, [[330, 1240], [330, 960]], 11, '#f4efe2'); box(c, 215, 850, 230, 128, 6, '#fbf6e8', 7); txt(c, 'SE VENDE', 330, 890, 38, '#22222c', {w: 900}); c.save(); c.translate(330, 934); c.rotate(-.1); box(c, -104, -23, 208, 46, 4, '#d9372a', 0); txt(c, 'VENDIDA', 0, 2, 36, '#fff', {w: 900, ls: 2}); c.restore();
});
const E1 = (c, t) => { // le trae el tenis a su niño: ese es el olor
  const lle = ss(-.35, .95, t), z = lerp(1.42, 1.14, ss(.35, 1.4, t)) + .13 * ss(2.4, 4.1, t), da = ss(1.05, 1.35, t), S = 1.75; c.save(); cam(c, z, lerp(480, 545, ss(.35, 1.4, t)), 1075, 540, 1000); c.drawImage(patio(), -160, 0);
  actor(c, 980, GY, 1.6, q => {caja(q, -70, 0, 120, 100, 'COCINA'); caja(q, -50, -100, 90, 76, 'TOBY', .03, '#d8a868');}); const x = lerp(60, 372, lle), aca = ss(1.75, 2.1, t), rz = 5 * sin(t * 9);
  actor(c, 742, GY, 1.62, q => {caja(q, -56, 0, 104, 64, ''); const J = solve({hip: [-4, -76], lean: rad(lerp(10, 22, aca)), tilt: rad(8), look: rad(14), lN: {p: [58, -10]}, lF: {p: [44, -10]}, aN: {h: mix2(mix2([52, -112], [104, -122], ss(.7, 1.05, t)), [102 + rz, -152], aca), s: -1}, aF: {h: mix2([44, -104], [66, -104], da), s: -1}}); fig(q, J, NINO, {t, mid: (k, j) => da > .5 && tenis(k, j.aF[1][0] + 8, j.aF[1][1] - 4, -.3), over: (k, j) => calcetin(k, j)});}, {flip: 1});
  const J = mezP(lle < 1 ? mezP(paseo(t, 2.6, 1), PIE, ss(.8, .95, t)) : PIE, {...SENTADO, hd: [54, -138]}, ss(1.2, 1.6, t)), hd = mix2(J.s, J.hd, .93);
  actor(c, x, GY, S, q => perro(q, resp(J, t), {}, {t, menea: .9, ojo: aca > .7 ? 0 : parp(t, .4), w: () => .1, encima: da < .5 ? (k, j, at) => tenis(k, ...at(38, 19), .15) : null}));
  if (t > 2) {const k = ss(2.0, 2.5, t) * .95; olor(c, t, x + S * (hd[0] + 38), GY + S * (hd[1] + 2), 742 - 1.62 * 30, GY - 1.62 * 150, k, {a: 9, f: 3});} c.restore(); globo(c, '¡Nos mudamos, Toby!', 560, 600, 672, 742, back(.35, .6, t) * (1 - ss(2.9, 3.05, t)));
};
const cabV = (c, x, y, r, L0, rot = 0) => {c.save(); line(c, [[x, y + r + 14], [x - 4, y + r + 60]], r * 1.5, L0.top); circ(c, x, y, r, '#fdfdff', 5); c.beginPath(); c.arc(x, y, r - 2, 0, TAU); c.clip(); c.translate(x, y); c.rotate(rot); c.fillStyle = L0.hair; c.beginPath(); c.moveTo(r, -r * .8); c.quadraticCurveTo(r * .3, -r * .4, -r * .3, -r * .3); c.quadraticCurveTo(-r * .5, r * .3, -r * .8, r * .8); c.lineTo(-r * 1.4, r); c.lineTo(-r * 1.4, -r * 1.4); c.lineTo(r, -r * 1.4); c.fill(); c.restore();};
const ventana = (t, dorm) => (q, i) => {if (i) {cabV(q, 632, -272, 27, PAPA); return;} dorm ? cabV(q, 520, -262, 28, NINO, .42) : cabV(q, 505, -268, 28, NINO, 0);};
const enBatea = (t, o = {}) => q => {q.save(); q.translate(88, PISO - (o.y || 0)); if (o.rot) q.rotate(o.rot); perro(q, resp(o.J || {...SENTADO, hd: [52, -142], ha: -.06, cola: 60}, t), {}, {t, w: o.w || (() => .85), lengua: !o.susto, menea: .5, ojo: o.susto ? 1 : parp(t), ...o.o}); q.restore();};
const camion = (c, x, k, o, gy = GY + 10) => iluminar(c, {x: x + 450 * k, gy, S: 1.15 * k, caja: [x - 330 * k, gy - 640 * k, 1300 * k, 670 * k], proyecta: .7}, q => {q.translate(x, gy); q.scale(k, k); camioneta(q, o);});
const humo = (c, x, y, t, v, k = 1) => {for (let i = 0; i < 9; i++) {const a = mod(t * 1.6 + i / 9, 1); circ(c, x - a * v, y - 46 * a - 10 * sin(i * 3), (7 + 26 * a) * k, `rgba(235,232,226,${.4 * (1 - a)})`);}};
const E2 = (c, t) => { // se sube a la batea y el niño cierra la compuerta
  const a = t - 4.12, sal = cl((a - .42) / .42), sub = ss(0, 1, sal), ci = pow(cl((a - 1.05) / .3), 2), cl0 = a > 1.35 ? exp(-(a - 1.35) * 9) : 0; c.save(); cam(c, 1.1 + .05 * a, 545, 1040, 540, 985); c.drawImage(patio(), -420, 0);
  const x = 330, k = 1.36, J = sal <= 0 ? mezP(PIE, {...PIE, h: [-52, -62], s: [34, -70], hd: [80, -112]}, ss(.15, .4, a)) : sal < 1 ? {...PIE, s: [42, -94], h: [-44, -78], tn: [-74, -12], tf: [-62, -10], dn: [66, -44], df: [56, -40], hd: [88, -138]} : mezP(PIE, {...SENTADO, hd: [52, -142], cola: 60}, ss(.88, 1.15, a));
  camion(c, x, k, {ab: 1 - ci + .05 * cl0 * sin(t * 60), j: 5 * exp(-max(0, a - .84) * 8) * (a > .84 ? 1 : 0), ventana: (q, i) => i && cabV(q, 632, -272, 27, PAPA), toby: q => {q.save(); q.translate(lerp(-190, 88, sub), lerp(0, PISO, sub) - 130 * sin(PI * sal)); perro(q, J, {}, {t, menea: .9, w: z => .5 * exp(-pow((z - 4.75) / .16, 2)), lengua: a > 1}); q.restore();}});
  const cor = ss(.8, 1.05, a), emp = ss(1.05, 1.35, a), h = [lerp(40, 88, emp), lerp(-120, -160, emp)]; actor(c, lerp(120, 232, cor), GY + 10, 1.42, q => fig(q, solve(parado(t, {lean: lerp(4, 14, emp), aN: {h: mix2([30, -110], h, cor), s: -1}, aF: {h: mix2([22, -108], [h[0] - 4, h[1] + 14], cor), s: -1}, pN: [14 + 12 * emp + 18 * sin(cor * PI), -9], pF: [-18 - 10 * emp, -9]})), NINO, {t}));
  if (a > 1.35) golpe(c, x + 14 * k, GY - 200 * k, a - 1.35, 26, 84); c.restore();
};
const E2b = (c, t) => { // arrancan
  const a = t - 5.95, d = 900 * pow(a, 2.1) / 1.6, k = .86; c.save(); cam(c, 1.06 + .05 * a, 540, 1040, 540, 985); c.fillStyle = '#b9dcea'; c.fillRect(-300, -300, 1700, 1600); c.drawImage(patio(), -200 - d * .9, 0); if (d > 200) {c.save(); c.scale(-1, 1); c.drawImage(patio(), -(1300 - d * .9) - 1500, 0); c.restore();}
  suelo2(c, d); humo(c, 150, GY - 60, t, 130); camion(c, 160 + 26 * sin(min(1.2, a) * 1.3), k, {giro: d / 55, v: -.02 * exp(-a * 2) * sin(a * 9), ventana: ventana(t, false), toby: enBatea(t, {w: z => .2 + .5 * ss(6, 7, z)})}); c.restore();
};
const suelo2 = (c, d) => {c.fillStyle = lg(c, 0, 1226, 0, H, [[0, '#8a868a'], [.25, '#5a5860'], [.6, '#26252c'], [1, '#0e0d12']]); c.fillRect(-300, 1226, 1800, 900); c.fillStyle = '#efe6cf'; c.fillRect(-300, 1226, 1800, 8); n.tile(c, 'cr', 620, 30, 1410, d, () => {});};
const E3 = (c, t) => { // carretera: el niño se duerme; Toby va feliz
  const a = t - 7.3, d = 1000 * a; c.save(); cam(c, lerp(1.06, 1.16, ss(0, 3.1, a)), 520, 1030, 540, 965); L.carretera(c, t, d); const b = 3 * sin(t * 13) + 2 * sin(t * 21); humo(c, 120, GY - 50, t, 260, .8);
  camion(c, 110, .92, {giro: d / 58, v: .008 * sin(t * 6), j: max(0, b * .4), luces: 0, ventana: ventana(t, true), toby: enBatea(t, {y: b * .25})}, GY + 24 + b * .4); for (let i = 0; i < 3; i++) {const u = mod(a * .7 + i / 3, 1); txt(c, 'z', 600 + 60 * u + 12 * sin(u * 9), 930 - 130 * u, 34 + 26 * u, `rgba(255,255,255,${sin(PI * u)})`, {w: 800});} c.restore();
};
const E4 = (c, t) => { // primer bache: todo brinca y el seguro de la compuerta se afloja
  const a = t - 10.48, a2 = t - 12.7, br = q => q < 0 ? 0 : abs(sin(q * 10)) * exp(-q * 3.2), j = 46 * br(a) + 34 * br(a2), sh = 16 * exp(-a * 5) * sin(a * 60) + (a2 > 0 ? 13 * exp(-a2 * 5) * sin(a2 * 60) : 0), d = 1000 * (a + 3.18), k = 1.75, flo = ss(.1, 1.2, a);
  c.save(); cam(c, 1.02 + .06 * a, 520 + sh, 1000 + sh * .6, 540, 960); L.carretera(c, t, d); camion(c, 300, k, {giro: d / 58, j: j * .5, v: .03 * sin(a * 11) * exp(-a * 1.6), ab: .035 + .05 * flo * (.5 + .5 * sin(t * 31)) + .08 * br(a2), ventana: ventana(t, true), toby: enBatea(t, {y: j * .7, susto: a < 1 || a2 > 0, J: {...SENTADO, hd: [52, -142 + 5 * exp(-a * 3)], ha: -.1 + .28 * ss(.9, 1.4, a) * (1 - ss(2, 2.2, a)), cola: 60}})}, GY + 90); c.restore();
  if (a < .3) golpe(c, 300 + 178 * k, 1290, a, 60, 170);
};
const G1 = 13.21, G2 = 13.445, G3 = 13.67, G4 = 14.12;
const DG = 1000 * 5.91;
const EG1 = (c, t) => { // 1 · la rueda cae en el hoyo
  const a = t - G1, cae = back(0, .07, a, 1.5) * 34 - 60 * ss(.1, .23, a); c.save(); cam(c, 1 + .06 * a / .23, 540, 960, 540 + 8 * sin(a * 90) * exp(-a * 9), 960 + 10 * sin(a * 80) * exp(-a * 9)); L.carretera(c, t, DG + 1000 * a); suelo3(c); const k = 3.6; ell(c, 540 - 200 * a, 1262, 330, 46, '#17161c'); ell(c, 540 - 200 * a, 1272, 290, 30, '#0b0a0e'); camion(c, 540 - 178 * k, k, {giro: (DG + 1000 * a) / 58, j: 26, ab: .1}, 1234 + cae); golpe(c, 540, 1240, a, 150, 420); c.restore();
};
const suelo3 = c => {c.fillStyle = lg(c, 0, 1190, 0, H, [[0, '#7c7a80'], [.2, '#5a5860'], [.6, '#2c2b33'], [1, '#111016']]); c.fillRect(-400, 1190, W + 800, 900);};
const EG2 = (c, t) => { // 2 · se abre la compuerta
  const a = t - G2, ab = lerp(.1, 1, back(0, .1, a, 2.6)), k = 3; c.save(); cam(c, 1 + .1 * a, 540, 960, 540 + 7 * sin(a * 90) * exp(-a * 9), 960); L.carretera(c, t, DG + 1000 * (a + .235)); camion(c, 470, k, {ab, j: 16, giro: 2, toby: enBatea(t, {susto: 1, y: 8, J: {...PIE, h: [-40, -60], s: [30, -70], hd: [70, -112]}, o: {menea: 0}})}, 1420); golpe(c, 500, 960, a, 80, 300); c.restore();
};
const EG3 = (c, t) => { // 3 · ¡vuela!
  const a = t - G3, u = a / .45, k = 1.62, x = lerp(420, 640, u); c.save(); cam(c, 1.1 + .08 * u, 480, 1010, 540, 960); L.carretera(c, t, DG + 1000 * (a + .46)); camion(c, x, k, {ab: 1 + .06 * sin(t * 50), giro: 3 + a * 17, j: 18 * abs(sin(a * 12)), freno: 0, ventana: ventana(t, true)}, GY + 60);
  const y = lerp(GY - 230, GY - 70, u * u) - 170 * sin(PI * min(1, u * .95)), J = {...PIE, h: [-44, -70], s: [40, -84], hd: [82, -128], tn: [-78, -28], tf: [-62, -14], dn: [82, -52], df: [70, -34], cola: 130}; actor(c, lerp(470, 330, u), y + 100, 1.85, q => {q.translate(0, -70); q.rotate(lerp(-.15, -.95, u)); q.translate(0, 70); perro(q, J, {}, {t, w: () => .95, ojo: 1, triste: 1, oreja: {up: .5}});}, {sombra: 0, proyecta: 0});
  actor(c, lerp(520, 210, u), y + 40 + 240 * u * u, 1.3, q => {q.rotate(-3 * u); caja(q, -40, 30, 80, 62, '');}, {sombra: 0, proyecta: 0}); c.restore();
};
const polvo = (c, x, y, a, N = 20, col = '232,214,186', R = 1) => {if (a < 0) return; for (let i = 0; i < N; i++) {const s = hash(i, 5) > .5 ? 1 : -1, v = (90 + 330 * hash(i, 1)) * s, r = (10 + 26 * hash(i, 3)) * cl(1.1 - a * 1.8) * R; if (r > 0) circ(c, x + v * (1 - exp(-a * 5)) / 2.2, y - 90 * hash(i, 2) * (1 - exp(-a * 4)), r, `rgba(${col},.7)`);}};
const EG4 = (c, t) => { // cae rodando; la camioneta no se da cuenta
  const a = t - G4, u = ss(.12, .42, a); c.save(); cam(c, 1.08, 520, 1040, 540 + 9 * sin(a * 80) * exp(-a * 8), 970); L.carretera(c, t, DG + 910); camion(c, lerp(560, 900, pow(a / .45, 1.3)), 1.3, {ab: 1, giro: a * 17, ventana: ventana(t, true)}, GY + 14); const J = mezP({...ECHADO, hd: [88, -30], ha: .3}, {...PIE, h: [-50, -58], s: [32, -72], hd: [78, -122], ha: -.1}, u);
  actor(c, 330 + 40 * out(0, .3, a), GY, 2, q => {q.rotate(.5 * exp(-a * 16)); perro(q, J, {}, {t, w: z => .4, ojo: a < .12 ? 0 : 1, triste: 1});}); polvo(c, 350, GY, a); c.restore();
};

// ---------- el camino de vuelta ----------
// estado de Toby: cada día más flaco, más churroso y con la bufanda más rota
const CL = [[0, 0, 0, 0], [6, .06, .06, .1], [9.2, .12, .14, .2], [10.4, .5, .18, .28], [15, .6, .38, .42], [21, .72, .62, .6], [24, .78, .72, .7], [32, .82, .78, .78], [40, .92, .9, .9], [48, 1, 1, 1]];
const estado = t => {const b = (t - D) / B; let i = 0; while (i < CL.length - 2 && b > CL[i + 1][0]) i++; const p = CL[i], q = CL[i + 1], k = cl((b - p[0]) / (q[0] - p[0])); return {mugre: lerp(p[1], q[1], k), flaco: lerp(p[2], q[2], k), raida: lerp(p[3], q[3], k)};};
const S0 = 2.05;
const corre = (c, t, o = {}) => {
  const T = estado(t), X = 650 - 85 * S0, k = o.k || 1; pisadas(c, t, X + 60, GY + 6, S0 * .8, o.polvo || '230,230,240', V, D); let J = galope(t, k); J.hd = [J.hd[0], J.hd[1] + 9 * T.flaco]; J.cola -= 22 * T.flaco; if (o.J) J = o.J(J);
  actor(c, X, GY, S0, q => perro(q, J, T, {t, w: o.w || uno, heroe: true, lengua: true, triste: T.flaco * .8, ...o.o}), {reflejo: o.reflejo, proyecta: o.proyecta}); const h = mix2(J.s, J.hd, .93); if (o.olor) olor(c, t, X + S0 * (h[0] + 40), GY + S0 * (h[1] + 2), 1200, GY + S0 * (h[1] - 40), o.olor);
};
const lado = (c, x, gy, S, f, o = {}) => actor(c, x, gy, S, f, {proyecta: .7, sombra: .4, ...o});
const R = {}, dis = t => (t - D) * V + 900;
R.carretera = (c, t) => {const a = t - D; L.carretera(c, t, dis(t)); camion(c, 860 + 150 * a + 260 * a * a, 1.5, {ab: 1 + .04 * sin(t * 40), giro: t * 30, j: 6 * abs(sin(t * 14)), ventana: ventana(t, true)}, GY - 8); corre(c, t, {polvo: '210,200,190', olor: .55 * ss(0, .4, a), w: z => ss(D - .02, D + .2, z) * 1.04, J: J => mezP({...PIE, h: [-50, -58], s: [32, -72], hd: [78, -122]}, J, out(D - .04, D + .14, t))});};
R.pradera = (c, t) => {L.pradera(c, t, dis(t)); lado(c, 860, GY - 40, 1.62, q => bestia(q, 'caballo', t, {f: .3, col: '#3a3034', crin: '#15131a'})); lado(c, 270, GY - 26, 1.75, q => bestia(q, 'caballo', t, {f: .05})); corre(c, t, {polvo: '180,200,120', olor: .6});};
R.bosque = (c, t) => {L.bosque(c, t, dis(t)); lado(c, 300, GY - 30, 1.85, q => bestia(q, 'ciervo', t, {f: .1})); corre(c, t, {polvo: '230,150,80', olor: .6});};
R.lodo = (c, t) => {
  const a = t - beat(9); L.lodo(c, t, dis(t)); lado(c, 820, GY - 40, 1.95, q => bestia(q, 'jabali', t, {f: .1})); corre(c, t, {polvo: '90,64,42', olor: .22 + .12 * sin(t * 9)}); for (const [x, f, s] of [[110, .3, .98], [300, .62, .9]]) lado(c, x, GY + 40, s * 1.15, q => bestia(q, 'jabali', t, {f, col: '#8a6238', rayas: 1}));
  for (let k = 0; k < 4; k++) {const tk = beat(9) + k * B + .1, e = t - tk; if (e < 0 || e > .5) continue; for (let i = 0; i < 22; i++) {const g = -PI * (.12 + .76 * hash(i, k)), v = 300 + 620 * hash(i, k + 7); circ(c, 560 + cos(g) * v * e - e * 500, GY + sin(g) * v * e + 1500 * e * e, (5 + 12 * hash(i, 3)) * (1 - e * 1.4), '#5a4028');}} lluvia(c, t, 170, -800, 2000, 60, '#c4d8d8', 3.6);
};
const CALLE = [{pelo: '#4a4650', crema: '#8a8690', panuelo: 0}, {pelo: '#e6ddd0', crema: '#ffffff', panuelo: 0}, {pelo: '#7a4a2c', crema: '#c9a27a', panuelo: 0}];
R.ciudad = (c, t) => {L.ciudad(c, t, dis(t)); for (const [i, x, y, f, s] of [[0, 790, -44, .28, 1.75], [1, 90, -34, .55, 1.6], [2, 270, -14, .8, 1.9]]) lado(c, x, GY + y, s, q => perro(q, galope(t + f * B, .95), {...CALLE[i], mugre: .25, flaco: .3}, {t: t + f, w: uno, lengua: i !== 1}), {reflejo: .14}); corre(c, t, {polvo: '200,150,230', olor: .5, reflejo: .16});};
R.desierto = (c, t) => {L.desierto(c, t, dis(t)); lado(c, 830, GY - 46, 1.6, q => nandu(q, t, {f: .4})); lado(c, 250, GY - 20, 1.85, q => nandu(q, t)); corre(c, t, {polvo: '240,196,120', olor: .5, k: .95});};
R.lago = (c, t) => {L.lago(c, t, dis(t)); for (const [x, y, f, s] of [[800, 590, 0, 1.25], [620, 650, .3, 1.1], [440, 700, .55, 1.1], [270, 760, .8, 1.2], [930, 680, .45, 1]]) if (!SECO.on) {c.save(); c.translate(x + 26 * sin(t * 2 + x), y + 14 * sin(t * 3 + y)); c.scale(s, s); ganso(c, t, f); c.restore();} corre(c, t, {polvo: '220,190,190', olor: .55, k: .93, proyecta: .6});};
R.monte = (c, t) => {L.monte(c, t, dis(t)); lado(c, 850, GY - 40, 1.95, q => bestia(q, 'zorro', t, {f: .15})); corre(c, t, {polvo: '225,244,242', olor: .34, k: .88}); lluvia(c, t, 170, -1500, 560, 40, '#eafcfa', 4.4);};
const nana = (t, o = {}) => ({t, pre: (k, j) => circ(k, j.hd[0] - 33, j.hd[1] - 16, 15, '#a59fae', 4.5), ...o});
R.amanecer = (c, t) => {const a = t - 29.12, d = dis(t) - dis(29.12); L.amanecer(c, t, d + 900); lado(c, 330 - d * .1, GY - 92, 1.35, q => fig(q, solve(parado(t, {lean: 0, look: 0, aN: {a: [150 + 16 * sin(t * 15), 176 + 24 * sin(t * 15)]}, aF: {a: [6, 20]}})), ABUELA, nana(t)), {proyecta: 0}); for (const [x, y, f, s] of [[850, -38, .5, 1.7], [215, -16, .15, 1.9]]) lado(c, x, GY + y, s, q => bestia(q, 'oveja', t, {f})); corre(c, t, {polvo: '255,240,240', olor: .7, k: .92, w: z => .3 + .7 * ss(29.1, 29.35, z)});};
R.flores = (c, t) => {L.flores(c, t, dis(t)); for (const [x, y, s, f, col] of [[840, -40, 1.5, .2, '#e8dccb'], [250, -14, 1.75, .5, '#c9a582']]) lado(c, x, GY + y, s, q => conejo(q, t, {f, col})); corre(c, t, {polvo: '190,220,130', olor: .75, k: .88}); if (!SECO.on) for (let i = 0; i < 5; i++) {const x = 200 + 170 * i + 50 * sin(t * 2 + i * 2), y = 700 + 120 * hash(i, 2) + 30 * sin(t * 5 + i), e = abs(sin(t * 16 + i)); for (const s of [-1, 1]) {c.save(); c.translate(x, y); c.rotate(-.3); c.scale(.25 + .75 * e, 1); ell(c, s * 13, -6, 14, 16, INK); ell(c, s * 13, -6, 10.5, 12.5, ['#ff8a3c', '#7ad0f0', '#ffe066'][i % 3]); c.restore();} line(c, [[x - 2, y - 12], [x + 2, y + 9]], 5, INK);} lado(c, 120, GY + 40, 1.3, q => conejo(q, t, {f: .8, col: '#a8876a'}));};
R.carteles = (c, t) => {L.carteles(c, t, dis(t) * .72); corre(c, t, {polvo: '220,190,190', olor: .85, k: .82});};
R.barrio = (c, t) => {L.barrio(c, t, dis(t) * .8); corre(c, t, {polvo: '240,214,186', olor: 1, k: .8});};

// ---------- cae en la nieve y alguien lo encuentra ----------
const farol = (c, x, y) => {glow(c, x, y + 26, 240, '255,190,90', .8); line(c, [[x, y], [x, y + 10]], 5, INK); box(c, x - 13, y + 10, 26, 34, 6, '#ffe6a0', 5); box(c, x - 16, y + 5, 32, 8, 3, '#5a4a3a', 4); box(c, x - 16, y + 42, 32, 8, 3, '#5a4a3a', 4);};
const ENC = (c, t) => {
  const a = t - beat(24), ca = ss(.2, .52, a), d = dis(beat(24)) + V * .32 * (1 - exp(-a / .2)), lle = ss(.85, 1.8, a), ar = ss(1.8, 2.12, a), se = ss(2.55, 2.85, a), pa = ss(3.0, 3.35, a), T = estado(t), z = 1.02 + .2 * ss(1.4, 2.6, a) - .03 * pa; c.save(); cam(c, z, lerp(540, 560, ss(1.2, 2.4, a)), 1050, 540, 960); L.nevada(c, t, d);
  const caido = {...ECHADO, s: [36, -33], hd: [90, -30], ha: .26}, huele = {...ECHADO, s: [36, -46], hd: [90, -84], ha: -.22}, J = mezP(mezP(mezP(galope(min(t, beat(24) + .2), .8), caido, ca), huele, se), {...PIE, hd: [84, -140], ha: -.16}, pa), x = 360, S = 2, hd = mix2(J.s, J.hd, .93), ma = ar * (1 - ss(2.95, 3.15, a));
  const nx = lerp(1230, 838, lle), m = sin(a * 13) * (1 - ss(1.68, 1.8, a)), an = solve({hip: [0, -ALTO + 1 + 3 * abs(m)], lean: rad(9), lN: {p: [28 * m, -9 - 9 * max(0, cos(a * 13)) * (1 - ar)]}, lF: {p: [-28 * m, -9]}, aN: {a: [10, 30]}, aF: {h: [58, -150], s: -1}}), hx = (nx - x - (hd[0] - 6 + 7 * sin(t * 8)) * S) / 1.78, hy = (hd[1] - 26) * S / 1.78, aga = solve({hip: [-4, -52], lean: rad(20 + 8 * ma), tilt: rad(8), look: rad(14), lN: {p: [30, -9]}, lF: {p: [-46, -9], ft: 40}, aN: {h: mix2([44, -70], [hx, hy], ma), s: -1}, aF: {h: [50, -128], s: -1}}), JA = mixJ(an, aga, ar);
  if (lle > 0) actor(c, nx, GY, 1.78, q => fig(q, JA, ABUELA, nana(t, {mid: (k, j) => farol(k, ...j.aF[1])})), {flip: 1});
  actor(c, x, GY, S, q => perro(q, resp(J, t, .8), T, {t, triste: 1 - se, ojo: a > .45 && se < .4 ? 0 : 1, menea: .35 * se, w: z => .95 - .85 * ss(beat(24) + .15, beat(24) + .5, z) + .3 * ss(28.6, 28.9, z)}));
  if (ma > .1) iluminar(c, {x: nx, gy: GY, S: 1.78, proyecta: 0}, q => {q.translate(nx, GY); q.scale(-1.78, 1.78); limb(q, [JA.s0, JA.aN[0], JA.aN[1]], 20, ABUELA.sleeve); circ(q, ...JA.aN[1], 11.5, '#fdfdff', 4);});
  polvo(c, 470, GY, a - .42, 22, '236,244,255'); if (se > 0) olor(c, t, x + S * (hd[0] + 38), GY + S * (hd[1] + 2), 1150, GY - 420, se * .95, {a: 44}); c.restore(); lluvia(c, t, 210, -520, 520, 24, '#eef6ff', 5);
};

// ---------- la casa nueva ----------
const frente = () => layer('frente', 1500, H, c => {
  lu.cielo(c, [[0, '#1c2350'], [.45, '#6a4a86'], [.85, '#f0906e'], [1, '#ffc896']]); c.save(); lu.loma(c, 'fr1', 900, 200, '#6a5288', 40, 3, 1500); c.restore(); c.fillStyle = lg(c, 0, 520, 0, 1240, [[0, '#d8c4a8'], [1, '#b08e7c']]); c.fillRect(620, 560, 900, 690); for (let y = 600; y < 1240; y += 42) line(c, [[620, y], [1500, y]], 3, 'rgba(80,50,60,.22)'); line(c, [[620, 560], [620, 1240]], 9, INK); poly(c, [[560, 590], [760, 400], [1500, 400], [1500, 590]], '#4a5a88', 9); line(c, [[575, 582], [1500, 582]], 8, '#6a7cb0');
  box(c, 690, 770, 130, 160, 5, '#ffe4a0', 10, '#4a3040'); line(c, [[755, 775], [755, 925]], 7, '#4a3040'); line(c, [[695, 850], [815, 850]], 7, '#4a3040'); glow(c, 755, 850, 210, '255,210,130', .45, 'source-over');
  c.fillStyle = lg(c, 0, 1236, 0, H, [[0, '#8a7a6a'], [.2, '#5c4a4c'], [.6, '#241a26'], [1, '#0b0810']]); c.fillRect(0, 1240, 1500, H); c.fillStyle = '#6f9a5a'; c.fillRect(0, 1232, 1500, 14); line(c, [[250, 1240], [250, 690]], 20, INK); line(c, [[250, 1240], [250, 690]], 11, '#6a5048'); lu.cartel(c, 250, 860, .95, -.03);
});
const FINAL = (c, t) => { // llega, y se tira
  const a = t - 36.42, CAE = 40.5, lle = ss(-.4, 2.5, a), ve = ss(38.5, 38.75, t), pi = ss(39.3, 39.75, t), cor = ss(40.62, 41.3, t), ag = ss(41.2, 41.65, t), cae = cl((t - CAE + .34) / .34), ti = cae * cae, T = {mugre: 1, flaco: 1, raida: 1}, S = 1.85, x = lerp(-150, 262, lle), lam = ss(42.75, 42.95, t) * (1 - ss(43.9, 44.1, t)), fl = lam * (.5 - .5 * cos((t - 42.75) * TAU * 2.6)), ab = ss(41.9, 42.5, t);
  const z = lerp(1.4, 1.06, ss(.3, 2.4, a)) + .13 * ss(41.3, 44.5, t), sh = t > CAE ? 7 * exp(-(t - CAE) * 7) * sin((t - CAE) * 60) : 0; c.save(); cam(c, z, lerp(lerp(340, 540, ss(.3, 2.4, a)), 532, ss(41.3, 44, t)), lerp(1080, 1085, ss(41.3, 44, t)) + sh, 540, 975); c.fillStyle = '#0b0810'; c.fillRect(-300, 1800, 1800, 500); c.drawImage(frente(), -80, 0);
  // puerta
  c.save(); c.beginPath(); c.rect(824, 846, 150, 396); c.clip(); c.fillStyle = lg(c, 0, 846, 0, 1242, [[0, '#ffd890'], [1, '#ffefc4']]); c.fillRect(824, 846, 150, 400); if (ab > 0) {c.save(); c.translate(lerp(1000, 905, ab), 1244); c.scale(-1.24, 1.24); fig(c, solve(parado(t, {lean: 3, look: 12, aN: {h: [30, -205], s: -1}})), PAPA, {t}); c.restore();} c.restore(); const pw = lerp(150, 26, ab); box(c, 974 - pw, 846, pw, 396, 3, '#7a4632', 7); if (ab < .5) circ(c, 974 - pw + 18, 1060, 8, '#f0cf7a', 3); c.strokeStyle = '#3a2430'; c.lineWidth = 12; c.strokeRect(820, 842, 158, 402); circ(c, 899, 806, 15, '#fff2c8', 5); glow(c, 899, 806, 230, '255,214,140', .7); if (ab > 0) {c.save(); c.globalCompositeOperation = 'screen'; poly(c, [[824, 1244], [974, 1244], [760, 1500], [420, 1500]], lg(c, 0, 1244, 0, 1500, [[0, `rgba(255,214,140,${.45 * ab})`], [1, 'rgba(255,200,120,0)']])); c.restore();}
  // el niño, sentado en la caja de la mudanza con el cartel en las manos
  const nx = lerp(750, 668, cor), sen = solve({hip: [-4, -76], lean: rad(lerp(22, 6, ve)), tilt: rad(lerp(20, 2, ve)), look: rad(lerp(24, 6, ve)), lN: {p: [58, -10]}, lF: {p: [44, -10]}, aN: {h: [58, -98], s: -1}, aF: {h: [66, -100], s: -1}}), pie = solve(parado(t, {lean: 6, tilt: 4, aN: {h: [44, -158], s: -1}, aF: {h: [40, -148], s: -1}})), hd0 = [92, -34], ac = 7 * sin(t * 4.2) * (1 - lam), HX = u => (nx - x - u * S) / 1.62, hx = HX(86 + ac), hy = (-65 - 45 * lam) * S / 1.62;
  const abr = solve({hip: [-2, -50], lean: rad(26 + 12 * lam), tilt: rad(10), look: rad(24), lN: {p: [34, -9]}, lF: {p: [-42, -9], ft: 40}, aN: {h: [hx, hy], s: -1}, aF: {h: [62, -96], s: -1}}); let JN = pi < 1 ? mixJ(sen, pie, pi) : ag > 0 ? mixJ(solve(run(t * 2.3, {lean: 14, arm: .7})), abr, ag) : cor > 0 ? mixJ(pie, solve(run(t * 2.3, {lean: 14, arm: .7})), ss(0, .2, cor)) : pie;
  actor(c, 750, GY, 1.62, q => caja(q, -56, 0, 104, 64, ''), {flip: 1}); if (pi > .3) {const u = cl((t - 39.42) / .5); c.save(); c.translate(lerp(640, 610, u), lerp(GY - 160, GY + 6, u * u)); c.rotate(lerp(.2, 1.5, u)); c.scale(1, lerp(1, .8, u)); lu.cartel(c, 0, 0, .42); c.restore();}
  const J = mezP(mezP(paseo(t, 1.55, .72 * (1 - ss(2.2, 2.5, a))), {...PIE, hd: [82, -128], ha: -.02}, ss(2.2, 2.6, a)), {...ECHADO, hd: [94 + 5 * lam, -44 - 36 * lam - 6 * fl], s: [38, -38 - 9 * lam], ha: .1 - .42 * lam - .1 * fl}, ti); if (t < 38.9) {J.hd = [J.hd[0], J.hd[1] + 14 + 4 * sin(a * 9.7)]; J.ha = .12;} J.cola = lerp(56, 92, ss(38.9, 39.3, t)) - 10 * ti; const he = mix2(J.s, J.hd, .93);
  const nin = () => actor(c, nx, GY, 1.62, q => fig(q, JN, NINO, {t, over: pi < .3 ? (k, j) => {k.save(); k.translate(j.aN[1][0] + 8, j.aN[1][1] - 22); k.scale(-1, 1); lu.cartel(k, 0, 0, .3, .1); k.restore(); circ(k, ...j.aN[1], 11.5, '#fdfdff', 4);} : null}), {flip: 1});
  if (ag < .5) nin(); actor(c, x, GY, S, q => perro(q, resp(J, t, 1.3), T, {t, triste: t < 38.9 ? 1 : 0, menea: ss(38.95, 39.3, t) * (1 - ti) * .9 + ss(41.5, 42, t) * .8, ojo: (ti > .6 && t < 41.75) || t > 44.1 || fl > .6 ? 0 : parp(t, .8), lame: fl, w: z => .12 + .5 * exp(-pow((z - CAE - .05) / .15, 2))})); if (ag >= .5) nin();
  polvo(c, x + 60, GY, t - CAE, 24, '236,206,180', .9); if (t < 41) olor(c, t, x + S * (he[0] + 38), GY + S * (he[1] + 2), nx - 30, GY - 230, .9 * (1 - ss(39.6, 40.4, t)), {a: 30}); c.restore(); globo(c, '¿Toby?', 610, 640, 668, 745, back(39.15, 39.4, t) * (1 - ss(40.3, 40.42, t)));
};

// ---------- luces y montaje ----------
const luces = (frio, suelo, F, tono, foso, haz) => ({frio, si: .52, suelo, focos: F, tono, foso, haz});
const dia = (x, y, rgb, o = {}) => foco(x, y, rgb, .95, {sombra: .85, largo: .42, estira: 1.4, filo: 1.1, ...o});
const LU = {
  tarde: () => luces('60,34,70', '50,38,60', [dia(200, 820, '255,226,160'), foco(1000, 480, '150,190,255', .3)], [[2, -1, 9], [10, 4, -10]], [560, 940, '118,96,120', .66], {p: [260, 850], a: -.5, rgb: '255,214,140', abre: 1.4, n: 7, f: .22}),
  casa: () => luces('30,50,90', '40,70,44', [dia(960, 480, '255,244,206'), foco(80, 500, '150,200,255', .3)], [[-1, 0, 6], [8, 4, -6]], [560, 980, '120,124,130', .55]),
  pradera: () => luces('24,64,90', '24,66,34', [dia(840, 540, '255,250,206'), foco(80, 500, '160,214,255', .3)], [[-2, 1, 6], [8, 5, -6]], [560, 940, '116,130,120', .55]),
  bosque: () => luces('90,30,20', '80,34,14', [dia(760, 700, '255,226,150'), foco(80, 480, '255,140,80', .35)], [[4, -2, 2], [12, 4, -10]], [570, 920, '134,88,64', .7], {p: [760, 520], a: PI * .72, rgb: '255,220,140', abre: 1.3, n: 8, f: .3}),
  lodo: () => luces('10,28,34', '26,18,12', [foco(980, 480, '196,226,220', .7, {sombra: .5, largo: .3}), foco(60, 500, '120,160,170', .35)], [[-3, 2, 5], [4, 5, 0]], [570, 940, '84,98,96', .72]),
  ciudad: t => luces('30,10,70', '20,8,44', [paso(1050, 700, dis(t) * .42, 700, '255,110,190', .95, {sombra: .7, largo: .4, radio: .34}), paso(1050, 200, dis(t) * .42, 700, '110,220,255', .9, {sombra: .5, largo: .4, radio: .34})], [[0, -3, 13], [10, 2, -2]], [570, 940, '78,60,118', .8]),
  desierto: () => luces('110,34,20', '116,58,24', [dia(320, 640, '255,240,190'), foco(1040, 560, '255,150,90', .35)], [[5, -2, 3], [12, 5, -12]], [570, 940, '150,104,74', .68]),
  lago: () => luces('50,30,90', '44,24,40', [dia(780, 900, '255,214,170', {largo: .5}), foco(60, 440, '150,160,255', .4)], [[1, -2, 11], [11, 3, -6]], [580, 920, '108,84,124', .7], {p: [760, 930], a: -PI / 2, rgb: '255,206,170', abre: 2.6, n: 9, f: .16}),
  monte: () => luces('8,50,66', '30,84,100', [foco(250, 540, '210,255,244', .85, {sombra: .8, largo: .4, estira: 1.4}), foco(1020, 500, '110,190,220', .4)], [[-3, 3, 9], [5, 7, 0]], [560, 940, '66,104,114', .74]),
  nevada: t => luces('16,24,74', '40,58,120', [foco(60, 460, '150,180,255', .55, {sombra: .6, largo: .34}), foco(790, 960, '255,196,100', 1.0 * ss(26.3, 27.2, t), {sombra: .7, largo: .3})], [[-2, 1, 12], [9, 4, -6]], [540, 1000, '54,64,112', .8]),
  amanecer: () => luces('80,60,130', '110,84,140', [dia(820, 830, '255,232,180', {largo: .5}), foco(80, 440, '190,180,255', .35)], [[1, -1, 9], [10, 5, -6]], [580, 920, '134,112,140', .6], {p: [800, 850], a: PI, rgb: '255,224,170', abre: 2.2, n: 9, f: .22}),
  flores: () => luces('60,50,110', '30,74,34', [dia(280, 520, '255,248,210'), foco(1020, 520, '255,170,210', .3)], [[0, 0, 7], [9, 5, -5]], [560, 940, '130,130,126', .5]),
  carteles: () => luces('70,26,80', '50,24,50', [dia(960, 620, '255,196,140'), foco(60, 460, '170,130,255', .35)], [[3, -3, 10], [12, 3, -8]], [570, 940, '116,80,108', .7]),
  barrio: () => luces('70,40,80', '80,50,56', [dia(250, 780, '255,226,170', {largo: .5}), foco(1020, 520, '190,170,255', .3)], [[2, -1, 8], [11, 5, -8]], [560, 940, '130,104,112', .6], {p: [240, 800], a: 0, rgb: '255,224,170', abre: 2, n: 8, f: .22}),
  final: t => luces('44,24,80', '40,26,48', [foco(910, 800, '255,214,140', 1, {sombra: .85, largo: .4, estira: 1.2}), foco(60, 700, '255,150,120', .5)], [[1, -2, 11], [12, 4, -8]], [540, 990, '92,66,104', .72], {p: [900, 810], a: PI * .72, rgb: '255,206,130', abre: 1.2, n: 6, f: .16}),
};
const esc = (a, b, f, N, l, o = {}) => ({a, b, f, N, luces: LU[l] || LU.tarde, ...o});
const ESC = [esc(0, 4.12, E1, 4, 'casa'), esc(4.12, 5.95, E2, 6, 'casa'), esc(5.95, 7.3, E2b, 6, 'casa'), esc(7.3, 10.48, E3, 8, 'tarde'), esc(10.48, G1, E4, 8, 'tarde', {golpe: .3}), esc(G1, G2, EG1, 12, 'tarde'), esc(G2, G3, EG2, 12, 'tarde', {golpe: .3}), esc(G3, G4, EG3, 12, 'tarde', {golpe: .3}), esc(G4, 14.57, EG4, 8, 'tarde', {golpe: .4})];
const M = [['carretera', 0, 1], ['pradera', 3, 3], ['bosque', 6, 9], ['lodo', 9, 16], ['ciudad', 12, 24], ['desierto', 15, 38], ['lago', 18, 52], ['monte', 21, 70], ['', 24]];
for (let i = 0; i < M.length - 1; i++) {const [k, a, dd] = M[i]; ESC.push(esc(a ? beat(a) : 14.57, beat(M[i + 1][1]), R[k], 16, k === 'carretera' ? 'tarde' : k, {golpe: a ? .5 : 1, dia: dd, fija: uno, k}));}
ESC.push(esc(beat(24), 29.12, ENC, 6, 'nevada', {golpe: .3, k: 'encuentro', dia: 71}));
const M2 = [['amanecer', 0, 86], ['flores', 4, 104], ['carteles', 8, 118], ['barrio', 12, 121]], b2 = q => q ? 29.15 + q * B : 29.12;
M2.forEach(([k, a, dd]) => ESC.push(esc(b2(a), b2(a + 4), R[k], 16, k, {golpe: a ? .5 : 1, dia: dd, fija: uno, k})));
ESC.push(esc(b2(16), 47, FINAL, 4, 'final', {golpe: .3, k: 'final'}));
for (let i = 1; i < ESC.length; i++) ESC[i].a = ESC[i - 1].b;
module.exports = {ESC, LUZ, estado};
