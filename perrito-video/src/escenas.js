// «Eres solo un perro»: las escenas y sus tiempos (segundos de la música).
const n = require('./nucleo'), d0 = require('./decorados'), P = require('./perro');
const {W, H, TAU, INK, B, D, beat, cl, lerp, ss, out, inn, back, mod, hash, rad, layer, tile, lg, rg, glow, rr, box, poly, line, circ, ell, txt, shade, solve, mixJ, mix2, run, fase, limb, fig, gorro, SECO} = n;
const {GY, LUZ, iluminar, actor, uno, cero, pisadas, lluvia, globo, cam, hombro, parado, cuartoFondo, nieve, golpe, RX, V, dist, factura, F, foco, paso, FAROL, LUNA, dn, noche, cuartoL, tubos} = d0;
const {perro, pose, galope, PIE, SENTADO, ECHADO, REVERENCIA} = P;

// ---------- personajes ----------
const AMAR = '#f5b02e';
const DUENO = {top: '#f0a52a', sleeve: AMAR, legs: '#3a4270', hair: '#5b3622', cap: true, shoe: '#f4f4fa'};
const NINO = {top: '#ffcf33', sleeve: '#ffd94f', legs: '#4c5e98', shoe: '#e5482f', hs: 1.3, hair: '#5b3622', cap: true};
const VIEJO = {edad: 1, chapa: 1};
const mezP = (a, b, k) => {const o = {}; for (const i in a) o[i] = Array.isArray(a[i]) ? mix2(a[i], b[i], k) : lerp(a[i], b[i], k); return o;};
const resp = (J, t, k = 1) => ({...J, s: [J.s[0], J.s[1] + 1.1 * k * Math.sin(t * 2.6)], hd: [J.hd[0], J.hd[1] + 1.6 * k * Math.sin(t * 2.6 - .5)]});
const parpadeo = (t, s = 0) => mod(t + s, 2.7) < .11 ? 0 : 1;
/** El gorro del niño, colgado de la boca del perro. */
const gorroBoca = t => (c, J, at) => {const [x, y] = at(33, 17); c.save(); c.translate(x, y); c.rotate(-1.5 + .2 * Math.sin(TAU * (t - D) / B)); gorro(c, -29, 5, 27, 0, AMAR); c.restore(); line(c, [at(39, 13), at(33, 18), at(24, 17)], 4, INK);};

// ---------- sala ----------
const salaFondo = () => layer('sala', 1300, H, c => {
  c.fillStyle = lg(c, 0, 0, 0, 1235, [[0, '#140f14'], [.35, '#3b2c33'], [.7, '#6a4c48'], [1, '#5c4140']]); c.fillRect(0, 0, 1300, 1235);
  c.globalAlpha = .07; for (let x = 0; x < 1300; x += 60) {c.fillStyle = x % 120 ? '#fff' : '#000'; c.fillRect(x, 0, 30, 1235);} c.globalAlpha = 1;
  c.fillStyle = '#3a2622'; c.fillRect(0, 1196, 1300, 40); c.fillStyle = '#6f4c3c'; c.fillRect(0, 1194, 1300, 6);
  c.fillStyle = lg(c, 0, 1235, 0, H, [[0, '#7a5038'], [.35, '#3f271c'], [.8, '#150c09'], [1, '#080504']]); c.fillRect(0, 1235, 1300, H); for (let i = 0; i < 9; i++) line(c, [[0, 1262 + i * i * 9], [1300, 1262 + i * i * 9]], 2.5, 'rgba(20,8,4,.4)');
  // ventana de noche
  box(c, 210, 690, 220, 270, 4, lg(c, 0, 690, 0, 960, [[0, '#13265c'], [1, '#3a5ea8']]), 14, '#2a1a18'); circ(c, 360, 752, 22, '#f6f1dc'); glow(c, 360, 752, 90, '210,225,255', .7); line(c, [[320, 690], [320, 960]], 8, '#2a1a18'); line(c, [[210, 825], [430, 825]], 8, '#2a1a18');
  poly(c, [[186, 672], [250, 672], [226, 830], [206, 992], [186, 992]], '#a83f38', 5); poly(c, [[454, 672], [390, 672], [414, 830], [434, 992], [454, 992]], '#a83f38', 5); line(c, [[170, 672], [470, 672]], 12, '#2a1a18');
  // alfombra y percha con la correa
  ell(c, 560, 1282, 520, 40, '#7c2f34'); ell(c, 560, 1280, 470, 30, '#a34a45'); ell(c, 560, 1279, 420, 22, '#8a383a');
  box(c, 520, 726, 130, 18, 6, '#3a2420', 5); for (const x of [545, 585, 625]) line(c, [[x, 742], [x, 762], [x + 8, 762]], 6, '#d8c9a8');
  c.beginPath(); c.moveTo(546, 760); c.bezierCurveTo(500, 900, 590, 960, 556, 780); c.lineWidth = 11; c.strokeStyle = INK; c.stroke(); c.lineWidth = 5.5; c.strokeStyle = '#3f7fc4'; c.stroke();
});
/** Marco con la foto del niño y el cachorro; la misma foto se ve luego de cerca. */
const foto = (c, t = 0) => { // 400 × 300, centrada
  c.save(); c.beginPath(); c.rect(-200, -150, 400, 300); c.clip(); c.fillStyle = lg(c, 0, -150, 0, 110, [[0, '#8fc4ee'], [1, '#e8f5ff']]); c.fillRect(-200, -150, 400, 300);
  for (const [x, s] of [[-160, 1], [-105, .75], [165, 1.05]]) for (let i = 0; i < 3; i++) poly(c, [[x, 6 - s * (100 - i * 26)], [x + s * (22 + i * 9), 60 - s * (62 - i * 30)], [x - s * (22 + i * 9), 60 - s * (62 - i * 30)]], ['#4f8f78', '#3f7d68', '#33695a'][i], 0);
  c.fillStyle = '#fbfdff'; c.beginPath(); c.moveTo(-200, 68); c.quadraticCurveTo(-60, 38, 60, 62); c.quadraticCurveTo(140, 74, 200, 54); c.lineTo(200, 150); c.lineTo(-200, 150); c.fill();
  c.save(); c.translate(-46, 128); c.scale(.86, .86); fig(c, solve({hip: [0, -44], lean: rad(12), tilt: rad(8), look: rad(10), lN: {p: [30, -9]}, lF: {p: [-44, -9], ft: 40}, aN: {h: [66, -78], s: -1}, aF: {h: [78, -96], s: -1}}), {...NINO, gorro: AMAR}, {t}); c.restore();
  c.save(); c.translate(64, 130); c.scale(-.98, .98); perro(c, {...SENTADO, hd: [50, -134]}, {cria: 1}, {t}); c.restore();
  c.save(); c.translate(-46, 128); c.scale(.86, .86); const J = solve({hip: [0, -44], lean: rad(12), lN: {p: [30, -9]}, lF: {p: [-44, -9]}, aN: {h: [66, -78], s: -1}, aF: {h: [78, -96], s: -1}}); limb(c, [J.s0, J.aN[0], J.aN[1]], 20, NINO.sleeve); circ(c, ...J.aN[1], 11.5, '#fff', 4); c.restore();
  for (let i = 0; i < 40; i++) circ(c, hash(i) * 400 - 200, hash(i, 2) * 300 - 150, 1.5 + 2 * hash(i, 3), 'rgba(255,255,255,.9)'); c.restore();
};
const marco = (c, x, y, s, r = 0) => {c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); box(c, -232, -182, 464, 364, 14, lg(c, -232, -182, 232, 182, [[0, '#b9783e'], [.5, '#8a5226'], [1, '#5f3516']]), 9); box(c, -208, -158, 416, 316, 4, '#fbf4e6', 5); foto(c); c.restore();};
const sala = (c, t, z, fx, fy, pinta, sinFoto) => {
  c.save(); cam(c, z, fx, fy, 540, 930); c.drawImage(salaFondo(), -110, 0);
  if (sinFoto) {rr(c, 682, 753, 120, 94, 4); c.fillStyle = 'rgba(255,225,200,.09)'; c.fill(); circ(c, 742, 762, 4, '#1a1012'); marco(c, 392, 1128, .3, -.05);} else marco(c, 742, 800, .26, -.02);
  // lámpara de pie
  line(c, [[905, 1236], [905, 800]], 13, INK); line(c, [[905, 1236], [905, 800]], 6, '#c9a24a'); ell(c, 905, 1240, 46, 9, INK); glow(c, 905, 760, 330, '255,208,130', .62); poly(c, [[868, 690], [942, 690], [972, 800], [838, 800]], lg(c, 0, 690, 0, 800, [[0, '#ffdf9a'], [1, '#fff3cf']]), 6);
  pinta(); c.restore();
};
const pelota = (c, x, y, r, a) => {c.save(); c.translate(x, y); c.rotate(a); circ(c, 0, 0, r, '#c6e23c', 5); c.lineWidth = 3.5; c.strokeStyle = '#fff'; c.beginPath(); c.arc(-r * 1.2, 0, r, -.85, .85); c.moveTo(r * 1.2 + r * Math.cos(Math.PI - .85), r * Math.sin(Math.PI - .85)); c.arc(r * 1.2, 0, r, Math.PI - .85, Math.PI + .85); c.stroke(); c.restore();};
const movil = (k, j) => {const p = j.aN[1]; k.save(); k.translate(p[0] + 5, p[1] - 8); k.rotate(.35); box(k, -5, -24, 12, 42, 4, '#20222e', 3.5); k.fillStyle = '#bfe4ff'; k.fillRect(-6, -20, 4, 34); k.restore(); circ(k, ...p, 10.5, '#fdfdff', 4);};

