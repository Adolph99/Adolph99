// «Papá, me avergüenzas»: las escenas y sus tiempos. B = un pulso; el estribillo estalla en D (pulso 12).
const n = require('./nucleo'), d0 = require('./decorados'), G = require('./gente');
const {W, H, TAU, INK, B, D, beat, cl, lerp, ss, out, inn, back, mod, hash, rad, layer, tile, lg, rg, glow, rr, box, poly, line, circ, ell, txt, shade, solve, mixJ, mix2, run, fase, limb, fig, SECO} = n;
const {GY, LUZ, iluminar, actor, uno, pisadas, lluvia, globo, cam, hombro, parado, cuartoFondo, nieve, golpe, V, dist, cartel, F, foco, dn, noche, cuartoL} = d0;
const {ROSA, papa, hija, TALLA, mochila, bebe, lonchera, cor, corazon, casco, corona, andar} = G;
const S = 2.12, SH = 1.9, cero = () => 0, brisa = z => .16 + .07 * Math.sin(z * 2.3);

// ---------- la escuela ----------
const hojaArbol = (c, x, y, s, cs) => {box(c, x - 15 * s, y, 30 * s, 330 * s, 5, '#5b3a2a', 6); for (const [u, v, r, k] of [[-86, 10, 92, 0], [88, 16, 88, 1], [0, -74, 122, 2], [-46, -112, 74, 3], [54, -96, 66, 2]]) circ(c, x + u * s, y + v * s, r * s, cs[k], 0);};
const escuela = tarde => layer('escuela' + tarde, 1900, H, c => {
  const p = tarde ? {c0: '#3d2a5c', c1: '#e8785f', c2: '#ffd79a', m0: '#8d5a5c', m1: '#c98a6c', v: '#ffdf9a', s0: '#c98f6c', s1: '#54342f', ar: ['#8a5a34', '#a86a38', '#bf7f3f', '#d39a4c']} : {c0: '#2f7fc0', c1: '#8fd0ee', c2: '#fff1cf', m0: '#b8705c', m1: '#dd9a78', v: '#cfeaff', s0: '#d9c3a2', s1: '#5a4a44', ar: ['#3f8f52', '#4fa25c', '#63b568', '#7cc878']};
  c.fillStyle = lg(c, 0, 0, 0, 1000, [[0, p.c0], [.6, p.c1], [1, p.c2]]); c.fillRect(0, 0, 1900, 1240);
  for (let i = 0; i < 6; i++) for (const [u, v, r] of [[0, 0, 44], [52, 12, 32], [-48, 14, 34]]) circ(c, 150 + i * 320 + u, 400 + (i % 2) * 90 + v, r, tarde ? 'rgba(255,190,160,.4)' : 'rgba(255,255,255,.8)');
  // edificio
  box(c, 520, 560, 1240, 680, 6, lg(c, 0, 560, 0, 1240, [[0, p.m0], [1, p.m1]]), 7); c.globalAlpha = .1; for (let y = 590; y < 1230; y += 26) for (let x = 524 + (y / 26 % 2) * 30; x < 1720; x += 60) c.strokeRect(x, y, 60, 26); c.globalAlpha = 1; box(c, 496, 536, 1288, 38, 6, '#fbf0dc', 7);
  for (const x of [580, 740, 1180, 1340, 1500, 1640]) for (const y of [660, 900]) {if (x > 1000 && x < 1100) continue; box(c, x, y, 104, 140, 5, p.v, 7, '#5a3530'); line(c, [[x + 52, y], [x + 52, y + 140]], 6, '#5a3530'); line(c, [[x, y + 66], [x + 104, y + 66]], 6, '#5a3530'); poly(c, [[x + 14, y + 50], [x + 40, y + 10], [x + 52, y + 10], [x + 26, y + 50]], 'rgba(255,255,255,.4)');}
  box(c, 908, 790, 210, 450, 6, '#fbf0dc', 7); box(c, 928, 830, 82, 410, 4, '#3f6f8f', 6); box(c, 1016, 830, 82, 410, 4, '#3f6f8f', 6); circ(c, 998, 1040, 7, '#ffd34d', 3); circ(c, 1028, 1040, 7, '#ffd34d', 3); cartel(c, 792, 614, 442, 84, 'SECUNDARIA', '#2a4f74', '#fff6dc', 52, 7);
  hojaArbol(c, 300, 850, 1.05, p.ar); hojaArbol(c, 1800, 870, 1, p.ar);
  for (let i = 0; i < 20; i++) circ(c, 540 + i * 62, 1212, 40, i > 5 && i < 10 ? 'rgba(0,0,0,0)' : p.ar[i % 3], 0);
  c.fillStyle = lg(c, 0, 1226, 0, H, [[0, p.s0], [.3, mezc(p.s0, p.s1, .6)], [.75, '#1f1514'], [1, '#0b0707']]); c.fillRect(0, 1226, 1900, H); c.fillStyle = 'rgba(60,30,30,.35)'; c.fillRect(0, 1226, 1900, 7); for (let i = 0; i < 9; i++) line(c, [[i * 230 + 90, 1234], [i * 230 - 60, 1420]], 4, 'rgba(60,30,30,.28)'); c.fillStyle = 'rgba(50,26,26,.4)'; c.fillRect(0, 1418, 1900, 14);
});
const mezc = n.mezcla;
const AMIGA = {top: '#ff9a3c', sleeve: '#ffb25e', legs: '#5a6fb0', hair: '#1f1a22', shoe: '#fdfdff', hs: 1.05}, AMIGO = {top: '#2f86d6', sleeve: '#4f9fe8', legs: '#2b2f45', hair: '#7a4a24', cap: true, shoe: '#e5482f', hs: 1.05};
const amigos = (c, t, rie, senala) => {
  const h = (s, k) => 5 * k * Math.abs(Math.sin(t * 13 + s));
  actor(c, 945, GY - 10, 1.8, q => fig(q, solve({...parado(t, {s: 2, lean: 4 - 9 * rie, h: 122 + h(1, rie)}), look: rad(-6 - 12 * rie), aN: {a: [30 + 30 * rie, 110 + 22 * rie]}}), AMIGO, {t}), {flip: 1});
  actor(c, 838, GY - 6, 1.76, q => fig(q, solve({...parado(t, {s: 0, lean: 5 + 5 * rie, h: 122 + h(0, rie)}), look: rad(4), aN: {a: [lerp(10, 80, senala), lerp(30, 92, senala)]}, aF: {a: [20 + 20 * rie, 90 + 50 * rie]}}), AMIGA, {t}), {flip: 1});
};
const jaja = (c, t, k) => {if (k <= 0) return; for (const [x, y, s, r] of [[866, 622, 66, -.16], [778, 560, 50, .1], [925, 535, 46, .14]]) {c.save(); c.translate(x, y + 5 * Math.sin(t * 24 + x)); c.rotate(r); c.scale(k, k); c.font = `900 ${s}px "Inter Display"`; c.textAlign = 'center'; c.lineJoin = 'round'; c.lineWidth = 11; c.strokeStyle = INK; c.strokeText('JA', 0, 0); c.fillStyle = '#ffe07a'; c.fillText('JA', 0, 0); c.restore();}};