const E1 = (c, t) => { // trae la pelota; «Eres solo un perro»
  const z = 1.04 + .1 * ss(0, 4.1, t), sv = .62, rd = cl((t - sv) / 1.0), bx = lerp(452, 628, 1 - Math.pow(1 - rd, 2)), triste = ss(2.5, 3.3, t);
  sala(c, t, z, lerp(540, 520, ss(2, 4, t)), lerp(985, 1010, ss(2, 4, t)), () => {
    const cam1 = ss(3.2, 4.1, t), J = solve(parado(t, {s: 1, lean: 4 - 9 * ss(2.2, 2.5, t), tilt: 10 - 3 * ss(2.2, 2.5, t), look: 16 - 4 * triste, aN: {h: [44, -168], s: -1}, aF: {a: [10, 26]}}));
    actor(c, 770, GY, 1.98, q => fig(q, J, DUENO, {t, over: movil}), {flip: 1}); 
    const pos = mezP(mezP(PIE, SENTADO, ss(1.0, 1.5, t)), {...SENTADO, hd: [58, -118], ha: .22, cola: 74}, triste);
    const enBoca = t < sv; actor(c, 330, GY, 1.75, q => perro(q, resp(pos, t), VIEJO, {t, menea: (1 - ss(2.3, 2.8, t)) * .9, ojo: parpadeo(t, .4), w: z => .3 * Math.exp(-Math.pow((z - 2.62) / .16, 2)), encima: enBoca ? (k, j, at) => pelota(k, ...at(38, 17), 11, .4) : null}));
    if (!enBoca) {const h = Math.abs(Math.cos((t - sv) * 9)) * 74 * Math.exp(-(t - sv) * 4.2) * (rd < 1 ? 1 : 0); actor(c, bx, GY, 1, q => pelota(q, 0, -19 - h, 19, (bx - 452) / 19), {sombra: .5});}
  });
  globo(c, 'Ahora no, Toby.', 660, 560, 740, 650, back(1.15, 1.4, t) * (1 - ss(2.12, 2.2, t))); globo(c, 'Eres solo un perro.', 640, 560, 740, 650, back(2.25, 2.5, t));
};

// ---------- el día que se conocieron ----------
const calle = () => layer('callelluvia', W + 200, H, c => {
  c.fillStyle = lg(c, 0, 0, 0, 1200, [[0, '#04070f'], [.5, '#13243d'], [1, '#2b4c6c']]); c.fillRect(0, 0, W + 200, H); for (let y = 560; y < 1200; y += 34) for (let x = (y / 34 % 2) * 34 - 34; x < W + 200; x += 68) {c.fillStyle = `rgba(140,175,215,${.05 + .06 * hash(x, y)})`; c.fillRect(x + 2, y + 2, 64, 30);}
  for (const x of [120, 900]) {glow(c, x + 85, 760, 230, '255,214,130', .45, 'source-over'); box(c, x, 660, 170, 210, 5, '#ffe39a', 9, '#0c1626'); line(c, [[x + 85, 660], [x + 85, 870]], 7, '#0c1626'); line(c, [[x, 765], [x + 170, 765]], 7, '#0c1626');}
  c.fillStyle = lg(c, 0, 1200, 0, H, [[0, '#4a6d8c'], [.25, '#203a54'], [.7, '#0a1522'], [1, '#03070c']]); c.fillRect(0, 1206, W + 200, H); c.fillStyle = '#0b1624'; c.fillRect(0, 1198, W + 200, 12); for (let i = 0; i < 9; i++) ell(c, hash(i) * 1280, 1300 + hash(i, 2) * 300, 120, 12, 'rgba(170,210,235,.2)');
});
const paraguas = (c, x, y, s = 1) => {c.save(); c.translate(x, y); c.scale(s, s); line(c, [[0, 0], [0, -118]], 10, INK); line(c, [[0, 0], [0, -118]], 4.5, '#cfd6e4'); c.beginPath(); c.moveTo(-104, -96); c.quadraticCurveTo(-92, -190, 0, -194); c.quadraticCurveTo(92, -190, 104, -96); for (const u of [69, 0, -69]) c.quadraticCurveTo(u, -122, u - 35, -96); c.closePath(); c.fillStyle = lg(c, -100, 0, 100, 0, [[0, '#2f7fd0'], [1, '#5fb2f2']]); c.fill(); c.lineWidth = 6; c.strokeStyle = INK; c.lineJoin = 'round'; c.stroke(); for (const u of [-35, 35]) {c.beginPath(); c.moveTo(0, -192); c.quadraticCurveTo(u * 1.2, -160, u, -96); c.lineWidth = 3; c.stroke();} c.restore();};
const E2 = (c, t) => { // la caja, el trueno, el niño y su bufanda roja
  const rel = t > 5.03 ? Math.exp(-(t - 5.03) * 5) : 0, z = lerp(1.32, 1.12, ss(5.0, 5.9, t)) + .16 * ss(6.2, 7.6, t); c.save(); cam(c, z, lerp(520, 575, ss(5, 5.9, t)), 1080, 540, 1000); c.drawImage(calle(), -100, 0); if (rel > .02) {c.fillStyle = `rgba(190,215,255,${.4 * rel})`; c.fillRect(-100, 0, 1300, 1210);}
  const lleg = ss(5.1, 5.95, t), ag = ss(5.95, 6.3, t), pone = ss(6.35, 6.7, t), nx = lerp(1130, 762, lleg), ph = (t - 5.1) * 2.6, m = Math.sin(ph * TAU) * (1 - ss(5.85, 5.95, t));
  const an = solve({hip: [0, -122 + 3 * Math.abs(m)], lean: rad(6), lN: {p: [34 * m, -9 - 14 * Math.max(0, Math.cos(ph * TAU)) * (1 - ss(5.85, 5.95, t))]}, lF: {p: [-34 * m, -9]}, aN: {a: [30, 100]}, aF: {h: [62, -150], s: -1}}), aga = solve({hip: [-6, -48], lean: rad(16), tilt: rad(6), look: rad(10), lN: {p: [28, -9]}, lF: {p: [-46, -9], ft: 40}, aN: {h: [lerp(40, 72, pone), lerp(-96, -84, pone)], s: -1}, aF: {h: [58, -118], s: -1}}), JN = mixJ(an, aga, ag);
  const frio = (1 - ss(6.2, 6.7, t)) * 1.6 * Math.sin(t * 46), susto = rel * 10;
  const pinta = q => {perro(q, {...SENTADO, hd: [52 + frio * .5 + 4 * pone, -134 + susto + 16 * (1 - lleg)], ha: .16 * (1 - lleg) - .12 * pone}, {cria: 1, panuelo: t > 6.55 ? 1 : 0}, {t, menea: ss(6.6, 6.9, t), ojo: rel > .3 ? 0 : 1, w: z => .35 * Math.exp(-Math.pow((z - 6.72) / .15, 2))});};
  box(c, 330, 1130, 270, 100, 4, '#6e4a26', 7); actor(c, 440, GY - 34, 1.42, pinta, {sombra: 0, proyecta: 0});
  iluminar(c, {x: 465, gy: GY, S: 1.1, caja: [270, 1100, 400, 190]}, q => {poly(q, [[322, 1158], [608, 1158], [592, GY], [338, GY]], lg(q, 0, 1158, 0, GY, [[0, '#c98f52'], [1, '#97642f']]), 7); poly(q, [[322, 1158], [292, 1186], [312, 1200], [330, 1176]], '#d9a566', 6); poly(q, [[608, 1158], [640, 1184], [620, 1200], [602, 1176]], '#d9a566', 6); txt(q, 'REGALO', 465, 1196, 38, '#3b2412', {w: 900, ls: 1}); txt(q, 'CACHORRO', 465, 1231, 30, '#3b2412', {w: 800, ls: 1});});
  if (t > 5.08) {actor(c, nx, GY, 1.5, q => {fig(q, JN, {...NINO, gorro: AMAR}, {t, behind: (k, j) => {}, over: (k, j) => {if (t < 6.55) for (const [w, col] of [[15, INK], [8.5, '#f2382a']]) line(k, [[j.sh[0] - 6, j.sh[1] + 2], [j.sh[0] + 14, j.sh[1] + 6], ...(pone > 0 ? [mix2([j.sh[0] + 14, j.sh[1] + 40], j.aN[1], pone)] : [[j.sh[0] + 10, j.sh[1] + 46]])], w, col); paraguas(k, j.aF[1][0] + 8, j.aF[1][1] + 6, 1);}});}, {flip: 1, reflejo: .15});}
  c.restore(); lluvia(c, t, 170, -260, 1900, 60, '#cfe2ff', 3.6);
  if (t > 6.9) for (let i = 0; i < 3; i++) {const a = t - 6.9 - i * .16; if (a > 0) corazon(c, 470 + 34 * Math.sin(a * 5 + i * 2) + i * 26, 800 - a * 150, 26 + 8 * i, cl(a * 6) * cl(1.6 - a * 1.6));}
};
const corazon = (c, x, y, s, k) => {if (k <= 0) return; c.save(); c.globalAlpha = k; c.translate(x, y); c.scale(s / 16, s / 16); c.beginPath(); c.moveTo(0, 14); c.bezierCurveTo(-26, -4, -14, -22, 0, -9); c.bezierCurveTo(14, -22, 26, -4, 0, 14); c.fillStyle = '#ff4a3d'; c.fill(); c.lineWidth = 4; c.strokeStyle = INK; c.stroke(); c.restore();};

const E3 = (c, t) => { // el cachorro trepa a la cama y se queda
  const a = t - 7.7, z = 1.1 + .06 * a; c.save(); cam(c, z, 560, 1050, 540, 980); c.drawImage(cuartoFondo(), 0, 0, W, H, -60, 0, W + 120, H);
  iluminar(c, {x: 600, gy: GY, S: 1.4, caja: [230, 860, 760, 420]}, q => {
    box(q, 262, 960, 26, 298, 8, '#7a4b2c', 7); box(q, 868, 900, 28, 358, 8, '#7a4b2c', 7); box(q, 280, 1150, 596, 46, 8, '#8f5a35', 7); rr(q, 286, 1084, 586, 74, 24); q.fillStyle = '#e9eefb'; q.fill(); q.lineWidth = 7; q.strokeStyle = INK; q.stroke();
    box(q, 730, 1034, 134, 62, 28, '#ffffff', 7);
    q.save(); q.translate(764, 1046); q.rotate(-.12); circ(q, 0, 0, 44, '#fdfdff', 7); q.save(); q.beginPath(); q.arc(0, 0, 41, 0, TAU); q.clip(); q.fillStyle = NINO.hair; q.beginPath(); q.moveTo(50, -50); q.lineTo(50, 40); q.quadraticCurveTo(14, 10, 8, -50); q.fill(); q.restore(); line(q, [[-22, 2], [-12, 5]], 4, INK); q.restore();
    const r = 4 * Math.sin(t * 2.4); q.beginPath(); q.moveTo(292, 1152); q.lineTo(296, 1090); q.quadraticCurveTo(420, 1040 - r, 560, 1046 - r); q.quadraticCurveTo(680, 1040 - r, 724, 1080); q.lineTo(728, 1152); q.closePath(); q.fillStyle = lg(q, 0, 1040, 0, 1152, [[0, '#4f7fd6'], [1, '#2f549e']]); q.fill(); q.lineWidth = 7; q.stroke(); for (const [x, y] of [[380, 1100], [470, 1076], [560, 1100], [640, 1078], [450, 1126], [610, 1128]]) circ(q, x, y, 9, '#ffd34d');
  });
  const sal = cl(a / .5), x = lerp(250, 450, ss(0, 1, sal)), y = lerp(GY, 1056, ss(0, 1, sal)) - 130 * Math.sin(Math.PI * sal), ac = ss(.62, 1.0, a), J = mezP(sal < 1 ? {...PIE, s: [40, -92 + 8 * sal], tn: [-62 + 20 * sal, -10], dn: [58, -26 + 18 * sal]} : PIE, ECHADO, ac);
  actor(c, x, y, 1.18, q => perro(q, resp(J, t), {cria: 1}, {t, menea: .8 * (1 - ss(1.1, 1.5, a)), ojo: a > 1.35 ? 0 : 1, w: z => .7 * Math.exp(-Math.pow((z - 7.95) / .16, 2))}), {sombra: .2, proyecta: 0});
  c.restore();
};
const PUERTA = 10.5;
const E4 = (c, t) => { // el niño sale a la nieve y la puerta se cierra
  const T = PUERTA, cierra = inn(10.05, T, t), ab = 1 - cierra, sh = t > T ? Math.exp(-(t - T) * 7) * Math.sin((t - T) * 70) * 13 : 0, x0 = 610, x1 = 880, y0 = 742;
  c.save(); cam(c, 1.02 + .1 * ss(9.6, 11.1, t), 480, 1060, 500 + sh, 1040 + sh * .5);
  c.fillStyle = lg(c, 0, 0, 0, 1235, [[0, '#0a0608'], [.6, '#33222a'], [1, '#4c3338']]); c.fillRect(-90, -100, 1300, 1335); c.fillStyle = lg(c, 0, 1235, 0, H, [[0, '#4c3228'], [.5, '#1c1210'], [1, '#050303']]); c.fillRect(-90, 1235, 1300, 900); c.fillStyle = '#1d1214'; c.fillRect(-90, 1222, 1300, 14);
  c.save(); c.beginPath(); c.rect(x0, y0, x1 - x0, GY - 20 - y0); c.clip(); c.fillStyle = lg(c, 0, y0, 0, 1240, [[0, '#6f97cc'], [.7, '#cfe2fa'], [1, '#ffffff']]); c.fillRect(x0, y0, 300, 520); const ab2 = out(9.6, 10.4, t), m = Math.sin((t - 9.6) * 2.2 * TAU);
  c.save(); c.translate(lerp(700, 790, ab2), 1246); c.scale(lerp(1.35, 1.05, ab2), lerp(1.35, 1.05, ab2)); fig(c, solve({hip: [0, -120], lean: rad(6), lN: {p: [32 * m, -9 - 12 * Math.max(0, Math.cos((t - 9.6) * 2.2 * TAU))]}, lF: {p: [-32 * m, -9]}, aN: {a: [-20 * m, 10 - 20 * m]}, aF: {a: [150 + 14 * Math.sin(t * 18), 170]}}), {...NINO, top: '#3f8fd0', sleeve: '#58a6e6', gorro: AMAR}, {t}); c.restore(); lluvia(c, t, 90, -900, 520, 26, '#ffffff', 5); c.restore();
  c.strokeStyle = '#2b1a18'; c.lineWidth = 20; c.strokeRect(x0 - 8, y0 - 8, x1 - x0 + 16, 1240 - y0 + 8);
  if (ab > .002) {c.save(); c.globalCompositeOperation = 'screen'; const wx = (x1 - x0) * ab; poly(c, [[x0, 1238], [x0 + wx, 1238], [x0 - 130 + wx * 1.15, 1620], [x0 - 560, 1620]], lg(c, 0, 1238, 0, 1620, [[0, `rgba(170,214,255,${.55 * ab})`], [1, 'rgba(130,180,255,0)']])); c.restore();}
  const wl = (x1 - x0) * cierra + 34 * ab, sk = 46 * ab * (1 - ab) * 2 + 20 * ab; poly(c, [[x1, y0], [x1 - wl, y0 - sk], [x1 - wl, 1238 + sk], [x1, 1238]], lg(c, x1 - wl, 0, x1, 0, [[0, '#8a5a40'], [1, '#5a3a2c']]), 6); if (cierra > .35) {for (const [a, b] of [[.1, .42], [.52, .92]]) poly(c, [[x1 - wl * .86, lerp(y0, 1238, a)], [x1 - wl * .14, lerp(y0, 1238, a)], [x1 - wl * .14, lerp(y0, 1238, b)], [x1 - wl * .86, lerp(y0, 1238, b)]], 'rgba(0,0,0,.16)', 4); circ(c, x1 - wl * .88, 1010, 10, '#e2b24a', 4);}
  const tr = ss(9.6, 10.0, t), g = z => .75 * Math.exp(-Math.pow((z - T - .15) / .14, 2)), J = mezP(PIE, SENTADO, ss(T + .1, T + .4, t)), k = ss(9.62, 9.95, t);
  if (k < 1) {J.dn = [44 + 10 * Math.sin(t * 30), -7 - 8 * Math.max(0, Math.cos(t * 30))]; J.tn = [-52 - 10 * Math.sin(t * 30), -7 - 8 * Math.max(0, -Math.cos(t * 30))];}
  actor(c, lerp(200, 330, tr), GY, 1.8, q => perro(q, resp({...J, hd: [J.hd[0], J.hd[1] + 5 * ss(T + .3, T + .55, t)]}, t), {chapa: 1}, {t, menea: 1 - ss(T - .1, T + .1, t), w: g}));
  c.restore();
};
const E5 = (c, t) => { // ya es de noche y el niño no vuelve
  const a = t - 11.1; c.save(); cam(c, 1.1 + .07 * a, 520, 1000, 540, 930); c.drawImage(cuartoFondo(), 0, 0, W, H); 
  c.save(); c.beginPath(); c.rect(608, 648, 274, 274); c.clip(); lluvia(c, t, 200, -1500, 700, 34, '#eef4ff', 4); c.restore();
  // reloj de pared: las horas vuelan
  const h = lerp(4, 9, ss(.0, .7, a)); circ(c, 510, 700, 54, '#f7f1e2', 8); for (let i = 0; i < 12; i++) circ(c, 510 + 42 * Math.sin(i * TAU / 12), 700 - 42 * Math.cos(i * TAU / 12), i % 3 ? 2.5 : 4.5, INK); line(c, [[510, 700], [510 + 24 * Math.sin(h * TAU / 12), 700 - 24 * Math.cos(h * TAU / 12)]], 8, INK); line(c, [[510, 700], [510 + 36 * Math.sin(h * TAU), 700 - 36 * Math.cos(h * TAU)]], 5, '#c8342a');
  // cama vacía
  iluminar(c, {x: 780, gy: GY, S: 1.4, caja: [560, 980, 520, 300], proyecta: .4}, q => {box(q, 1010, 1000, 28, 258, 8, '#7a4b2c', 7); box(q, 640, 1160, 380, 44, 8, '#8f5a35', 7); box(q, 652, 1040, 24, 218, 8, '#7a4b2c', 7); box(q, 676, 1106, 340, 60, 18, '#4f7fd6', 7); box(q, 900, 1070, 110, 50, 24, '#fff', 7);});
  const al = back(11.86, 12.0, t, 2), J = mezP({...SENTADO, hd: [54, -136], ha: -.18}, {...PIE, hd: [84, -146], ha: -.1}, cl(al)); actor(c, 400, GY, 1.85, q => perro(q, resp(J, t), {chapa: 1}, {t, ojo: parpadeo(t, .9), w: z => .55 * Math.exp(-Math.pow((z - 12.0) / .12, 2)), oreja: {}}));
  c.restore();
};
const G1 = 13.235, G2 = 13.465, G3 = 13.69, G4 = 14.12, S6 = 2.6;
const nevado = (c, t) => nieve(c, 380, t);
const E6 = (c, t) => { // el gorro, solo en la nieve
  const a = t - 12.36, ll = out(0, .42, a), z = 1 + .1 * ss(.3, .9, a); c.save(); cam(c, z, 560, 1080, 540, 1000); nevado(c, t); const x = lerp(60, 330, ll), ol = ss(.38, .6, a), J = ll < .9 ? galope(t) : mezP(PIE, {...PIE, s: [38, -70], hd: [92, -62], ha: .42, b: -4, cola: 104}, ol);
  actor(c, x, GY, 2.3, q => perro(q, J, {}, {t, w: z => .9 * (1 - ss(12.6, 12.95, z)) + .3 + .1 * Math.sin(z * 7)}));
  actor(c, 660, GY + 4, 2.0, q => {q.rotate(-.42); gorro(q, 0, 2, 32, 0, AMAR); q.rotate(.42); ell(q, 0, 8, 52, 11, '#dbe7ff');}, {sombra: .3, proyecta: .6}); c.restore(); lluvia(c, t, 170, -1500, 520, 52, '#e6eeff', 4.2);
  if (ol > .6) txt(c, '!', 600, 760, 110 * back(12.98, 13.1, t), '#ffd34d', {w: 900});
};
const cerca = (c, t, z, fx, fy, J, o = {}, L = {}) => {c.save(); cam(c, z, fx, fy, 540, 900); nevado(c, t); actor(c, 400, GY, S6, q => perro(q, J, L, {t, w: z => .5 + .12 * Math.sin(z * 8), ...o})); if (o.tras) o.tras(c); c.restore(); lluvia(c, t, 130, -1700, 520, 80, '#e6eeff', 6);};
const nievePolvo = (c, x, y, a, N = 26) => {for (let i = 0; i < N; i++) {const an = -Math.PI * (.08 + .84 * hash(i, 2)), v = 120 + 330 * hash(i, 1), r = (3 + 7 * hash(i, 3)) * cl(1 - a * 2.4); if (r > 0) circ(c, x + Math.cos(an) * v * a, y + Math.sin(an) * v * a + 700 * a * a, r, '#f3f7ff');}};
const E7 = (c, t) => { // 1 · la pata se clava en la nieve
  const a = t - G1, k = back(G1 - .015, G1 + .08, t, 1.4), z = 2.9 + .15 * k; cerca(c, t, z, 535 + 3 * Math.sin(a * 90) * Math.exp(-a * 18), 1185, {...PIE, s: [40, -78], dn: [lerp(40, 58, k), lerp(-46, -7, k)], hd: [82, -120]}, {tras: q => {nievePolvo(q, 552, GY - 4, Math.max(0, a - .02)); golpe(q, 556, GY - 22, a, 40, 120);}});
};
const E8 = (c, t) => { // 2 · muerde el gorro
  const a = t - G2, k = back(G2 - .015, G2 + .09, t, 1.6), J = {...PIE, hd: [82, lerp(-108, -134, k)], ha: lerp(.3, -.08, k)}; cerca(c, t, 1.95 + .1 * k, 640, 950, J, {encima: gorroBoca(D + .1 * a), tras: q => golpe(q, 716, 962, a, 70, 170)});
};
const E9 = (c, t) => { // 3 · levanta la mirada: orejas y pañuelo al viento
  const a = t - G3, k = back(G3 - .015, G3 + .1, t, 1.6), J = {...PIE, hd: [84, lerp(-124, -140, k)], ha: lerp(.16, -.05, k)}; cerca(c, t, 2.5 + .12 * a + .1 * k, 585, 905, J, {encima: gorroBoca(D), ojo: a < .03 ? .1 : 1, w: z => .35 + .75 * ss(G3 - .02, G3 + .16, z), tras: q => golpe(q, 640, 890, a, 95, 190)});
};
const AGACHA = {...PIE, h: [-58, -74], s: [28, -66], b: 6, hd: [76, -92], ha: -.02, tn: [-58, -7], tf: [-40, -7], dn: [66, -7], df: [52, -7], cola: 96};
const E10 = (c, t) => { // se agazapa
  const a = t - G4, k = ss(0, .3, a); c.save(); cam(c, 1.12 - .12 * inn(.2, .45, a), 540, 1040, 540, 1000); nevado(c, t); actor(c, RX - 26 * k, GY, S6, q => perro(q, mezP(PIE, AGACHA, k), {}, {t, w: z => .45 + .1 * Math.sin(z * 9), encima: gorroBoca(D)})); c.restore(); lluvia(c, t, 180, -1600, 520, 60, '#e6eeff', 4.4);
};