const E1 = (c, t) => { // llega corriendo con la lonchera olvidada; ella se muere de vergüenza
  const ll = ss(0, .95, t), x = lerp(120, 352, ll), par = ss(.85, 1.05, t), qt = ss(2.0, 2.36, t), gir = t > 1.0, z = lerp(1.0, 1.1, ss(0, 4.7, t)), dic = ss(2.36, 2.6, t) * (1 - ss(4.2, 4.6, t));
  c.save(); cam(c, z, lerp(540, 550, ll), 1000, 540, 960); c.drawImage(escuela(0), -420, 0); amigos(c, t, ss(1.2, 1.4, t), ss(1.3, 1.5, t) * (1 - ss(3.6, 4, t)));
  const JP0 = solve({...andar(t, 2.3, 1, {lean: 12, tilt: -6}), aN: {a: [150 + 16 * Math.sin(t * 15), 172 + 20 * Math.sin(t * 15)]}}), JP1 = solve({...parado(t, {lean: 9, tilt: -2, h: 122}), aN: {h: mix2([64, -196], [38, -120], ss(2.3, 2.7, t)), s: -1}, aF: {a: [10, 40]}}), JP = mixJ(JP0, JP1, par);
  const JH = solve({...parado(t, {s: 1, lean: lerp(5, 13, dic) , tilt: 4 * dic}), aN: t < 2 ? {a: [16, 60]} : {h: mix2([70, -178], [10, -96], qt), s: -1}, aF: dic > 0 ? {a: [lerp(10, 58, dic) + 6 * Math.sin(t * 9) * dic, lerp(30, 100, dic) + 9 * Math.sin(t * 9) * dic]} : {a: [8, 30]}});
  actor(c, 662, GY, SH, q => hija(q, JH, 15, t, {w: z2 => .15 + .7 * Math.exp(-Math.pow((z2 - 1.12) / .16, 2)), over: (k, j) => {if (t >= 2.1) lonchera(k, j.aN[1][0], j.aN[1][1] + 2, .1);}}), {flip: gir});
  actor(c, x, GY, S, q => papa(q, JP, 1, t, {parche: 1, over: (k, j) => {if (t < 2.1) {lonchera(k, j.aN[1][0], j.aN[1][1] + (par < .5 ? -44 : 2), .12 * Math.sin(t * 15)); circ(k, ...j.aN[1], 11.5, '#fdfdff', 4);}}}));
  jaja(c, t, back(1.3, 1.5, t) * (1 - ss(2.2, 2.36, t))); c.restore();
  globo(c, 'Papá, me avergüenzas.', 560, 545, 672, 655, back(2.36, 2.6, t) * (1 - ss(4.6, 4.7, t)));
};
const codo = J => mix2(J.s0, J.aN[0], .9);
const E2 = (c, t) => { // baja la cabeza; la mirada se queda en el corazón del codo
  const a = t - 8 * B, cae = ss(.1, .9, a), zz = ss(1.0, 2.33, a), z = lerp(1.62, 7.5, zz * zz * zz * .55 + zz * .45 * zz), J = solve({...parado(t, {lean: 9 + 7 * cae, tilt: 2 + 20 * cae, h: 122 - 3 * cae}), aN: {h: mix2([44, -128], [22, -92], cae), s: -1}, aF: {a: [4, 26]}}), e = codo(J), ex = 352 + S * e[0], ey = GY + S * e[1], k = ss(.7, 1.9, a);
  c.save(); cam(c, z, lerp(400, ex, k), lerp(900, ey, k), 502, 880); c.drawImage(escuela(0), -420, 0);
  if (z < 4) actor(c, 700 + 60 * ss(.3, 1.4, a), GY, SH, q => hija(q, solve(andar(a, 1.3, ss(.2, .4, a) * (1 - ss(1.2, 1.5, a)))), 15, t, {w: z2 => .15 + .5 * Math.exp(-Math.pow((z2 - 8 * B - .1) / .2, 2))}));
  actor(c, 352, GY, S, q => papa(q, J, 1, t, {parche: 1})); c.restore();
  glow(c, 502, 880, 900, '255,214,190', .75 * ss(1.9, 2.36, a));
};

// ---------- el recuerdo: su cabeza no se mueve de sitio; se mueve la vida ----------
const HX = 420, edad = t => cl((t - D) / (24 * B));
/** El papá, con la edad que toca en ese momento. */
const heroe = (c, t, J, o = {}) => {if (!SECO.on && LUZ.aire) glow(c, HX + 60, GY - 280, 520, LUZ.aire[0], LUZ.aire[1]); actor(c, o.x ?? HX, GY, S, q => papa(q, J, edad(t), t, o), {reflejo: o.reflejo, flip: o.flip, proyecta: o.proyecta, sombra: o.sombra});};
const corre = (t, o = {}) => {const v = edad(t); return solve(run(fase(t), {lean: 16 + 3 * v, tilt: -5 + 8 * v, ...o}));};
const enPant = p => [HX + S * p[0], GY + S * p[1]];
const R = {}, arriba = (c, col) => {c.fillStyle = col; c.fillRect(-300, -300, 1700, 303);}; // el decorado baja un poco al clavar la cabeza
R.hospital = (c, t) => { // ¡es niña!
  F.hospital(c, t); pisadas(c, t, HX, GY + 6, S * .7, '220,250,245', V, D); const J = corre(t, {aN: {a: [128 + 5 * Math.sin(t * 9), 158]}}); heroe(c, t, J, {reflejo: .2});
  if (SECO.on) return; const [x, y] = enPant(J.aN[1]), bx = x + 26 + 10 * Math.sin(t * 7), by = y - 205; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 30, y - 60, bx, by + 96); c.lineWidth = 4; c.strokeStyle = '#fff'; c.stroke(); poly(c, [[bx - 12, by + 104], [bx + 12, by + 104], [bx, by + 88]], ROSA, 5); c.beginPath(); c.ellipse(bx, by, 88, 98, .1 * Math.sin(t * 7), 0, TAU); c.fillStyle = rg(c, bx + 26, by - 34, 130, [[0, '#ffc4dc'], [.5, '#ff7fb0'], [1, '#e0528a']]); c.fill(); c.lineWidth = 7; c.strokeStyle = INK; c.stroke(); ell(c, bx + 34, by - 46, 13, 22, 'rgba(255,255,255,.75)', .5); txt(c, '¡ES', bx, by - 20, 38, '#fff', {w: 900}); txt(c, 'NIÑA!', bx, by + 20, 42, '#fff', {w: 900});
};
R.noche = (c, t) => { // las tres, las cuatro, las cinco de la mañana…
  const a = t - beat(2), v = Math.sin(TAU * (t - D) / (2 * B)); arriba(c, '#070a1c'); c.drawImage(cuartoFondo(), -170, 0, 1420, H); 
  c.save(); c.translate(250, 560); circ(c, 0, 0, 84, '#f7f2e4', 9); for (let i = 0; i < 12; i++) line(c, [[68 * Math.cos(i * TAU / 12), 68 * Math.sin(i * TAU / 12)], [74 * Math.cos(i * TAU / 12), 74 * Math.sin(i * TAU / 12)]], 5, INK); const h = 2.2 + 2.9 * a / (2 * B); line(c, [[0, 0], [38 * Math.sin(h * TAU / 12), -38 * Math.cos(h * TAU / 12)]], 10, INK); line(c, [[0, 0], [58 * Math.sin(h * TAU), -58 * Math.cos(h * TAU)]], 6, '#e0405a'); circ(c, 0, 0, 7, INK); c.restore();
  iluminar(c, {x: 800, gy: GY, S: 1.2, caja: [610, 930, 380, 340]}, q => {box(q, 640, 1010, 310, 190, 10, 'rgba(0,0,0,0)', 9); for (let i = 0; i < 8; i++) line(q, [[664 + i * 37.5, 1016], [664 + i * 37.5, 1196]], 12, INK); for (let i = 0; i < 8; i++) line(q, [[664 + i * 37.5, 1016], [664 + i * 37.5, 1196]], 6, '#f3e6d0'); box(q, 646, 1130, 298, 40, 10, '#ffd1e2', 6); box(q, 626, 998, 338, 26, 12, '#f3e6d0', 7); for (const x of [640, 930]) box(q, x, 1000, 22, 258, 8, '#f3e6d0', 7);});
  const m = Math.max(0, Math.sin(TAU * (t - D) / B)), J = solve({hip: [16 * v, -122 + 7 * m], lean: rad(3 - 5 * v), tilt: rad(20 + 4 * v), lN: {p: [30, -9]}, lF: {p: [-28, -9]}, aN: {h: [62 + 12 * v, -138 + 9 * m], s: -1}, aF: {h: [74 + 12 * v, -128 + 9 * m], s: -1}});
  heroe(c, t, J, {L: {top: '#e8ecf6', sleeve: '#fbfcff', legs: '#6f86c4', shoe: '#ff9cc4'}, pre: (k, j) => bebe(k, j.hip[0] + 48, j.aN[1][1] - 13, -.32 + .08 * v, 1 - ss(.75, 1.05, a), t)});
};
R.obra = (c, t) => { // doble turno
  const d = dist(t) * .85; c.fillStyle = lg(c, 0, 0, 0, 1150, [[0, '#7a2f1c'], [.4, '#e8803a'], [.8, '#ffd27a'], [1, '#fff0c4']]); c.fillRect(-300, -300, W + 600, 1600); glow(c, 760, 640, 520, '255,246,200', .9); circ(c, 760, 640, 70, '#fffbe2');
  tile(c, 'grua', 1700, 900, 330, d * .15, q => {for (const [x, h] of [[300, 0], [1150, 90]]) {line(q, [[x, 900], [x, 160 + h]], 16, '#8a4a2c'); for (let i = 0; i < 9; i++) line(q, [[x - 10, 200 + h + i * 76], [x + 10, 240 + h + i * 76]], 5, '#8a4a2c'); line(q, [[x - 130, 190 + h], [x + 420, 190 + h]], 14, '#8a4a2c'); line(q, [[x, 110 + h], [x + 400, 188 + h]], 5, '#8a4a2c'); line(q, [[x + 330, 190 + h], [x + 330, 360 + h]], 4, '#8a4a2c'); box(q, x + 290, 360 + h, 80, 40, 4, '#8a4a2c', 0);}});
  tile(c, 'andamio', 1300, 860, 400, d * .5, q => {for (let i = 0; i < 4; i++) {const x = 60 + i * 320; box(q, x, 120 + 90 * (i % 2), 250, 740, 4, lg(q, x, 0, x + 250, 0, [[0, '#b5643e'], [1, '#d98a55']]), 6); for (let y = 0; y < 3; y++) box(q, x + 60, 250 + y * 190, 130, 110, 4, '#6b3524', 6);} for (const y of [330, 560]) line(q, [[0, y], [1300, y]], 16, '#6a4a34'); for (let i = 0; i < 9; i++) line(q, [[i * 150, 180], [i * 150, 860]], 8, '#8d9aa8');});
  c.fillStyle = lg(c, 0, 1190, 0, H, [[0, '#d39a5c'], [.3, '#8a5630'], [.75, '#2c180c'], [1, '#100804']]); c.fillRect(-300, 1196, W + 600, H); tile(c, 'grava', 1100, 260, 1220, d, q => {for (let i = 0; i < 46; i++) ell(q, hash(i) * 1080, hash(i, 2) * 240, 8 + 14 * hash(i, 3), 5, 'rgba(80,40,18,.4)');});
  pisadas(c, t, HX, GY + 6, S * .9, '240,206,150', V, D); heroe(c, t, corre(t, {lean: 22, aF: {a: [168, 236]}}), {gorra: k => casco(k, '#ffc928'), mid: (k, j) => {k.save(); k.translate(j.sh[0] - 22, j.sh[1] - 26); k.rotate(-.16); rr(k, -74, -30, 122, 52, 18); k.fillStyle = '#d8cdb8'; k.fill(); k.lineWidth = 5; k.strokeStyle = INK; k.stroke(); txt(k, 'CEMENTO', -26, -3, 17, '#7a4a34', {w: 900}); k.restore();}});
  for (let i = 0; i < 4; i++) {const k = mod(t * 2.4 + i / 4, 1); ell(c, 430 - 150 * k, 730 + 40 * i - 60 * k + 120 * k * k, 7, 11, `rgba(190,230,255,${1 - k})`, 1);}
};
const cuartoRosa = () => layer('rosa', 1500, H, c => {
  c.fillStyle = lg(c, 0, 300, 0, 1235, [[0, '#7a3f7c'], [.6, '#e58ab8'], [1, '#ffc3d6']]); c.fillRect(0, 0, 1500, 1236); c.globalAlpha = .3; for (let y = 380; y < 1180; y += 96) for (let x = 40 + (y / 96 % 2) * 60; x < 1500; x += 120) {c.save(); c.translate(x, y); cor(c, 10, '#fff'); c.restore();} c.globalAlpha = 1;
  for (let i = 0; i <= 15; i++) {const x = i * 100, y = 470 + 46 * Math.sin(Math.PI * (i % 5) / 5); if (i) line(c, [[x - 100, 470 + 46 * Math.sin(Math.PI * ((i - 1) % 5) / 5)], [x, y]], 4, '#fff'); poly(c, [[x + 14, y], [x + 86, y], [x + 50, y + 62]], ['#ffd23f', '#6fd0e8', '#ff6a9c', '#9be07a'][i % 4], 5);}
  box(c, 1090, 900, 300, 24, 6, '#fff', 6); for (const [x, k] of [[1130, '#6fd0e8'], [1210, '#ffd23f'], [1300, '#9be07a']]) {circ(c, x, 850, 40, k, 6); circ(c, x - 26, 816, 15, k, 5); circ(c, x + 26, 816, 15, k, 5);}
  box(c, 60, 960, 210, 276, 12, '#fff3fa', 7); for (const y of [1040, 1130]) {line(c, [[66, y], [264, y]], 5, '#e7a9c8'); circ(c, 165, y + 40, 8, '#ff7fb0', 3);}
  c.fillStyle = lg(c, 0, 1236, 0, H, [[0, '#d98cae'], [.3, '#8a4a70'], [.8, '#2a1226'], [1, '#10060e']]); c.fillRect(0, 1236, 1500, H); c.fillStyle = '#fff'; c.fillRect(0, 1222, 1500, 14); ell(c, 750, 1300, 460, 46, '#fff0f6'); ell(c, 750, 1300, 410, 36, '#ff9cc4');
});
R.tutu = (c, t) => { // bailarina, con corona y todo
  const p = (t - D) / B, s = Math.abs(Math.sin(Math.PI * p)), g = Math.floor(p + .02) % 2, br = 40 * s; arriba(c, '#7a3f7c'); c.drawImage(cuartoRosa(), -250, 0);
  const pose = (h, k) => solve({hip: [0, -122 - h], lean: rad(3), tilt: rad(5), lN: {a: [8 + 30 * s * k, -30 - 60 * s * k, 60]}, lF: {p: [-6, -9 - h]}, aN: {a: [134 - 12 * s, 192 - 10 * s]}, aF: {a: [226 + 12 * s, 168 + 10 * s]}});
  actor(c, 742, GY + 4 - br * 1.2, TALLA(4), q => hija(q, pose(0, 1), 4, t, {tul: 1, w: z => .4 + .3 * Math.sin(z * 11), front: (k, j) => G.enCabeza(k, j, e => corona(e, 1.25))}), {flip: !g, sombra: .3});
  heroe(c, t, pose(br / S, 1), {flip: g, gorra: k => corona(k, 1), pre: G.falda('#ffc2dc', 1, 1)});
  for (let i = 0; i < 12; i++) {const k = mod(t * .9 + hash(i), 1), x = 130 + 800 * hash(i, 2), y = 1180 - 640 * k; c.save(); c.translate(x, y); c.rotate(t * 3 + i); poly(c, [[0, -13], [4, -4], [13, 0], [4, 4], [0, 13], [-4, 4], [-13, 0], [-4, -4]], `rgba(255,240,170,${Math.sin(Math.PI * k)})`); c.restore();}
};
R.lluvia = (c, t) => { // su chaqueta es para ella
  F.lluvia(c, t); const m = Math.sin(TAU * fase(t)), J = corre(t, {lean: 14, aN: {a: [97 + 3 * m, 101]}, aF: {a: [92 + 3 * m, 95]}}); pisadas(c, t, HX, GY + 6, S * .9, '190,220,240', V, D);
  const nx = 690, TS = TALLA(5); actor(c, nx, GY + 4, TS, q => hija(q, solve(run(fase(t) + .3, {lean: 12})), 5, t, {w: () => .75, L: {shoe: '#ffcf33'}, mid: (k, j) => mochila(k, j, '#6fd0e8')}), {reflejo: .2});
  heroe(c, t, J, {reflejo: .2, L: {top: '#dfe6f2', sleeve: '#f7faff'}}); if (SECO.on) return;
  const [hx, hy] = enPant(J.aN[1]), col = G.PAPA(edad(t)).top, o = k => 9 * Math.sin(t * 13 + k); iluminar(c, {x: hx + 60, gy: hy + 100, S: 1, caja: [hx - 130, hy - 90, 420, 300], proyecta: 0}, q => {q.beginPath(); q.moveTo(hx - 92, hy + 34 + o(0)); q.quadraticCurveTo(hx - 40, hy - 34, hx + 60, hy - 40); q.quadraticCurveTo(hx + 190, hy - 34, hx + 232, hy + 62 + o(1)); q.quadraticCurveTo(hx + 206, hy + 50, hx + 186, hy + 66 + o(2)); q.quadraticCurveTo(hx + 80, hy + 4, hx - 18, hy + 26 + o(3)); q.quadraticCurveTo(hx - 60, hy + 26, hx - 92, hy + 34 + o(0)); q.fillStyle = lg(q, 0, hy - 40, 0, hy + 60, [[0, shade(col, .12)], [1, shade(col, -.2)]]); q.fill(); q.lineWidth = 8; q.lineJoin = 'round'; q.strokeStyle = INK; q.stroke(); line(q, [[hx + 176, hy + 40], [hx + 214, hy + 128 + o(4)]], 38, INK); line(q, [[hx + 176, hy + 40], [hx + 214, hy + 128 + o(4)]], 25, shade(col, .08)); circ(q, hx, hy, 22, '#fdfdff', 7);});
  lluvia(c, t, 180, -700, 2000, 62, '#cfe2f4', 3.8); for (let i = 0; i < 7; i++) {const k = mod(t * 4 + i / 7, 1); circ(c, hx - 70 + i * 48, hy - 40 - 26 * Math.sin(Math.PI * k), 4.5 * (1 - k), '#e4f2ff');}
};
/** Bici rosa con la niña; gira r (se tambalea) alrededor del punto de apoyo. */
const bici = (c, x, gy, k, t, d, r, o = {}) => {iluminar(c, {x, gy, S: .85, caja: [x - 260, gy - 620, 540, 650], proyecta: o.proyecta}, q => {q.save(); q.translate(x, gy); q.rotate(r); q.scale(k, k); const pd = d / 60, sil = o.sil; for (const u of [-48, 48]) {circ(q, u, -26, 26, null, 9, sil); if (!sil) circ(q, u, -26, 26, null, 4, '#e8e4dc'); for (let i = 0; i < 6; i++) line(q, [[u, -26], [u + 24 * Math.cos(pd + i * TAU / 6), -26 + 24 * Math.sin(pd + i * TAU / 6)]], 2, sil || '#4a4a58');}
  for (const [w, z] of [[13, sil || INK], [6.5, sil || '#ff5d92']]) {line(q, [[-48, -26], [-8, -26], [36, -62], [-18, -62], [-48, -26]], w, z); line(q, [[-8, -26], [-20, -74]], w, z); line(q, [[48, -26], [34, -84], [22, -88]], w, z);} if (!sil) box(q, 36, -84, 34, 24, 5, '#ffe39a', 4.5);
  if (!o.sola) {const pa = pd * .5, bb = [-8, -26], e = p => [(p[0] + 18) / .52, (p[1] + 84) / .52], P1 = [bb[0] + 14 * Math.cos(pa), bb[1] + 14 * Math.sin(pa) - 9], P2 = [bb[0] - 14 * Math.cos(pa), bb[1] - 14 * Math.sin(pa) - 9]; q.translate(-18, -84); q.scale(.52, .52); hija(q, solve({hip: [0, 4], lean: rad(18), lN: {p: e(P1)}, lF: {p: e(P2)}, aN: {h: e([26, -88]), s: -1}, aF: {h: e([30, -88]), s: -1}}), 6, t, {w: o.w || uno, front: (a, j) => G.enCabeza(a, j, b => {b.save(); b.scale(1.3, 1.3); casco(b, '#6fd0e8'); b.restore();})});} q.restore();});};