// ---------- la carrera: una vida entera a su lado ----------
const RS = 2.6, EDAD = t => cl((t - beat(13)) / (11 * B)), CRIA = 0;
const corre = (c, t, o = {}) => {
  const e = o.edad ?? EDAD(t); pisadas(c, t, RX + 60, GY + 6, RS * .8, o.polvo || '230,230,240', V, D); let J = galope(t, 1 - .2 * e); if (o.J) J = o.J(J);
  if (!SECO.on && LUZ.aire) glow(c, RX + 60, GY - 250, 520, LUZ.aire[0], LUZ.aire[1]);
  actor(c, RX, GY, RS, q => perro(q, J, {edad: e, ...o.L}, {t, w: o.w || uno, heroe: true, lengua: !o.encima, encima: o.encima, ...o.o}), {reflejo: o.reflejo, rot: o.rot, proyecta: o.proyecta});
};
/** El dueño corriendo; k = 0 niño, 1 adulto. */
const acompana = (c, t, x, S, L, o = {}) => actor(c, x, o.gy || GY - 14, S, q => fig(q, o.J || solve(run(fase(t) + (o.f ?? .3), o.run || {})), L, {t, ...o.fig}), o);
const R = {};
R.nieve = (c, t) => {nieve(c, dist(t) + 380, t); corre(c, t, {polvo: '245,249,255', encima: gorroBoca(t), w: z => ss(D - .02, D + .2, z) * 1.04, J: J => mezP(AGACHA, J, out(D - .04, D + .14, t))}); lluvia(c, t, 200, -1650, 520, 62, '#e6eeff', 4.4);};
const pinos = q => {for (let i = 0; i < 6; i++) {const x = 130 + i * 260, s = .8 + .5 * hash(i, 4); box(q, x - 12, 640, 24, 160, 3, '#1a1a38', 0); for (let k = 0; k < 4; k++) {const y = 700 - k * 120 * s, w = (150 - k * 28) * s; poly(q, [[x, y - 190 * s], [x + w, y], [x - w, y]], shade('#2c3f74', k * .07), 0); poly(q, [[x, y - 190 * s], [x + w * .42, y - 112 * s], [x + w * .1, y - 124 * s], [x - w * .16, y - 100 * s], [x - w * .42, y - 112 * s]], '#dfe9ff', 0);}}};
R.encuentra = (c, t) => { // lo encuentra
  const d = dist(t), a = t - beat(4), px = 1420 - 760 * out(0, .8, a) , le = ss(.3, .55, a); c.fillStyle = lg(c, 0, 0, 0, 1080, [[0, '#0a0a2a'], [.45, '#3a2f74'], [.8, '#b06a9c'], [1, '#ffc0a0']]); c.fillRect(-300, -300, 1700, 1500);
  tile(c, 'pin2', 1560, 800, 460, d * .16, q => {q.globalAlpha = .45; pinos(q); q.globalAlpha = 1;}); tile(c, 'pin1', 1560, 800, 420, d * .42, pinos);
  c.fillStyle = lg(c, 0, 1130, 0, H, [[0, '#f3dff0'], [.2, '#b3a6dc'], [.55, '#4a4c94'], [.85, '#10143a'], [1, '#060818']]); c.fillRect(-300, 1140, 1700, 1200); tile(c, 'nsu', 1500, 420, 1160, d, q => {for (let i = 0; i < 16; i++) ell(q, hash(i) * 1400, 30 + hash(i, 2) * 360, 80 + 60 * hash(i, 3), 10, 'rgba(255,240,250,.4)');});
  const J = mixJ(solve({hip: [0, -30], lean: rad(20), tilt: rad(24), look: rad(28), lN: {p: [54, -9]}, lF: {p: [42, -9]}, aN: {h: [52, -66], s: -1}, aF: {h: [56, -60], s: -1}}), solve({hip: [0, -70], lean: rad(8), tilt: rad(-4), look: rad(-4), lN: {p: [34, -9]}, lF: {p: [-46, -9], ft: 40}, aN: {a: [96, 108]}, aF: {a: [112, 124]}}), le);
  actor(c, px + 190, GY - 6, 1.7, q => fig(q, J, {...NINO, top: '#3f8fd0', sleeve: '#58a6e6'}, {t}), {flip: 1}); corre(c, t, {polvo: '255,240,250', encima: gorroBoca(t)}); lluvia(c, t, 90, -1200, 420, 40, '#fff4fb', 4);
};
R.bus = (c, t) => {F.bus(c, t); corre(c, t, {polvo: '200,150,180'});};
R.lluvia = (c, t) => {F.lluvia(c, t); corre(c, t, {polvo: '190,220,240', reflejo: .2}); lluvia(c, t, 170, -700, 2000, 62, '#cfe2f4', 3.8);};
R.bici = (c, t) => {F.bici(c, t); corre(c, t, {polvo: '230,170,90'});};
R.playa = (c, t) => { // adolescente, con la cometa
  const d = dist(t) * .9; c.fillStyle = lg(c, 0, 0, 0, 1000, [[0, '#0d5f9c'], [.45, '#3fb0dc'], [.85, '#b4ecf2'], [1, '#fff2cf']]); c.fillRect(-300, -300, W + 600, 1500); glow(c, 760, 560, 420, '255,250,220', .8); circ(c, 760, 560, 62, '#fffbe6');
  tile(c, 'nub', 1500, 300, 520, d * .05, q => {for (let i = 0; i < 4; i++) for (const [u, v, r] of [[0, 0, 44], [50, 12, 34], [-48, 14, 32], [14, 20, 38]]) circ(q, 160 + i * 370 + u, 110 + (i % 2) * 90 + v, r, 'rgba(255,255,255,.85)');});
  c.fillStyle = lg(c, 0, 930, 0, 1150, [[0, '#1b7fb4'], [1, '#4fd0d0']]); c.fillRect(-300, 930, W + 600, 230); for (let k = 0; k < 3; k++) tile(c, 'ola' + k, 600, 40, 985 + k * 46, d * (.2 + k * .12) + 60 * Math.sin(t * 1.5 + k), q => {for (let x = 0; x < 600; x += 150) {q.beginPath(); q.arc(x + 75, -30, 82, .5, Math.PI - .5); q.lineWidth = 6 + k * 2; q.strokeStyle = 'rgba(255,255,255,.75)'; q.stroke();}});
  c.fillStyle = lg(c, 0, 1140, 0, H, [[0, '#e8c27c'], [.12, '#f6dc9c'], [.5, '#b98544'], [.85, '#4a2f16'], [1, '#1c1108']]); c.fillRect(-300, 1146, W + 600, H); tile(c, 'arena', 1300, 420, 1190, d, q => {for (let i = 0; i < 60; i++) ell(q, hash(i) * 1270, hash(i, 2) * 400, 14, 4, 'rgba(130,85,35,.35)'); for (const x of [300, 900]) {q.save(); q.translate(x, 60); for (let i = 0; i < 5; i++) {q.rotate(TAU / 5); ell(q, 0, -13, 7, 16, '#f07a5c');} q.restore();}});
  const kx = 770 + 30 * Math.sin(t * 2.4), ky = 520 + 26 * Math.sin(t * 3.1), J = solve(run(fase(t) + .3)); J.aN = solve({hip: J.hip, lean: rad(17), lN: {a: [0, 0, 0]}, lF: {a: [0, 0, 0]}, aN: {a: [140, 158]}, aF: {a: [0, 0]}}).aN;
  const hx = 400 + 1.95 * J.aN[1][0], hy = GY - 14 + 1.95 * J.aN[1][1]; c.beginPath(); c.moveTo(hx, hy); c.quadraticCurveTo((hx + kx) / 2 + 30, (hy + ky) / 2 + 30, kx, ky); c.lineWidth = 3; c.strokeStyle = 'rgba(20,20,40,.7)'; c.stroke();
  c.save(); c.translate(kx, ky); c.rotate(.5 + .15 * Math.sin(t * 4)); poly(c, [[0, -74], [52, 0], [0, 78], [-52, 0]], '#e5482f', 7); poly(c, [[0, -74], [52, 0], [0, 0]], '#ffcf33', 5); poly(c, [[0, 78], [-52, 0], [0, 0]], '#ffcf33', 5); c.restore();
  acompana(c, t, 400, 1.95, {top: '#ffcf33', sleeve: '#fdfdff', legs: '#2f7fd0', shoe: '#fdfdff', hair: '#5b3622', cap: true, hs: 1.1}, {J}); corre(c, t, {polvo: '246,220,156'});
};
R.pasillo = (c, t) => { // graduación
  F.pasillo(c, t); const J = solve(run(fase(t) + .3)); acompana(c, t, 400, 2.0, {top: '#23305e', sleeve: '#2b3a70', legs: '#23305e', shoe: '#fdfdff', hair: '#5b3622', cap: true, hs: 1.05}, {J, reflejo: .15, fig: {over: (k, j) => {const [x, y] = j.hd; k.save(); k.translate(x, y); k.rotate(j.ha); poly(k, [[-30, -20], [30, -20], [26, -36], [-26, -36]], '#1a2348', 4); poly(k, [[-50, -38], [0, -54], [50, -38], [0, -24]], '#23305e', 4.5); line(k, [[0, -40], [-40, -32], [-52, -8 + 5 * Math.sin(t * 18)]], 5, '#ffcf33'); k.restore(); const h = j.aN[1]; line(k, [[h[0] - 16, h[1] + 7], [h[0] + 20, h[1] - 8]], 17, INK); line(k, [[h[0] - 16, h[1] + 7], [h[0] + 20, h[1] - 8]], 10, '#fbf5e8');}}}); corre(c, t, {reflejo: .2, polvo: '220,235,255'});
};
R.facturas = (c, t) => { // cuando todo se le vino encima, ahí seguía
  F.facturas(c, t, {centro: () => {acompana(c, t, 400, 2.05, {...DUENO, top: '#4a4f66', sleeve: '#5b6078'}, {run: {lean: 24, tilt: 14}}); corre(c, t, {polvo: '200,90,70'});}});
};
R.hospital = (c, t) => { // corre junto a la camilla
  F.hospital(c, t); const b = 2.5 * Math.sin(t * 40);
  acompana(c, t, 230, 2.0, {top: '#58c4d6', sleeve: '#6bd0e0', legs: '#4fb4c6', hair: '#3fa3b6', cap: true}, {gy: GY - 34, run: {arm: .2}, fig: {}});
  iluminar(c, {x: 580, gy: GY - 40, S: 1.5, caja: [300, 660, 640, 570]}, q => {q.save(); q.translate(580, GY - 40 + b); q.scale(1.12, 1.12); for (const [a, e] of [[-200, 170], [170, -200]]) line(q, [[a, -300], [e, -30]], 14, INK); for (const [a, e] of [[-200, 170], [170, -200]]) line(q, [[a, -300], [e, -30]], 7, '#cfe0e6'); for (const x of [-200, 170]) {circ(q, x, -18, 18, '#1a2a30', 6); circ(q, x, -18, 6, '#cfe0e6');} q.translate(0, -88); box(q, -250, -250, 480, 46, 12, '#eafffb', 7); box(q, 120, -298, 112, 56, 24, '#ffffff', 6); circ(q, 150, -312, 46, '#fdfdff', 7); q.save(); q.beginPath(); q.arc(150, -312, 43, 0, TAU); q.clip(); q.fillStyle = DUENO.hair; q.beginPath(); q.moveTo(200, -365); q.lineTo(200, -290); q.quadraticCurveTo(170, -320, 158, -365); q.fill(); q.restore(); q.beginPath(); q.moveTo(-246, -210); q.quadraticCurveTo(-240, -300, -190, -286); q.quadraticCurveTo(-60, -330, 96, -306); q.lineTo(108, -210); q.closePath(); q.fillStyle = '#7fd0d8'; q.fill(); q.lineWidth = 7; q.strokeStyle = INK; q.stroke(); limb(q, [[84, -286], [96, -236], [60, -176]], 30, AMAR); circ(q, 58, -170, 17, '#fff', 6); q.restore();});
  corre(c, t, {reflejo: .2, polvo: '220,250,245'});
};
R.escalera = (c, t) => { // le sube las medicinas
  F.escalera(c, t); corre(c, t, {rot: -.4636, proyecta: 0, encima: (k, J, at) => {const [x, y] = at(37, 14); k.save(); k.translate(x, y); k.rotate(.4636 + .2 * Math.sin(TAU * (t - D) / B)); line(k, [[-10, 20], [0, 0], [10, 20]], 4, INK); box(k, -21, 16, 42, 46, 4, '#fbf7ec', 4); k.fillStyle = '#d9372a'; k.fillRect(-4, 26, 8, 26); k.fillRect(-13, 35, 26, 8); k.restore();}});
};
R.caida = (c, t) => { // ya no es joven: tropieza, cae… y se vuelve a levantar
  const t0 = beat(22), arr = beat(23), g = beat(23.5), a = t - t0, d = V * (t < g ? .3 * (1 - Math.exp(-a / .16)) : .3 + Math.pow(Math.max(0, t - g), 1.5) * 1.4), X = 600;
  c.fillStyle = lg(c, 0, 0, 0, 1240, [[0, '#1c0508'], [.35, '#a82418'], [.75, '#f2622c'], [1, '#ffa24a']]); c.fillRect(-300, -300, 1700, 1800); glow(c, X, 900, 700, '255,190,90', .7); circ(c, X, 900, 300, '#ffe9a0'); glow(c, X, 900, 420, '255,240,170', .6);
  tile(c, 'mont', 1500, 300, 1010, d * .1, q => {q.fillStyle = '#7a1c1c'; q.beginPath(); q.moveTo(0, 300); for (let x = 0; x <= 1500; x += 20) q.lineTo(x, 120 + 50 * Math.sin(x / 1500 * TAU * 2 + 1) + 22 * Math.sin(x / 1500 * TAU * 5)); q.lineTo(1500, 300); q.fill();}); tile(c, 'mont2', 1500, 800, 1150, d * .4, q => {q.fillStyle = '#2c080c'; q.beginPath(); q.moveTo(0, 800); for (let x = 0; x <= 1500; x += 20) q.lineTo(x, 50 + 16 * Math.sin(x / 1500 * TAU * 4)); q.lineTo(1500, 800); q.fill();}); c.fillStyle = '#0a0204'; c.fillRect(-300, GY - 2, 1700, 1200);
  const J0 = galope(Math.min(t, t0 + .1), .85), caido = {...ECHADO, hd: [92, -30], ha: .3, dn: [92, -8], df: [80, -8], h: [-46, -46], tn: [-70, -8], tf: [-58, -8]}, k = ss(t0 + .05, t0 + .2, t), l = back(arr - .03, arr + .12, t, 1.2), u = out(g - .02, g + .14, t), medio = {...ECHADO, hd: [86, -58], ha: .1}, m = ss(t0 + .24, t0 + .42, t);
  const J = mezP(mezP(mezP(mezP(J0, caido, k), medio, m), AGACHA, l), galope(t, .85), u);
  for (let i = 0; i < 30; i++) {const e = t < g ? t - (t0 + .15) : t - g; if (e < 0) break; const v = 260 + 620 * hash(i, 1), an = -2.6 + 2.1 * hash(i, 2), r = (4 + 9 * hash(i, 3)) * cl(1 - e * 1.6); if (r > 0) circ(c, 600 + 160 * (hash(i, 4) - .5) + Math.cos(an) * v * e, GY - 6 + Math.sin(an) * v * e + 900 * e * e, r, '#1c0508');}
  actor(c, RX + 60, GY, RS, q => perro(q, J, {}, {t, w: z => 1 - .74 * ss(t0 + .1, t0 + .3, z) + .76 * ss(g, g + .2, z), sil: '#0c0305'}), {sombra: 0});
};
const FIN = beat(26.4);
R.campo = (c, t) => { // el dueño crece a su lado… y se adelanta
  const k = ss(FIN, FIN + .5, t), t0 = beat(24), dv = t < FIN ? dist(t) * .85 : dist(FIN) * .85 + V * .85 * .3 * (1 - Math.exp(-(t - FIN) / .3));
  c.fillStyle = lg(c, 0, 0, 0, 1100, [[0, '#3a1636'], [.4, '#b8506a'], [.75, '#ffa868'], [1, '#ffe39a']]); c.fillRect(-300, -300, W + 600, 1500); glow(c, 760, 860, 560, '255,236,170', .9); circ(c, 760, 860, 88, '#fff6d6');
  tile(c, 'lom1', 1600, 300, 900, dv * .08, q => {q.fillStyle = '#c96a5c'; q.beginPath(); q.moveTo(0, 300); for (let x = 0; x <= 1600; x += 20) q.lineTo(x, 110 + 50 * Math.sin(x / 1600 * TAU * 2) + 20 * Math.sin(x / 1600 * TAU * 5)); q.lineTo(1600, 300); q.fill();});
  tile(c, 'arb', 1700, 420, 760, dv * .28, q => {for (const [x, s] of [[260, 1], [980, .8], [1400, 1.1]]) {box(q, x - 9 * s, 230, 18 * s, 190, 3, '#6a2f38', 0); for (const [u, v, r] of [[0, 150, 84], [-60, 190, 58], [62, 186, 60]]) circ(q, x + u * s, 60 + v, r * s, '#8a4048');}});
  tile(c, 'trigo2', 900, 220, 1030, dv * .55, q => {q.fillStyle = '#d98a3c'; q.fillRect(0, 90, 900, 140); for (let i = 0; i < 150; i++) {const x = i * 6, h = 60 + 40 * hash(i, 2); line(q, [[x, 130], [x + 8, 130 - h]], 4, hash(i) > .5 ? '#eeb050' : '#c87830'); ell(q, x + 9, 128 - h, 4, 12, '#ffd070', .2);}});
  c.fillStyle = lg(c, 0, 1190, 0, H, [[0, '#e8a850'], [.3, '#9a5a2a'], [.75, '#30180e'], [1, '#0e0705']]); c.fillRect(-300, 1196, W + 600, H); tile(c, 'tier', 1100, 200, 1230, dv, q => {for (let i = 0; i < 30; i++) ell(q, hash(i) * 1080, hash(i, 2) * 180, 20, 4, 'rgba(90,40,16,.35)');});
  const e = cl((t - t0) / (FIN - t0)), hs = lerp(1.3, 1, e), S = lerp(1.5, 2.15, e), x = lerp(390, 420, e) + 1000 * inn(FIN - .05, 27.36, t); acompana(c, t, x, S, {...DUENO, hs, gorro: e < .33 ? AMAR : undefined}, {fig: t > FIN - .3 ? {over: movil} : {}, run: {}});
  const cans = {...PIE, hd: [80, -118], ha: .14, cola: 78}; corre(c, t, {polvo: '240,180,100', edad: .7 + .3 * e, J: J => mezP(J, cans, k), o: {lengua: t < FIN + .15}, w: z => 1 - .85 * ss(FIN + .05, FIN + .5, z)});
  for (const y of [0, 1]) tile(c, 'esp' + y, 1000, 300, 1300 + y * 60, dv * (1.25 + y * .3), q => {for (let i = 0; i < 40; i++) {const u = i * 25 + 8 * hash(i, y), h = 60 + 90 * hash(i, 3 + y); line(q, [[u, 300], [u + 12, 300 - h]], 7, y ? '#3a1c10' : '#6a3818'); ell(q, u + 14, 294 - h, 7, 20, y ? '#4a2614' : '#8a4c20', .2);} q.fillStyle = y ? '#3a1c10' : '#6a3818'; q.fillRect(0, 280, 1000, 20);});
};