R.bici = (c, t) => { // «no te suelto»
  F.bici(c, t); const a = t - beat(10), w = ss(.45, 1.15, a), bx = 700 + 12 * Math.sin(a * 6), r = (.02 + .1 * w) * Math.sin(a * 15); pisadas(c, t, HX, GY + 6, S * .8, '250,214,150', V, D);
  const J = corre(t, {lean: 24, aN: {h: [98, -132], s: -1}}); heroe(c, t, J, {}); bici(c, bx, GY - 2, 2.05, t, dist(t) * .8, r);
};
R.caida = (c, t) => { // se cae… y él llega antes que el suelo
  const a = t - beat(12), g = beat(13) - beat(12), e = t - beat(13), X = 560, d = V * .5 * .45 * (1 - Math.exp(-a / .45));
  c.fillStyle = lg(c, 0, 0, 0, 1240, [[0, '#1c0508'], [.35, '#a82418'], [.75, '#f2622c'], [1, '#ffa24a']]); c.fillRect(-300, -300, 1700, 1800); glow(c, X, 900, 700, '255,190,90', .7); circ(c, X, 900, 300, '#ffe9a0'); glow(c, X, 900, 420, '255,240,170', .6);
  tile(c, 'mont', 1500, 300, 1010, d * .1, q => {q.fillStyle = '#7a1c1c'; q.beginPath(); q.moveTo(0, 300); for (let x = 0; x <= 1500; x += 20) q.lineTo(x, 120 + 50 * Math.sin(x / 1500 * TAU * 2 + 1) + 22 * Math.sin(x / 1500 * TAU * 5)); q.lineTo(1500, 300); q.fill();}); c.fillStyle = '#0a0204'; c.fillRect(-300, GY - 2, 1700, 1200);
  const vu = ss(0, g, a), l = ss(0, .1, e), J0 = solve({hip: [-30, -112 + 26 * vu], lean: rad(lerp(40, 80, vu)), tilt: rad(-34), lN: {a: [-30 - 30 * vu, -56 - 26 * vu, 10]}, lF: {a: [-10 - 60 * vu, -80 - 10 * vu, 10]}, aN: {a: [92, 96]}, aF: {a: [104, 100]}}), J1 = solve({hip: [-34, -24], lean: rad(76), tilt: rad(-40), lN: {a: [-74, -84, 0]}, lF: {a: [-62, -98, 0]}, aN: {a: [86, 96]}, aF: {a: [104, 92]}}), x = lerp(150, 322, out(0, g, a));
  bici(c, 735 + 100 * a, GY - 2 - 46 * ss(0, g, a), 2.05, t, 0, .3 + .85 * ss(0, g, a), {sola: 1, proyecta: 0});
  const nx = lerp(712, 640, vu), ny = lerp(GY - 300, GY - 96, vu * vu) - 40 * Math.sin(Math.PI * cl(e / .3)), rr0 = lerp(.35, -.12, vu);
  actor(c, nx, ny, TALLA(6), q => hija(q, solve({hip: [0, 0], lean: rad(8), lN: {a: [70, 10, 90]}, lF: {a: [40, -20, 60]}, aN: {a: [lerp(120, 60, l), lerp(150, 20, l)]}, aF: {a: [lerp(110, 30, l), lerp(165, 10, l)]}}), 6, t, {w: uno}), {rot: rr0, sombra: 0, proyecta: 0});
  actor(c, x, GY, S, q => papa(q, mixJ(J0, J1, l), .4, t, {}), {sombra: 0, proyecta: 0});
  if (e > 0) {const s0 = [x + S * J1.aN[0][0], GY + S * J1.aN[0][1]]; for (let i = 0; i < 26; i++) {const v = 220 + 560 * hash(i, 1), an = -2.8 + 2.4 * hash(i, 2), q = (4 + 9 * hash(i, 3)) * cl(1 - e * 1.5); if (q > 0) circ(c, 520 + 220 * (hash(i, 4) - .5) + Math.cos(an) * v * e, GY - 6 + Math.sin(an) * v * e + 900 * e * e, q, '#1c0508');}
    for (let i = 0; i < 6; i++) {c.save(); c.translate(s0[0] + (hash(i, 6) - .5) * 460 * e, s0[1] - (170 + 260 * hash(i, 7)) * e + 330 * e * e); c.rotate(i + e * 9); poly(c, [[-15, -8], [12, -11], [16, 6], [-9, 11]], '#2bb07c', 5); c.restore();} golpe(c, s0[0], s0[1], e, 34, 120); const k = back(0, .14, e) * (1 - ss(.45, .56, e)); if (k > 0) {c.save(); c.translate(400, 930); c.rotate(-.12); c.scale(k, k); c.font = '900 86px "Inter Display"'; c.textAlign = 'center'; c.lineJoin = 'round'; c.lineWidth = 20; c.strokeStyle = INK; c.strokeText('¡RAS!', 0, 0); c.fillStyle = '#fff3cf'; c.fillText('¡RAS!', 0, 0); c.restore();}}
};
const curvaCor = u => {const P = u < .5 ? [[0, 15], [-27, -4], [-15, -23], [0, -9]] : [[0, -9], [15, -23], [27, -4], [0, 15]], k = u < .5 ? u * 2 : u * 2 - 1, q = 1 - k, f = i => q * q * q * P[0][i] + 3 * q * q * k * P[1][i] + 3 * q * k * k * P[2][i] + k * k * k * P[3][i]; return [f(0), f(1)];};
R.costura = (c, t) => { // ella le remienda el codo con lo que mejor le sale: un corazón
  const a = t - beat(14), N = 14, pu = cl(a / (1.72 * B)) * N, i = Math.floor(pu), f = pu - i, fin = a - 1.72 * B, cx = 502, cy = 850, K = 8.2, v = edad(t), col = G.PAPA(v).sleeve;
  c.fillStyle = lg(c, 0, 0, 0, H, [[0, '#2a1410'], [.5, '#a8623a'], [1, '#160a08']]); c.fillRect(-300, -300, W + 600, H + 600); glow(c, 860, 420, 760, '255,220,150', .8);
  c.save(); cam(c, 1 + .05 * a, cx, cy, cx, cy); iluminar(c, {x: cx, gy: cy + 330, S: 3, caja: [0, 0, 1080, 1560], proyecta: 0}, q => {
    for (const [w, k] of [[372, INK], [338, shade(col, -.14)]]) line(q, [[-200, 1150], [430, 860], [1300, 1010]], w, k); line(q, [[-200, 1120], [430, 830], [1300, 976]], 210, col); for (const [x, y, r] of [[250, 830, -.9], [690, 770, 1.1], [330, 1010, -.7]]) line(q, [[x, y], [x + 60 * Math.cos(r), y + 60 * Math.sin(r)]], 8, shade(col, -.3));
    q.save(); q.translate(cx, cy); q.rotate(-.1); for (let j = 0; j < 9; j++) line(q, [[-150 + j * 36, 120 + 14 * (j % 2)], [-166 + j * 40, 158 + 20 * hash(j)]], 6, shade(col, -.36)); q.shadowColor = 'rgba(0,0,0,.35)'; q.shadowBlur = 18; q.shadowOffsetY = 10; const b = 1 + .09 * Math.exp(-Math.max(0, fin) * 9) * (fin > 0 ? 1 : 0); q.scale(b, b); cor(q, K * 16, '#ff3f5e'); q.shadowColor = 'transparent'; cor(q, K * 16, '#ff3f5e', 12); for (let j = 0; j < Math.min(N, i); j++) {const p = curvaCor(j / N), z = curvaCor((j + .55) / N); line(q, [[p[0] * K * .8, p[1] * K * .8 - 6], [z[0] * K * .8, z[1] * K * .8 - 6]], 10, '#fff');} q.restore();
    const pt = curvaCor(cl(pu / N)), px = cx + pt[0] * K * .8, py = cy - 6 + pt[1] * K * .8, sb = (fin > 0 ? 150 * ss(0, .16, fin) : 0) + 46 * Math.sin(Math.PI * f), hx = px + 110 + sb * .7, hy = py - 74 - sb; c2(q, px, py, hx, hy);
    line(q, [[hx - 78, hy + 54], [hx - 6, hy + 4]], 11, INK); line(q, [[hx - 78, hy + 54], [hx - 6, hy + 4]], 5, '#eef3fa'); line(q, [[hx + 60, hy - 30], [hx + 620, hy - 330]], 138, INK); line(q, [[hx + 60, hy - 30], [hx + 620, hy - 330]], 112, ROSA); circ(q, hx + 26, hy - 8, 60, '#fdfdff', 12); line(q, [[hx - 22, hy + 2], [hx + 8, hy + 14]], 38, INK); line(q, [[hx - 22, hy + 2], [hx + 8, hy + 14]], 18, '#fdfdff'); 
  }); if (fin > 0) golpe(c, cx, cy, fin, 180, 330); c.restore();
};
const c2 = (q, x, y, hx, hy) => {q.beginPath(); q.moveTo(x, y); q.quadraticCurveTo(x - 30, y - 120, hx - 6, hy + 4); q.lineWidth = 4; q.strokeStyle = '#fff'; q.stroke();};
/** La niña a caballito, dormida contra su espalda y tapada. */
const aCuestas = (c, J, t) => {const a = Math.atan2(J.sh[0] - J.hip[0], J.hip[1] - J.sh[1]), b = 3 * Math.sin(TAU * 2 * fase(t)); c.save(); c.translate(...J.sh); c.rotate(a); limb(c, [[-30, 74], [10, 86], [0, 122]], 16, '#fdfdff'); line(c, [[0, 124], [11, 127]], 21, INK); line(c, [[0, 124], [11, 127]], 13, '#e5486f'); limb(c, [[-32, 26 + b], [-34, 72]], 36, '#6fa8e8'); c.restore();
  fig(c, {hip: [-999, 0], sh: [-999, 0], s0: [-999, 0], hd: [J.sh[0] - 46, J.sh[1] - 2 + b], ha: a + .3, lN: [[-999, 0], [-999, 9], 1], lF: [[-999, 0], [-999, 9], 1], aN: [[-999, 0], [-999, 9]], aF: [[-999, 0], [-999, 9]]}, {...G.NENA(8), len: 92, hs: .92}, {t, w: () => .85});
  c.save(); c.translate(...J.sh); c.rotate(a); limb(c, [[-24, 30 + b], [2, 24], [19, 34]], 14, '#6fa8e8'); circ(c, 21, 36, 8, '#fdfdff', 3.6); c.restore();};