// ---------- de vuelta en la sala ----------
const E20 = (c, t) => { // ve la foto
  const a = t - 27.33, g = ss(.35, .8, a); sala(c, t, 1.08 + .06 * a, 560, 980, () => {
    const J = mixJ(solve(parado(t, {s: 1, lean: 4, tilt: 10, look: 16, aN: {h: [44, -168], s: -1}, aF: {a: [10, 26]}})), solve(parado(t, {s: 1, lean: -2, tilt: -8, look: -12, aN: {h: [38, -104], s: -1}, aF: {h: [lerp(20, 56, ss(.8, 1.3, a)), lerp(-130, -196, ss(.8, 1.3, a))], s: -1}})), g);
    actor(c, 845, GY, 1.98, q => fig(q, J, DUENO, {t, over: movil}), {flip: 1}); actor(c, 350, GY, 1.75, q => perro(q, resp(ECHADO, t, .8), VIEJO, {t, ojo: parpadeo(t, 1.2)})); actor(c, 590, GY + 18, 1, q => pelota(q, 0, -19, 19, .7), {sombra: .5});
  });
};
const E21 = (c, t) => { // la foto, de cerca
  const a = t - 29.12; c.fillStyle = lg(c, 0, 0, 0, H, [[0, '#120c10'], [.5, '#5a3c38'], [1, '#0e0808']]); c.fillRect(0, 0, W, H); glow(c, 760, 640, 700, '255,206,130', .4);
  c.save(); cam(c, 1 + .07 * ss(0, 2.4, a), 502, 860, 502, 860); iluminar(c, {x: 502, gy: 1200, S: 3, caja: [40, 480, 940, 1440], proyecta: 0}, q => {
    q.save(); q.translate(0, 6 * Math.sin(t * 1.4)); marco(q, 502, 850, 1.62, -.025);
    for (const s of [-1, 1]) {const x = 502 + s * 300, y = 1172; line(q, [[x, y + 40], [x + s * 60, 1980]], 176, INK); line(q, [[x, y + 40], [x + s * 60, 1980]], 152, AMAR); rr(q, x - 66, y - 60, 132, 140, 56); q.fillStyle = '#fdfdff'; q.fill(); q.lineWidth = 12; q.strokeStyle = INK; q.stroke(); line(q, [[x - s * 42, y - 12], [x - s * 62, y - 88]], 58, INK); line(q, [[x - s * 42, y - 12], [x - s * 62, y - 88]], 36, '#fdfdff');} q.restore();
  });
  txt(c, 'Toby y yo', 502, 1050, 1, '#000'); const br = lerp(-500, 1300, ss(.5, 1.5, a)); c.save(); c.beginPath(); c.rect(168, 596, 668, 508); c.clip(); c.globalCompositeOperation = 'screen'; poly(c, [[br, 560], [br + 120, 560], [br - 160, 1140], [br - 280, 1140]], 'rgba(255,255,255,.2)'); c.restore(); c.restore();
};
const E22 = (c, t) => { // se sienta a su lado; Toby apoya la cabeza
  const a = t - 31.55, ap = ss(35.9, 36.5, t), mi = ss(32.3, 32.9, t), ac = ss(33.0, 33.7, t); sala(c, t, 1.16 + .16 * ss(0, 5.5, a), lerp(570, 590, ss(0, 4, a)), lerp(1030, 1062, ss(0, 4, a)), () => {
    const ox = 806, oS = 1.98;
    const Jp = mezP(mezP(ECHADO, {...ECHADO, s: [36, -44], hd: [92, -78], ha: -.12}, mi), {...ECHADO, s: [40, -46], hd: [98, -58], ha: .06}, ap);
    const rz = 4 * Math.sin(t * 2.6), hx = (806 - 412 - (Jp.hd[0] - 15 - rz) * 1.75) / oS, hy = (Jp.hd[1] - 25 - 1.2 * Math.abs(rz) * .2) * 1.75 / oS;
    const J = solve({hip: [0, -21 + hombro(t, 1) * .3], lean: rad(9 + 5 * ac), tilt: rad(10 + 8 * ac), look: rad(16 + 8 * ac), lN: {p: [122, -11], ft: 150}, lF: {p: [112, -13], ft: 150}, aN: {h: [lerp(34, hx, ac), lerp(-30, hy, ac)], s: -1}, aF: {h: [-34, -14], s: -1}});
    actor(c, ox, GY, oS, q => fig(q, J, DUENO, {t}), {flip: 1});
    actor(c, 412, GY, 1.75, q => perro(q, resp(Jp, t, .8), VIEJO, {t, menea: .75 * ss(33.5, 34, t), ojo: ap > .8 ? 0 : parpadeo(t, .2)}), {proyecta: .4});
    // el brazo que lo acaricia pasa por delante
    if (ac > .15) iluminar(c, {x: ox, gy: GY, S: oS, proyecta: 0}, q => {q.translate(ox, GY); q.scale(-oS, oS); limb(q, [J.s0, J.aN[0], J.aN[1]], 20, DUENO.sleeve); circ(q, ...J.aN[1], 11.5, '#fdfdff', 4);});
    actor(c, 560, GY + 62, 1, q => pelota(q, 0, -19, 19, .7), {sombra: .5});
  }, true);
  const M = 'Toby, yo...', let8 = Math.floor(cl((t - 34.3) / .6) * 8), pts = [35.25, 35.65, 36.05].filter(q => t > q).length; globo(c, M, 690, 640, 752, 728, back(34.2, 34.45, t), let8 + pts);
};