R.nieve = (c, t) => { // la noche de la fiebre
  nieve(c, dist(t) + 380, t, {ext: () => tile(c, 'urg', 1500, 520, 700, dist(t) * .5 + 60, q => {box(q, 700, 60, 470, 460, 8, lg(q, 0, 60, 0, 520, [[0, '#24406f'], [1, '#3a5f96']]), 7); for (const x of [750, 1010]) box(q, x, 250, 110, 90, 5, '#ffe9a8', 6); box(q, 890, 330, 100, 190, 5, '#ffe9a8', 6); glow(q, 935, 150, 190, '255,90,90', .6, 'source-over'); box(q, 790, 110, 290, 84, 10, '#e0342e', 7); txt(q, 'URGENCIAS', 935, 154, 44, '#fff', {w: 900});})});
  pisadas(c, t, HX, GY + 6, S * .8, '245,249,255', V, D); const J = corre(t, {lean: 24, tilt: -14, aN: {a: [-4, 96]}, aF: {a: [6, 104]}}); heroe(c, t, J, {parche: 1, pre: (k, j) => aCuestas(k, j, t)}); lluvia(c, t, 200, -1650, 520, 62, '#e6eeff', 4.4);
};
R.facturas = (c, t) => { // las cuentas… y él, más rápido
  F.facturas(c, t, {centro: () => {pisadas(c, t, HX, GY + 6, S * .9, '200,90,70', V, D); heroe(c, t, corre(t, {lean: 20, tilt: 4, aN: {h: [78, -124], s: -1}, aF: {h: [96, -118], s: -1}}), {parche: 1, mid: (k, j) => {const [x, y] = [j.sh[0] + 26, j.sh[1] + 74]; box(k, x, y - 62, 76, 62, 5, '#c98f52', 5); box(k, x + 8, y - 112, 58, 50, 5, '#dba869', 5); line(k, [[x + 38, y - 60], [x + 38, y - 40]], 10, '#f3dcae'); line(k, [[x + 37, y - 110], [x + 37, y - 94]], 8, '#fbe9c4');}});}});
};
const auditorio = () => layer('teatro', 1500, H, c => {
  c.fillStyle = '#12060f'; c.fillRect(0, 0, 1500, H); box(c, 200, 360, 1100, 620, 6, lg(c, 0, 360, 0, 980, [[0, '#2a1240'], [1, '#7a3a8c']]), 0); for (let i = 0; i < 22; i++) {const x = i < 11 ? 100 + i * 22 : 1180 + (i - 11) * 22; c.fillStyle = lg(c, x, 0, x + 24, 0, [[0, '#5c0f1c'], [.5, '#d0303c'], [1, '#6a1220']]); c.fillRect(x, 340, 25, 640);} c.fillStyle = '#b8242f'; c.beginPath(); c.moveTo(90, 330); c.lineTo(1430, 330); c.lineTo(1430, 400); for (let i = 0; i < 9; i++) c.quadraticCurveTo(1430 - (i + .5) * 149, 480, 1430 - (i + 1) * 149, 400); c.fill(); box(c, 60, 972, 1400, 60, 4, lg(c, 0, 972, 0, 1032, [[0, '#d99a5c'], [1, '#7a4422']]), 7); c.fillStyle = lg(c, 0, 1030, 0, H, [[0, '#3a1828'], [.3, '#22101c'], [1, '#080308']]); c.fillRect(0, 1034, 1500, H);
});
R.teatro = (c, t) => { // el único de pie, gritando que es su hija
  const p = (t - D) / B, s = Math.abs(Math.sin(Math.PI * p)), br = 34 * s; arriba(c, '#12060f'); c.drawImage(auditorio(), -210, 0); c.save(); c.globalCompositeOperation = 'screen'; poly(c, [[700, 330], [800, 330], [930, 985], [630, 985]], lg(c, 0, 330, 0, 985, [[0, 'rgba(255,240,190,.55)'], [1, 'rgba(255,240,190,.16)']])); c.restore(); ell(c, 780, 990, 150, 16, 'rgba(255,240,190,.55)');
  actor(c, 780, 986 - 12 * s, 1.36, q => hija(q, solve({hip: [0, -124], lean: rad(-4), tilt: rad(-6), lN: {a: [70 * s, -20 - 60 * (1 - s), 60]}, lF: {p: [0, -9], ft: 40}, aN: {a: [150, 190]}, aF: {a: [-120, -150]}}), 11, t, {tul: 1, w: z => .55 + .3 * Math.sin(z * 9)}), {sombra: .3, proyecta: 0});
  const cab = (x, y, r, i) => {circ(c, x, y, r, '#1d0d1a', 0); rr(c, x - r * 1.35, y + r * .8, r * 2.7, 260, 40); c.fillStyle = '#1d0d1a'; c.fill(); c.beginPath(); c.arc(x, y, r - 2, -1.4, .4); c.lineWidth = 5; c.strokeStyle = 'rgba(255,190,140,.55)'; c.stroke();}; for (const [i, x] of [70, 210, 660, 800, 940].entries()) cab(x, 1118 + 3 * Math.sin(t * 5 + i), 44, i);
  const J = solve({hip: [0, -122 - br / S], lean: rad(-3), tilt: rad(-4), lN: {p: [18, -9 - br / S]}, lF: {p: [-18, -9 - br / S]}, aN: {a: [148, 176]}, aF: {a: [206, 184]}}); heroe(c, t, J, {parche: 1, behind: (k, j) => {k.save(); k.translate((j.aN[1][0] + j.aF[1][0]) / 2, j.aN[1][1] - 46); k.rotate(.05 * Math.sin(t * 11)); box(k, -96, -46, 192, 84, 6, '#fff8e6', 5); txt(k, '¡ESA ES', 0, -24, 28, '#e0304f', {w: 900}); txt(k, 'MI HIJA!', 0, 6, 30, '#e0304f', {w: 900}); k.restore();}});
  for (const [i, x] of [140, 330, 560, 740, 900].entries()) cab(x, 1262 + 4 * Math.sin(t * 4 + i * 2), 58, i); for (let i = 0; i < 3; i++) {const k = mod(t * 2.1 + i * .37, 1); if (k < .1) glow(c, [170, 640, 890][i], 1090, 220, '230,240,255', 1 - k * 10);}
};
R.hoy = (c, t) => { // esta mañana: se le quedó la lonchera
  const d = dist(t) * .62; arriba(c, '#2f7fc0'); tile(c, 'escuelaT', 1900, H, 0, d + 1080, q => q.drawImage(escuela(0), 0, 0)); if (!SECO.on) {c.fillStyle = lg(c, 0, 1240, 0, H, [[0, '#c9ae8c'], [.3, '#7a5f52'], [.75, '#1f1514'], [1, '#0b0707']]); c.fillRect(-300, 1236, W + 600, H); tile(c, 'losa', 900, 200, 1240, dist(t), q => {for (let i = 0; i < 5; i++) line(q, [[i * 180 + 120, 0], [i * 180, 170]], 5, 'rgba(60,30,30,.35)');});}
  pisadas(c, t, HX, GY + 6, S * .8, '240,220,190', V, D); heroe(c, t, corre(t, {lean: 23, tilt: 6, aN: {a: [66 + 9 * Math.sin(TAU * fase(t)), 118]}}), {parche: 1, over: (k, j) => {lonchera(k, j.aN[1][0], j.aN[1][1] + 2, .35 * Math.sin(TAU * fase(t) * 1)); circ(k, ...j.aN[1], 11.5, '#fdfdff', 4);}});
  for (let i = 0; i < 3; i++) {const k = mod(t * 1.7 + i / 3, 1); circ(c, 590 + 90 * k, 800 - 26 * k, 8 + 22 * k, `rgba(255,255,255,${.55 * (1 - k)})`);} for (let i = 0; i < 4; i++) {const k = mod(t * 2.2 + i / 4, 1); ell(c, 440 - 160 * k, 740 + 34 * i - 50 * k + 120 * k * k, 7, 11, `rgba(120,190,240,${1 - k})`, 1);}
};

// ---------- de vuelta ----------
const Z = 36 * B, IR = t => 505 - 34 * (t - Z);  // por dónde va él, alejándose
const pasoP = t => andar(t - Z, .85, .62, {lean: 12, tilt: 17, aN: {a: [6 + 7 * Math.sin((t - Z) * .85 * TAU), 20 + 6 * Math.sin((t - Z) * .85 * TAU)]}});
const E3 = (c, t) => { // el corazón se aleja en su codo; ella lo ve por fin
  const a = t - Z, k = ss(.15, 1.9, a), J = solve(pasoP(t)), e = codo(J), x = IR(t), z = lerp(5.2, 1.06, 1 - Math.pow(1 - k, 2.2)); c.save(); cam(c, z, lerp(x - S * e[0], 530, k), lerp(GY + S * e[1], 990, k), lerp(502, 540, k), lerp(860, 960, k)); c.drawImage(escuela(1), -420, 0);
  if (z < 3) {actor(c, 945, GY - 10, 1.8, q => fig(q, solve(parado(t, {s: 2, lean: 3})), AMIGO, {t})); const m = ss(1.2, 1.8, a); actor(c, 775, GY, SH, q => hija(q, solve({...parado(t, {s: 1, lean: 5 + 4 * m, tilt: 10 - 8 * m}), aN: {h: mix2([42, -112], [34, -134], m), s: -1}, aF: {h: [40, -120], s: -1}}), 15, t, {w: brisa, over: (q2, j) => {lonchera(q2, j.aN[1][0] + 4, j.aN[1][1] - 12, .06);}}), {flip: 1});}
  actor(c, x, GY, S, q => papa(q, J, 1, t, {parche: 1}), {flip: 1}); c.restore(); glow(c, 502, 860, 900, '255,220,196', .8 * (1 - ss(0, .4, a)));
};
const T4 = 40 * B, LL = 25.35; // ella corre; lo alcanza en LL
const E4 = (c, t) => {
  const a = t - T4, k = ss(.12, LL - T4, t - T4), x0 = IR(T4) - 90, ph = ss(LL - .02, LL + .3, t), px = x0 - 30 * a * (1 - ph), hx = lerp(x0 + 510, px + 142, Math.pow(k, 1.15)), junto = ss(LL - .15, LL + .25, t), mira = ss(LL + .1, LL + .55, t), apoya = ss(LL + .75, LL + 1.25, t), z = lerp(1.12, 1.5, ss(LL - .4, LL + 1.6, t));
  c.save(); cam(c, z, lerp((px + hx) / 2 - 10, px + 60, junto), lerp(1000, 940, junto), 502, 930); c.drawImage(escuela(1), -620, 0);
  const an = solve(pasoP(t)), par = solve({...parado(t, {lean: 12 - 9 * mira, tilt: 17 - 20 * mira, h: 122}), look: rad(8 - 30 * mira + 14 * apoya), aN: {h: [lerp(10, 18, junto), -112], s: -1}, aF: {a: [4, 24]}}), JP = mixJ(an, par, ph), cd = codo(JP);
  // su mano busca el corazón del codo
  const fr = run((t - T4) / .5, {lean: 20}), mano = [((hx - px) + S * cd[0]) / SH, S * cd[1] / SH], quieta = {...parado(t, {s: 1, lean: 6 + 4 * apoya, tilt: 9 * apoya, h: 122}), aN: {h: mano, s: -1}, aF: {a: [2, 26]}}, JH = mixJ(solve(fr), solve(quieta), junto);
  actor(c, hx, GY, SH, q => hija(q, JH, 15, t, {w: z2 => lerp(1, .16, ss(LL - .05, LL + .5, z2)) * ss(T4 + .02, T4 + .25, z2) + .1, mid: (k2, j) => lonchera(k2, j.aF[1][0], j.aF[1][1] + 2, .1)}), {flip: 1});
  actor(c, px, GY, S, q => papa(q, JP, 1, t, {parche: 1}), {flip: 1});
  // la mano de ella asoma por delante del brazo de él, justo bajo el corazón
  if (junto > .5) {const X = px - S * cd[0], Y = GY + S * cd[1] + 38; iluminar(c, {x: px, gy: GY, S, proyecta: 0}, q => {q.save(); q.beginPath(); q.rect(X - 34, Y - 60, 400, 120); q.clip(); line(q, [[X + 74, Y - 14], [X + 2, Y]], 46, INK); line(q, [[X + 74, Y - 14], [X + 2, Y]], 33, '#9d78ea'); q.restore(); circ(q, X - 8, Y + 1, 22, '#fdfdff', 7);});}
  if (junto < 1) pisadas(c, t, hx, GY, 1, '255,220,170', 200, T4 + .1);
  for (let i = 0; i < 3; i++) {const u = t - LL - .3 - i * .28; if (u > 0) corazon(c, px + 62 + 22 * Math.sin(u * 4 + i * 2), 690 - u * 90, 16 + 5 * i, cl(u * 5) * cl(1.7 - u * 1.3));} c.restore();
};