// ---------- luces y montaje ----------
const salaL = {frio: '34,14,26', si: .58, suelo: '46,20,18', focos: [foco(930, 740, '255,208,130', 1, {sombra: .85, largo: .3, estira: .9}), foco(140, 700, '120,160,255', .4)], tono: [[-3, 0, 9], [12, 4, -10]], foso: [560, 960, '98,66,66', .66], haz: {p: [900, 760], a: Math.PI * .72, rgb: '255,196,110', abre: 1.2, n: 6, f: .24}};
const solL = (x, y, frio, suelo, foso, haz) => ({frio, si: .5, suelo, focos: [foco(x, y, '255,226,160', 1, {sombra: .9, largo: .48, estira: 1.5, filo: 1.2}), foco(120, 420, '255,150,120', .3)], tono: [[3, -2, 8], [11, 5, -11]], foso, haz});
const nocheE = noche(() => 380), base = require('./lucesbase');
const LUCES = {
  E1: () => salaL, E20: () => salaL, E22: () => salaL,
  E2: t => {const r = t > 5.03 ? Math.exp(-(t - 5.03) * 5) : 0; return {frio: '6,18,56', si: .58, suelo: '6,16,40', focos: [foco(980, 520, '255,214,130', .8, {sombra: .6, largo: .34}), foco(60, 460, '150,196,255', .5 + r)], tono: [[-4, 2, 13], [8, 4, -4]], foso: [560, 1000, '58,76,116', .8]};},
  E3: () => cuartoL(800, 700, '170,200,255', .9, 130, 900, '255,178,92', .6, [560, 1040, '64,70,124', .75]),
  E4: t => {const a = 1 - inn(10.05, 10.5, t); return {...cuartoL(840, 960, '200,226,255', .15 + .9 * a, 100, 600, '255,176,110', .5, [lerp(400, 600, a), 1020, '84,64,80', .72])};},
  E5: () => cuartoL(760, 760, '150,190,255', .95, 80, 700, '110,130,230', .4, [500, 1000, '62,68,122', .78]),
  E6: nocheE, E10: nocheE, E7: nocheE, E8: nocheE, E9: nocheE, nieve: noche(dn),
  E21: () => ({frio: '34,14,20', si: .5, focos: [foco(1000, 300, '255,214,150', .9), foco(20, 700, '120,160,255', .3)], tono: [[-2, 0, 8], [10, 4, -8]], foso: [502, 860, '96,70,64', .6]}),
  encuentra: () => ({frio: '40,24,96', si: .5, suelo: '66,46,120', focos: [foco(1000, 760, '255,206,176', 1, {sombra: .8, largo: .46, estira: 1.4}), foco(100, 420, '150,150,255', .4)], tono: [[0, -2, 12], [10, 3, -4]], foso: [560, 920, '96,76,130', .72]}),
  playa: () => ({...solL(860, 520, '30,70,120', '110,80,50', [560, 920, '120,120,130', .6], {p: [760, 560], a: Math.PI * .7, rgb: '255,250,214', abre: 1.4, n: 8, f: .2}), tono: [[-2, 0, 8], [8, 5, -4]]}),
  campo: () => solL(800, 820, '88,24,52', '112,48,26', [580, 920, '140,84,84', .7], {p: [760, 860], a: Math.PI * .8, rgb: '255,206,130', abre: 2.2, n: 10, f: .3}),
  ...base(d0),
};
const esc = (a, b, f, N = 1, o = {}) => ({a, b, f, N, ...o});
const ESC = [esc(0, 4.13, E1, 4), esc(4.13, 7.7, E2, 5, {sal: [7.45, 7.7]}), esc(7.7, 9.6, E3, 5, {ent: .2}), esc(9.6, 11.1, E4, 8), esc(11.1, 12.36, E5, 5, {sal: [12.24, 12.36]}), esc(12.36, G1, E6, 8, {ent: .12}), esc(G1, G2, E7, 12), esc(G2, G3, E8, 12), esc(G3, G4, E9, 12), esc(G4, 14.57, E10, 6)];
const M = [['nieve', 0, 4], ['encuentra', 4, 6], ['bus', 6, 8], ['lluvia', 8, 10], ['bici', 10, 12], ['playa', 12, 14], ['pasillo', 14, 16], ['facturas', 16, 18], ['hospital', 18, 20], ['escalera', 20, 22], ['caida', 22, 24], ['campo', 24, 28]];
for (const [k, a, b] of M) ESC.push(esc(a ? beat(a) : 14.57, b === 28 ? 27.33 : beat(b), R[k], 16, {golpe: a === 0 ? 1 : .55, k, fija: k === 'caida' ? undefined : uno}));
ESC.push(esc(27.33, 29.12, E20, 4), esc(29.12, 31.55, E21, 4, {golpe: .5}), esc(31.55, 39, E22, 3));
for (const e of ESC) e.luces = LUCES[e.k || e.f.name] || (() => ({focos: [], frio: '10,12,40', si: 0}));
module.exports = {ESC, LUZ};