// ---------- luces y montaje ----------
const {FAROL, LUNA} = d0, nocheE = noche(dn), base = require('./lucesbase');
const solL = (x, y, frio, suelo, foso, haz, o = {}) => ({frio, si: .46, suelo, focos: [foco(x, y, o.rgb || '255,240,196', 1, {sombra: .8, largo: .42, estira: 1.4, filo: 1.1}), foco(120, 420, o.rgb2 || '170,210,255', .3)], tono: o.tono || [[-1, 0, 7], [9, 5, -8]], foso, haz, aire: o.aire});
const dia = solL(880, 420, '60,50,96', '96,64,60', [540, 940, '132,118,124', .62], {p: [900, 420], a: Math.PI * .72, rgb: '255,244,206', abre: 1.1, n: 7, f: .16});
const tarde = solL(150, 640, '70,24,72', '86,34,40', [540, 940, '128,84,92', .7], {p: [130, 640], a: Math.PI * .16, rgb: '255,190,120', abre: 1.5, n: 9, f: .3}, {rgb: '255,206,130', rgb2: '255,150,130', tono: [[3, -2, 9], [12, 4, -11]]});
const LUCES = {
  E1: () => dia, E2: () => dia, hoy: () => dia, E3: () => tarde, E4: () => tarde,
  noche: () => cuartoL(860, 700, '170,200,255', .9, 130, 900, '255,178,92', .5, [540, 980, '64,70,124', .72]),
  obra: () => solL(820, 560, '104,34,20', '104,48,20', [560, 900, '150,96,66', .7], {p: [760, 640], a: Math.PI * .76, rgb: '255,226,150', abre: 1.8, n: 9, f: .28}, {rgb2: '255,140,90', aire: ['255,220,150', .16]}),
  tutu: () => solL(840, 420, '96,24,92', '120,40,90', [540, 920, '140,84,124', .66], null, {rgb: '255,232,214', rgb2: '255,150,220'}),
  caida: () => ({frio: '70,6,30', si: .62, focos: [foco(620, 700, '255,214,130', 1, {filo: 1.3}), foco(100, 560, '255,120,60', .4)], tono: [[4, -3, 6], [10, 3, -10]], foso: [600, 860, '128,60,58', .7], haz: {p: [560, 900], a: -Math.PI / 2, rgb: '255,190,100', abre: 2.9, n: 10, f: .1}}),
  costura: () => ({frio: '60,18,20', si: .5, focos: [foco(980, 300, '255,226,160', .9), foco(40, 700, '255,130,90', .3)], tono: [[2, -1, 6], [10, 4, -8]], foso: [502, 860, '110,72,60', .66]}),
  nieve: nocheE, teatro: () => ({frio: '40,8,56', si: .56, suelo: '20,6,26', focos: [foco(860, 480, '255,226,170', .95, {sombra: .4, largo: .3}), foco(80, 620, '200,110,255', .4)], tono: [[0, -2, 10], [10, 3, -4]], foso: [600, 820, '92,56,100', .78], haz: {p: [750, 300], a: Math.PI / 2, rgb: '255,236,180', abre: .7, n: 5, f: .24}}),
  ...base(d0),
};
const esc = (a, b, f, N = 1, o = {}) => ({a, b, f, N, ...o});
const ESC = [esc(0, 8 * B, E1, 6), esc(8 * B, D, E2, 8)];
['hospital', 'noche', 'obra', 'tutu', 'lluvia', 'bici', 'caida', 'costura', 'nieve', 'facturas', 'teatro', 'hoy'].forEach((k, i) => ESC.push(esc(beat(2 * i), beat(2 * i + 2), R[k], 14, {golpe: i ? .55 : 1, k, fija: k === 'caida' || k === 'costura' ? undefined : uno})));
ESC.push(esc(Z, T4, E3, 5, {golpe: .5}), esc(T4, 40, E4, 7));
for (const e of ESC) e.luces = LUCES[e.k || e.f.name] || (() => ({focos: [], frio: '10,12,40', si: 0}));
module.exports = {ESC, LUZ};
