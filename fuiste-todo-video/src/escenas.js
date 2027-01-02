// «Fuiste todo»: ella colecciona experiencias en su álbum; para él, ella es la única foto. Tiempos pegados al piano: una frase = 4,8 s.
const {GlobalFonts} = require('@napi-rs/canvas'); GlobalFonts.registerFromPath(__dirname + '/../fuentes/Caveat-700.woff2', 'Caveat');
const n = require('./nucleo'), E = require('./escena'), L = require('./lugares'), R = require('./reparto');
const {createCanvas, W, H, TAU, INK, cl, lerp, ss, out, back, mod, hash, rad, shade, mezcla, lg, rg, glow, rr, box, poly, line, circ, ell, txt, solve} = n;
const {nuevo} = require('./luz'), {LUZ, actor, foco} = E, {GY} = L, {ella, el, recto, caminar, sentado, detras, mezclaP, SE, SL} = R;
const PU = k => .17 + 4.8 * k, CLIC = k => PU(k) + 3.31;
const vista = (z, fx, fy, sx = 505, sy = 930) => ({z, fx, fy, X: x => sx + (x - fx) * z, Y: y => sy + (y - fy) * z, on(c, f) {c.save(); c.translate(sx, sy); c.scale(z, z); c.translate(-fx, -fy); f(c); c.restore();}, actor(c, x, y, S, f, o = {}) {actor(c, this.X(x), this.Y(y), S * z, f, {caja: [-200, -400, 400, 424], ...o});}});
const ver = (a, t0, t1) => back(t0, t0 + .28, a, 1.5) * (1 - ss(t1 - .16, t1, a));
/** Globo de diálogo. (x, y) = centro; (px, py) = de dónde sale. */
const globo = (c, s, x, y, px, py, k) => {if (k <= 0) return; const ls = s.split('\n'), T = 52; c.save(); c.translate(px, py); c.scale(k, k); c.translate(-px, -py); c.globalAlpha = cl(k * 1.5); c.font = `600 ${T}px "Inter Display"`; const w = Math.max(...ls.map(l => c.measureText(l).width)) + 76, h = ls.length * 64 + 46, bx = cl(px, x - w / 2 + 56, x + w / 2 - 56); c.shadowColor = 'rgba(0,0,0,.45)'; c.shadowBlur = 28; c.shadowOffsetY = 9; rr(c, x - w / 2, y - h / 2, w, h, 26); c.fillStyle = '#0c0c13'; c.fill(); c.shadowColor = 'transparent'; c.lineWidth = 3; c.strokeStyle = 'rgba(255,250,240,.78)'; c.stroke(); for (const q of [3, 0]) {c.beginPath(); c.moveTo(bx - 19, y + h / 2 - q); c.lineTo(px, py); c.lineTo(bx + 19, y + h / 2 - q); if (q) {c.fillStyle = '#0c0c13'; c.fill();} else c.stroke();} ls.forEach((l, i) => txt(c, l, x, y + (i - (ls.length - 1) / 2) * 64 + 2, T, '#fdfaf3')); c.restore();};

// ---------- fotos instantáneas ----------
/** (x, y) = centro; w = ancho del papel; f = lienzo de origen; q = [x, y, lado] del recorte. */
const papel = (c, x, y, w, r, f, q, nota, o = {}) => {const h = w * 1.2, m = w * .058, l = w - 2 * m; c.save(); c.translate(x, y); c.rotate(r); c.shadowColor = `rgba(6,2,16,${o.som ?? .55})`; c.shadowBlur = w * .07; c.shadowOffsetY = w * .03; rr(c, -w / 2, -h / 2, w, h, w * .014); c.fillStyle = '#fbf5e8'; c.fill(); c.shadowColor = 'transparent'; c.lineWidth = Math.max(2, w * .009); c.strokeStyle = INK; c.stroke(); c.save(); c.beginPath(); c.rect(-l / 2, -h / 2 + m, l, l); c.clip(); c.imageSmoothingQuality = 'high'; if (typeof f === 'function') {c.translate(-l / 2, -h / 2 + m); c.scale(l / 200, l / 200); f(c);} else c.drawImage(f, q[0] - q[2] / 2, q[1] - q[2] / 2, q[2], q[2], -l / 2, -h / 2 + m, l, l); c.restore(); c.fillStyle = 'rgba(255,214,150,.1)'; c.fillRect(-l / 2, -h / 2 + m, l, l); c.lineWidth = Math.max(1, w * .005); c.strokeStyle = 'rgba(17,17,27,.55)'; c.strokeRect(-l / 2, -h / 2 + m, l, l); if (nota) txt(c, nota, 0, h / 2 - (h - l - m) / 2 - w * .004, w * (o.T || .125), '#2b2746', {f: 'Caveat', w: 700}); if (o.pinza) {box(c, -w * .05, -h / 2 - w * .09, w * .1, w * .2, 3, '#d9a566', 3);} c.restore();};
const fotos = new Map();
/** Escena k detenida en el segundo t: la misma imagen sirve para el clic, la cuerda de la casa, el álbum y el árbol. */
const retrata = (k, f, t) => {if (!fotos.has(k)) {const C = createCanvas(W, H), c = C.getContext('2d'), g = {...LUZ}; LUZ.aire = LUZ.suelo = null; Object.assign(LUZ, luces(k, t)); nuevo(); c.fillStyle = '#000'; c.fillRect(0, 0, W, H); f(c, t); Object.assign(LUZ, g); nuevo(); fotos.set(k, C);} return fotos.get(k);};
/** Recuerdo: la escena se mueve hasta el clic de la cámara y se queda en una foto con su número. */
const recuerdo = (k, f, clic, q, nota, r) => (c, t) => {if (t < clic) return f(c, t); const C = retrata(k, f, clic), a = t - clic, e = out(0, .75, a), w = lerp(1180, 720, e) + 14 * a, l = w * .884; c.drawImage(C, 0, 0); c.fillStyle = `rgba(10,6,22,${.8 * ss(0, .4, a)})`; c.fillRect(-20, -20, W + 40, H + 40); papel(c, 502, 850, w, r * e, C, q, nota); c.fillStyle = `rgba(255,252,240,${Math.exp(-a * 7)})`; c.fillRect(-20, -20, W + 40, H + 40);};

// ---------- el andén ----------
const X0 = 760 - L.PX, XE = 330;
const anden = (c, V, t, x0, ab, dentro, vag) => {V.on(c, q => {q.drawImage(L.nocheT(), -210, 0); L.tren(q, x0, ab, null, vag);}); if (dentro) dentro(); V.on(c, q => {q.drawImage(L.andenT(), -210, 0); L.bruma(q, t);});};
const caja = (ab, t, r = 0) => (k, j) => R.estuche(k, j.aN[1][0] - 3, j.aN[1][1] - 9, r, .98, ab, t);
const S = {};
S.inicio = (c, t) => { // ella: «No me esperes»; él, con el anillo a la espalda
  const u = ss(1.75, 3.1, t), z = lerp(lerp(1.02, 1.1, ss(0, 1.9, t)), 2.75, u) + .1 * ss(3.1, 5, t), V = vista(z, lerp(502, 262, u), lerp(930, 1000, u), 505, lerp(930, 850, u)), cierra = ss(4.02, 4.16, t), tem = 1.1 * Math.sin(t * 31) * u * (1 - cierra);
  anden(c, V, t, X0, 1);
  V.actor(c, 838, GY, SE, q => R.maleta(q, 0, -93), {caja: [-70, -110, 140, 124]});
  V.actor(c, 672, GY, SE, q => ella(q, solve(recto({lean: 1, tilt: 7 + 2 * Math.sin(t * 2.2), aN: {h: [22, -148]}, aF: {h: [28, -142]}})), 'abrigo', t, {cam: 'cuello', w: .2 + .08 * Math.sin(t * 1.4)}), {flip: 1});
  V.actor(c, XE, GY, SL, q => el(q, solve(detras({lean: 1.5, tilt: 3 + 9 * ss(.9, 1.7, t), dx: tem, dy: tem * .6})), 'sueter', t, {over: caja(1 - cierra, t, -.1)}));
  L.hojas(c, t, 9, ['#e8943a', '#c9612c', '#f0b84a'], 1, 360); globo(c, 'No me esperes.', 540, 560, V.X(640), V.Y(690), ver(t, .25, 1.95));
};
const XP = XE + 212; // donde ella se acerca
S.adios = (c, t) => {
  const a = t - PU(6), cerca = ss(1.1, 2.9, a), va = ss(1.4, 2.5, a), toca = ss(2.35, 3, a) * (1 - ss(7.3, 7.9, a)), z = lerp(1.02, 1.42, cerca) + .05 * ss(4.8, 9.6, a), V = vista(z, lerp(502, 436, cerca), lerp(930, 800, cerca), 505, lerp(930, 965, cerca)), x = lerp(672, XP, va), baja = ss(.35, .95, a), triste = ss(5.6, 7.4, a);
  anden(c, V, t, X0, 1);
  V.actor(c, 838, GY, SE, q => R.maleta(q, 0, -93), {caja: [-70, -110, 140, 124]});
  const quieta = recto({lean: 2, tilt: 5, aN: {a: [6, 20]}, aF: {a: [0, 12]}}), foto = recto({lean: 3, tilt: 2, aN: {h: [44, -258]}, aF: {h: [50, -240]}}), caricia = recto({lean: 5, tilt: 3 - 9 * toca, aN: {h: [80, -281 + 3 * Math.sin(t * 2.4)]}, aF: {a: [0, 14]}});
  let J = a < 1 ? mezclaP(foto, quieta, baja) : a < 2.5 ? mezclaP(solve2(quieta), caminar(-(672 - x) / 210, 1 * Math.sin(Math.PI * cl(va))), ss(0, .2, va) * (1 - ss(.8, 1, va))) : solve(quieta); if (toca > 0) J = mezclaP(quieta, caricia, toca);
  const ellaA = () => V.actor(c, x, GY, SE, q => ella(q, J, 'abrigo', t, {cam: a < .62 ? 'ojo' : 'cuello', w: .22 + .1 * Math.sin(t * 1.4)}), {flip: 1}); if (toca <= .02) ellaA();
  V.actor(c, XE, GY, SL, q => el(q, solve(detras({lean: 1.5 + 2 * toca, tilt: 6 + 11 * triste - 4 * toca * (1 - triste)})), 'sueter', t, {over: caja(0, t, -.1)})); if (toca > .02) ellaA();
  L.hojas(c, t, 10, ['#e8943a', '#c9612c', '#f0b84a'], 1, 360);
  globo(c, 'Fuiste una experiencia\nmaravillosa.', 500, 590, V.X(XP - 22), V.Y(700), ver(a, 4.85, 7.9)); globo(c, 'Para ti, sí…', 420, 610, V.X(XE + 30), V.Y(690), ver(a, 8.15, 9.58));
};
const solve2 = P => P;
const VT = a => a < 2 ? 0 : 640 * Math.pow(a - 2, 2.55); // cuánto ha avanzado el tren
S.todo = (c, t) => {
  const a = t - PU(8), ab = 1 - ss(.15, .95, a), mv = VT(a), u = ss(2.5, 4.7, a), z = lerp(1, 1.55, u), V = vista(z, lerp(502, 400, u), lerp(930, 985, u)), vi = ss(2.2, 3, a) * (1 - ss(4.2, 5, a)), x0 = X0 + mv;
  anden(c, V, t, x0, ab, null, [-1, 2]);
  // ella, dentro: se queda mirando por el cristal hasta que las puertas se cierran
  if (760 + mv < 1300) {c.save(); c.beginPath(); const px = x0 + L.PX, hx = 134 * ab; for (const s of [-1, 1]) c.roundRect(V.X(px + (s < 0 ? -110 - 128 * ab : 25 + 128 * ab)), V.Y(474), 85 * z, 350 * z, 14); if (ab > 0) c.rect(V.X(px - hx), V.Y(418), 2 * hx * z, 802 * z); c.clip(); V.actor(c, px - 18, 1216, SE, q => ella(q, solve(recto({tilt: 9, aN: {h: [36, -176]}, aF: {a: [2, 10]}})), 'abrigo', t, {cam: 'cuello', w: .1}), {flip: 1, proyecta: 0, sombra: 0}); c.restore(); V.on(c, q => {q.drawImage(L.andenT(), 0, L.YS, L.AN, 200, -210, L.YS, L.AN, 200);});}
  const saca = ss(3.2, 3.9, a), abre = ss(4.05, 4.3, a), J = mezclaP(detras({lean: 1, tilt: 12 - 16 * ss(.3, .9, a) + 10 * ss(2.9, 3.4, a)}), recto({lean: 2, tilt: 17, aN: {h: [44, -166]}, aF: {h: [36, -156]}}), saca);
  V.actor(c, XE, GY, SL, q => el(q, J, 'sueter', t, {v: vi, over: caja(abre, t, 0)}));
  L.hojas(c, t * (1 + .25 * vi), 16, ['#e8943a', '#c9612c', '#f0b84a'], 1 + 1.6 * vi, 360);
  globo(c, 'Y tú fuiste todo\npara mí.', 420, 560, V.X(XE + 34), V.Y(690), ver(a, .55, 3.1));
};

// ---------- los recuerdos ----------
S.campo = (c, t) => {
  const a = t - PU(1), z = lerp(1.03, 1.1, ss(0, 3.3, a)), V = vista(z, 502, 930), sube = back(1.05, 1.5, a, 2.4), sus = ss(1.42, 1.58, a) * (1 - ss(2.1, 2.45, a)), da = ss(2.1, 2.6, a), baja = ss(1.5, 1.75, a) * (1 - ss(2.85, 3.15, a));
  V.on(c, q => {q.drawImage(L.campoT(), -210 - 14 * Math.sin(t * .3), 0); q.drawImage(L.filaT(1, 400), -300 + 5 * Math.sin(t * 1.1), 430);});
  V.actor(c, 290 - 26 * sus, GY, SE, q => ella(q, mezclaP(recto({lean: 5 - 12 * sus, tilt: 2, aN: {h: [44, -258]}, aF: {h: [50, -240]}}), recto({lean: 1 - 8 * sus, tilt: -5, aN: {h: [52, -196]}, aF: {h: [54, -186]}}), baja), 'vestido', t, {cam: 'ojo', w: .34 + .16 * Math.sin(t * 1.7)}));
  if (a > 1) {c.save(); c.beginPath(); c.rect(-50, -50, W + 100, V.Y(1235) + 50); c.clip(); V.actor(c, 700, GY + 470 * (1 - sube), SL, q => el(q, mezclaP(recto({lean: -7 * sus, tilt: -4, aN: {h: [lerp(40, 62, sus), lerp(-170, -268, sus)]}, aF: {h: [lerp(-20, 46, sus), lerp(-150, -284, sus)]}}), recto({lean: 5, tilt: 4, aN: {h: [88, -205]}, aF: {a: [0, 12]}}), da), 'peto', t, {sombrero: 1, pre: () => 0, over: (k, j) => {if (da > .05) {line(k, [[j.aN[1][0], j.aN[1][1] + 26], [j.aN[1][0] + 5, j.aN[1][1] - 34]], 11, INK); line(k, [[j.aN[1][0], j.aN[1][1] + 26], [j.aN[1][0] + 5, j.aN[1][1] - 34]], 5, '#4f8f3c'); R.girasol(k, j.aN[1][0] + 7, j.aN[1][1] - 48, .2, .85 * da, t); circ(k, ...j.aN[1], 11.5, R.PIEL, 4);}}}), {flip: 1, sombra: 0, proyecta: 0}); c.restore();}
  V.on(c, q => {q.drawImage(L.filaT(2, 440), -260 + 7 * Math.sin(t * 1.3 + 1), 770); if (a > 1 && a < 2) for (let i = 0; i < 14; i++) {const g = -Math.PI * hash(i, 5), r = 340 * (a - 1) * (.5 + hash(i, 6)); ell(q, 700 + Math.cos(g) * r, 1120 + Math.sin(g) * r * 1.2 + 420 * (a - 1) ** 2, 11, 5, '#ffc928', i + a * 6);}});
};
const cabina = (c, V, t, gente) => {V.on(c, q => {for (const x of [236, 770]) {line(q, [[x, 640], [x, 1110]], 20, INK); line(q, [[x, 640], [x, 1110]], 10, '#e8dcc6');} line(q, [[503, 430], [503, 560]], 22, INK); line(q, [[503, 430], [503, 560]], 11, '#8a78c8'); for (let i = 0; i < 8; i++) {const A = 190 + i * 78.5, b = A + 78.5; q.beginPath(); q.moveTo(503 + (A - 503) * .1, 556); q.quadraticCurveTo(503 + (A - 503) * .85, 580, A, 664); q.quadraticCurveTo((A + b) / 2, 690, b, 664); q.quadraticCurveTo(503 + (b - 503) * .85, 580, 503 + (b - 503) * .1, 556); q.closePath(); q.fillStyle = i % 2 ? '#fff0d8' : '#e2533f'; q.fill(); q.lineWidth = 6; q.lineJoin = 'round'; q.strokeStyle = INK; q.stroke();} for (let i = 0; i < 8; i++) {const x = 229 + i * 78.5; circ(q, x, 690, 8, '#ffe9a0', 3); glow(q, x, 690, 60, '255,220,140', .5 + .3 * Math.sin(t * 5 + i));}}); gente(); V.on(c, q => {q.beginPath(); q.moveTo(206, 1096); q.lineTo(800, 1096); q.bezierCurveTo(800, 1300, 690, 1352, 503, 1352); q.bezierCurveTo(316, 1352, 206, 1300, 206, 1096); q.closePath(); q.fillStyle = lg(q, 206, 0, 800, 0, [[0, '#2c7f86'], [.5, '#3fb0a8'], [1, '#256a74']]); q.fill(); q.lineWidth = 8; q.strokeStyle = INK; q.stroke(); q.save(); q.clip(); q.fillStyle = '#f2b632'; q.fillRect(190, 1180, 640, 26); q.fillStyle = 'rgba(20,10,50,.3)'; q.fillRect(190, 1270, 640, 100); q.restore(); box(q, 190, 1078, 626, 32, 15, '#f4ecd8', 7); for (let i = 0; i < 5; i++) {const x = 300 + i * 102; circ(q, x, 1237, 15, '#fff3dc', 5);}});};
S.noria = (c, t) => {
  const a = t - PU(2), V = vista(1.02 + .05 * ss(0, 3.3, a), 502, 950, 505, 930), g = .02 * Math.sin(t * 1.5), mira = 1 - ss(2.15, 2.6, a), man = ss(1.35, 2.15, a);
  c.drawImage(L.feriaT(), -210, lerp(-560, -330, a / 4.8)); L.rueda(c, 1560, 1640, 1330, -a * .07, t);
  for (const [t0, x, y, col] of [[.1, 300, 520, '255,190,110'], [.62, 760, 420, '140,220,255'], [1.25, 480, 330, '255,130,160'], [1.9, 220, 400, '170,255,190'], [2.45, 720, 480, '255,210,120'], [2.75, 420, 420, '200,160,255']]) L.fuego(c, x, y, a - t0, col);
  c.save(); c.translate(503, 430); c.rotate(g); c.translate(-503, -430); const su = {sombra: 0, proyecta: 0};
  cabina(c, V, t, () => {V.actor(c, 690, 1330, SE, q => ella(q, solve(sentado(SE, 165, {lean: -3, tilt: lerp(6, -20, mira) + 2 * Math.sin(t * 3), aN: {h: [lerp(70, 72, man), -128]}, aF: {h: [lerp(46, 64, mira), lerp(-140, -262 + 5 * Math.sin(t * 5), mira)]}})), 'feria', t, {cam: 'cuello', w: .25 + .1 * Math.sin(t * 2)}), {...su, flip: 1}); V.actor(c, 330, 1330, SL, q => el(q, solve(sentado(SL, 160, {lean: 3, tilt: 3, aN: {h: [lerp(56, 96, man), -125]}, aF: {h: [44, -124]}})), 'cazadora', t, {v: .2}), su);}); c.restore();
};
S.lluvia = (c, t) => {
  const a = t - PU(3), pa = ss(1.55, 2.15, a), d = a < 1.85 ? a * 250 - 60 * Math.pow(Math.max(0, a - 1.25), 2) * 3.4 : 1.85 * 250 - 73, V = vista(1.02 + .1 * ss(1.4, 3.3, a), lerp(502, 480, pa), lerp(930, 900, pa)), f = d / 232, and = 1 - ss(1.5, 1.85, a), gira = a > 1.95, car = ss(2.1, 2.6, a), xe = 655;
  c.save(); {const k = V.z; c.translate(505, 930); c.scale(k, k); c.translate(-V.fx, -V.fy); L.calle(c, 300 + d); c.restore();}
  const Jel = mezclaP(recto({lean: 2, tilt: 2 - 6 * car, aN: {h: [80, -214]}, aF: {a: [2, 10]}}), {...caminar(f + .25, 1, {lean: 3}), aN: {h: [80, -214 + 2 * Math.sin(f * TAU * 2)]}}, and);
  const Jla = gira ? mezclaP(recto({lean: 2, tilt: 2, aN: {a: [10, 30]}}), recto({lean: 7, tilt: -7, aN: {h: [82, -288 + 4 * Math.sin(t * 9)]}, aF: {a: [0, 12]}}), car) : mezclaP(recto({tilt: -3, aN: {h: [66, -186]}}), {...caminar(f, 1.05, {lean: 3, tilt: -6}), aN: {h: [72, -192 + 4 * Math.sin(t * 6)]}}, and);
  const par = () => V.actor(c, 352, GY, SL, q => {el(q, Jel, 'camisa', t, {mojado: 1, over: (k, j) => {R.paraguas(k, j.aN[1][0], j.aN[1][1], .42, 1.25); circ(k, ...j.aN[1], 11.5, R.PIEL, 4); for (let i = 0; i < 7; i++) {const u = mod(t * 2.4 + i / 7, 1), g = -Math.PI * hash(i, 2); circ(k, j.hd[0] - 8 + Math.cos(g) * (34 + 30 * u), j.hd[1] - 26 + Math.sin(g) * 30 * u + 26 * u * u, 3 * (1 - u) + .6, '#d6e6ff');}}});}, {caja: [-120, -410, 420, 434], reflejo: .2}), la = () => V.actor(c, lerp(xe, xe - 92, car), GY, SE, q => ella(q, Jla, 'lluvia', t, {cam: 'cuello', w: .16 + .1 * and}), {flip: gira, reflejo: .2}); if (car > .05) {par(); la();} else {la(); par();}
  L.lluvia(c, t, 90, 1, [V.X(672), V.Y(640), 232 * V.z, V.Y(GY)]);
};
S.arbol = (c, t) => {
  const a = t - PU(4), V = vista(1.02 + .05 * ss(0, 3.3, a), 502, 930), jun = ss(.15, .7, a), sol = ss(1.75, 2.1, a), gira = a > 2.08, ojo = ss(2.35, 2.75, a), cae = ss(2.5, 3.1, a);
  V.on(c, q => {q.drawImage(L.colina(0), -210, 0); const u = (a - 1.2) / 2.4; if (u > 0) {const x = lerp(-60, 930, u), y = lerp(520, 400, u), k = lg(q, x - 620, 0, x, 0, [[0, 'rgba(255,255,255,0)'], [1, 'rgba(255,255,255,.95)']]); line(q, [[x - 620, y + 75], [x - 20, y + 2]], 7, k); q.save(); q.translate(x, y); q.rotate(-.12); q.scale(1.25, 1.25); poly(q, [[-34, -3], [-46, -22], [-36, -22], [-22, -5]], '#e2533f', 3.5); rr(q, -38, -8, 78, 15, 8); q.fillStyle = '#fff'; q.fill(); q.lineWidth = 4; q.strokeStyle = INK; q.stroke(); poly(q, [[6, 2], [-14, 24], [-4, 24], [18, 3]], '#dfe6f0', 3.5); q.restore();}
    ell(q, 505, GY - 4, 74, 15, '#5a3a24'); ell(q, 505, GY - 9, 56, 11, '#7a5234'); L.arbol(q, 505, GY - 10, 0, L.HOJA[0], t);});
  const M = s => [(505 - (s > 0 ? 312 : 690)) / (s > 0 ? SL : -SE), (888 - GY) / (s > 0 ? SL : SE)];
  V.actor(c, 312, GY, SL, q => el(q, mezclaP(recto({tilt: 5, aN: {a: [12, 40]}}), recto({lean: 3, tilt: 2 + 5 * cae, aN: {h: [lerp(M(1)[0], 40, cae), lerp(M(1)[1], -134, cae)]}, aF: {a: [2, 12]}}), jun), 'hilo', t, {v: .15}));
  V.actor(c, 690 + 30 * sol, GY, SE, q => ella(q, gira ? mezclaP(recto({lean: -3, tilt: -22, aN: {h: [40, -190]}, aF: {h: [46, -180]}}), recto({lean: -5, tilt: -24, aN: {h: [42, -268]}, aF: {h: [48, -250]}}), ojo) : mezclaP(recto({tilt: 5, aN: {a: [12, 40]}}), recto({lean: 3, tilt: 3 - 20 * sol, aN: {h: [lerp(M(-1)[0], 40, sol), lerp(M(-1)[1], -170, sol)]}, aF: {a: [2, 12]}}), jun), 'campo', t, {cam: ojo > .3 ? 'ojo' : 'cuello', w: .36 + .14 * Math.sin(t * 1.6)}), {flip: !gira});
};
const MEM = [['campo', 1, [640, 860, 560], '#41 · Girasoles', -.05], ['noria', 2, [500, 905, 640], '#42 · La noria', .04], ['lluvia', 3, [470, 800, 640], '#43 · Llovía', -.035], ['arbol', 4, [520, 850, 760], '#44 · Un árbol', .045]], memo = i => retrata(MEM[i][0], S[MEM[i][0]], CLIC(MEM[i][1]) - .02);

// ---------- la casa: ensaya la pregunta que no llegó a hacer ----------
S.casa = (c, t) => {
  for (let i = 0; i < 4; i++) memo(i);
  const a = t - PU(5), V = vista(1.02 + .05 * ss(0, 4.8, a), 502, 930), ab = ss(2.15, 2.6, a), pie = ss(2.3, 2.75, a), esc = ss(2.7, 3.02, a), entra = ss(2.5, 3.1, a);
  V.on(c, q => {q.drawImage(L.casaT(), -210, 0); [[98, 458], [222, 480], [346, 481], [470, 464]].forEach(([x, y], i) => papel(q, x, y + 74, 112, .05 * Math.sin(t * 1.3 + i * 2) + MEM[i][4] * .6, memo(i), MEM[i][2], MEM[i][3], {pinza: 1, T: .15, som: .7})); L.puertaCasa(q, 652, ab); if (ab > 0) {q.save(); q.globalCompositeOperation = 'screen'; q.fillStyle = lg(q, 660, 0, 250, 0, [[0, `rgba(120,140,230,${.34 * ab})`], [1, 'rgba(120,140,230,0)']]); poly(q, [[652, 1236], [900, 1236], [760, 1420], [240, 1420]], q.fillStyle); q.restore();}});
  const ofre = 3 * Math.sin(t * 5), rod = {hip: [0, -93], lean: rad(3), tilt: rad(-7 + 4 * Math.sin(t * 4.4)), lN: {p: [52, -9]}, lF: {p: [-54, -12], ft: 20}, aN: {h: [78, -172 + ofre]}, aF: {h: [66, -158 + ofre]}}, dpie = recto({lean: 1, tilt: 3, aN: {h: [58, -168]}, aF: {h: [40, -150]}}), esconde = detras({tilt: 2});
  V.actor(c, 785, GY, SE, q => {if (entra > 0) ella(q, solve(recto({tilt: 6, aN: {a: [2, 6]}, aF: {h: [78, -200 + 2 * Math.sin(t * 3)]}})), 'abrigo', t, {cam: 'cuello', w: .16, behind: (k, j) => {const [x, y] = j.aF[1]; k.save(); k.translate(x + 10, y - 16); k.rotate(-.12); box(k, -27, -15, 54, 30, 4, '#fff3d6', 4); k.fillStyle = '#e2533f'; k.fillRect(-25, -13, 50, 8); line(k, [[13, -12], [13, 13]], 2.4, INK); line(k, [[-19, 2], [6, 2]], 2.6, '#6a5a7a'); line(k, [[-19, 8], [0, 8]], 2.6, '#6a5a7a'); k.restore();}, front: (k, j) => R.maleta(k, j.aN[1][0], j.aN[1][1] + 2, .96)});}, {flip: 1, caja: [-200, -400, 400, 424], tinte: null});
  V.actor(c, 250, GY, SL, q => el(q, esc > 0 ? mezclaP(dpie, esconde, esc) : mezclaP(rod, dpie, pie), 'sueter', t, {over: caja(a < 2.35 ? 1 : 1 - ss(2.35, 2.5, a), t, esc > .5 ? -.1 : 0)}));
  const mesa = q => {for (const x of [442, 590]) {line(q, [[x, 1110], [x, GY]], 27, INK); line(q, [[x, 1110], [x, GY]], 16, '#6a4630');} box(q, 404, 1092, 224, 26, 7, '#a5663c', 6);}; E.iluminar(c, {x: V.X(515), gy: V.Y(GY), S: 2, caja: [V.X(390), V.Y(900), 270, 420], proyecta: .6, apoya: 1}, q => V.on(q, k => {mesa(k); R.taza(k, 446, 1092, 1.6, '#3aa6a0', t); R.taza(k, 582, 1092, 1.6, '#e2653f', t); box(k, 505, 1050, 18, 42, 3, '#fff3dc', 4); const f = 1 + .12 * Math.sin(t * 13) + .08 * Math.sin(t * 23); k.beginPath(); k.moveTo(505, 1044); k.quadraticCurveTo(503, 1028, 514, 1044 - 34 * f); k.quadraticCurveTo(525, 1028, 523, 1044); k.closePath(); k.fillStyle = '#ffd35a'; k.fill(); k.lineWidth = 3.5; k.strokeStyle = '#e8743a'; k.stroke();})); glow(c, V.X(514), V.Y(1020), 330, '255,190,100', .42 + .05 * Math.sin(t * 13));
  globo(c, 'Me voy.', 610, 560, V.X(752), V.Y(690), ver(a, 3.2, 4.75));
};

// ---------- el álbum de ella ----------
const MINI = {
  paris: c => {L.degr(c, 0, 200, [[0, '#6a5aa0'], [.6, '#f0a088'], [1, '#ffd8a0']], 0, 200); c.fillStyle = '#3a3050'; c.fillRect(0, 166, 200, 40); poly(c, [[70, 172], [94, 80], [97, 24], [103, 24], [106, 80], [130, 172], [114, 172], [100, 138], [86, 172]], '#4a3a5a', 4); line(c, [[80, 134], [120, 134]], 6, INK); line(c, [[90, 92], [110, 92]], 6, INK);},
  desierto: c => {L.degr(c, 0, 200, [[0, '#3a8fc0'], [.6, '#ffe2a0'], [1, '#ffd080']], 0, 200); circ(c, 148, 52, 19, '#fff6d0'); poly(c, [[0, 130], [60, 96], [200, 150], [200, 200], [0, 200]], '#e8a850', 3); poly(c, [[0, 200], [70, 148], [200, 186], [200, 200]], '#c9803a', 3); for (const x of [70, 100, 130]) {circ(c, x, 130, 7, '#8a5230', 2.5); line(c, [[x - 5, 134], [x - 5, 146]], 3, INK); line(c, [[x + 5, 134], [x + 5, 146]], 3, INK); line(c, [[x + 6, 126], [x + 12, 117]], 4, INK);}},
  volcan: c => {L.degr(c, 0, 200, [[0, '#1b1640'], [.7, '#8a3a5a'], [1, '#f0785a']], 0, 200); poly(c, [[10, 200], [80, 78], [120, 78], [190, 200]], '#3a2440', 4); poly(c, [[82, 78], [118, 78], [126, 110], [112, 98], [104, 136], [96, 100], [84, 116]], '#ff8a3a', 3); for (let i = 0; i < 6; i++) circ(c, 92 + 16 * hash(i), 62 - 9 * i, 9 + 3 * i, 'rgba(120,90,120,.75)'); for (let i = 0; i < 9; i++) circ(c, 60 + 80 * hash(i, 2), 20 + 50 * hash(i, 3), 2.6, '#ffc05a');},
  ballena: c => {L.degr(c, 0, 200, [[0, '#8fd8ea'], [.5, '#e8f6ea'], [.52, '#2a8fa8'], [1, '#0f4a68']], 0, 200); c.beginPath(); c.moveTo(100, 150); c.quadraticCurveTo(96, 104, 84, 90); c.quadraticCurveTo(44, 92, 36, 60); c.quadraticCurveTo(76, 56, 100, 78); c.quadraticCurveTo(124, 56, 164, 60); c.quadraticCurveTo(156, 92, 116, 90); c.quadraticCurveTo(108, 110, 112, 150); c.closePath(); c.fillStyle = '#2b3f5c'; c.fill(); c.lineWidth = 4; c.strokeStyle = INK; c.stroke(); for (let i = 0; i < 9; i++) circ(c, 66 + i * 9, 148 - 5 * (i % 2), 8, '#f2fbff');},
  nieve: c => {L.degr(c, 0, 200, [[0, '#3f6fa8'], [1, '#e8f0fa']], 0, 200); poly(c, [[-10, 180], [70, 50], [112, 120], [140, 84], [210, 180]], '#6a80a8', 4); poly(c, [[70, 50], [47, 88], [62, 82], [72, 96], [84, 80], [92, 87]], '#fff', 3); poly(c, [[140, 84], [124, 107], [140, 102], [154, 106]], '#fff', 3); c.fillStyle = '#f6faff'; c.fillRect(0, 158, 200, 50); for (const x of [30, 168]) poly(c, [[x - 16, 166], [x + 16, 166], [x, 122]], '#2f6a5a', 3);}
};
const HUE = [[312, 535], [692, 535], [312, 845], [692, 845], [312, 1155], [692, 1155]], PAG = [['paris', '#12 · París'], ['desierto', '#19 · El desierto'], ['volcan', '#27 · El volcán'], ['ballena', '#33 · Las ballenas'], ['nieve', '#38 · La nieve']], LA = 244;
const pagina = (c, llena, sig) => {box(c, 118, 372, 768, 946, 12, lg(c, 118, 0, 886, 0, [[0, '#a8835a'], [.06, '#d9bb8c'], [1, '#e6cc9f']]), 6); for (let i = 0; i < 160; i++) {c.fillStyle = hash(i) > .5 ? 'rgba(90,50,20,.1)' : 'rgba(255,245,220,.16)'; c.fillRect(126 + 750 * hash(i, 2), 380 + 930 * hash(i, 3), 8 + 18 * hash(i, 4), 2);} HUE.forEach(([x, y], i) => {if (llena > i) papel(c, x, y, LA, (hash(i, 9) - .5) * .09, MINI[PAG[i][0]], null, PAG[i][1], {T: .14, som: .35}); else {c.setLineDash([12, 10]); rr(c, x - LA / 2, y - LA * .6, LA, LA * 1.2, 6); c.lineWidth = 3.5; c.strokeStyle = 'rgba(90,50,24,.5)'; c.stroke(); c.setLineDash([]); txt(c, `#${sig + i}`, x, y + 116, 36, 'rgba(70,38,20,.72)', {f: 'Caveat', w: 700});}});};
S.album = (c, t) => {
  const C = retrata('adios', S.adios, PU(6) + .05), a = t - PU(9), z = 1.03 + .03 * ss(0, 4.8, a), pone = out(.35, 1.25, a), va = ss(1.55, 2.15, a), gira = ss(2.95, 3.75, a), q6 = HUE[5], x = lerp(1130, q6[0], pone), y = lerp(1500, q6[1], pone) - 46 * Math.sin(Math.PI * ss(.35, 1.25, a));
  c.save(); c.translate(502, 850); c.scale(z, z); c.rotate(-.012); c.translate(-502, -850);
  c.fillStyle = lg(c, 0, 0, 0, H, [[0, '#24405a'], [.5, '#2f5a6a'], [1, '#14202e']]); c.fillRect(-60, -60, W + 120, H + 120); for (let i = 0; i < 9; i++) line(c, [[-60, 90 + i * 240], [W + 60, 60 + i * 240]], 5, 'rgba(8,14,26,.35)');
  c.save(); c.shadowColor = 'rgba(4,2,14,.75)'; c.shadowBlur = 60; c.shadowOffsetY = 26; box(c, 84, 346, 828, 998, 20, '#6a2a34', 8); c.restore(); pagina(c, 0, 46);
  const ang = Math.cos(Math.PI * gira); if (ang > .01) {c.save(); c.translate(118, 845); c.transform(ang, -.09 * Math.sin(Math.PI * gira), 0, 1, 0, 0); c.translate(-118, -845); pagina(c, 5, 40); papel(c, x, y, LA * lerp(1.16, 1, pone), lerp(.5, -.05, pone), C, [352, 770, 420], '#45 · Él', {T: .16, som: lerp(.7, .35, pone)}); c.fillStyle = `rgba(20,8,24,${.5 * Math.sin(Math.PI * gira)})`; c.fillRect(118, 372, 768, 946); c.restore();}
  const mano = (X, Y) => {const e = [X + 330, Y + 560]; line(c, [[X + 30, Y + 50], e], 128, INK); line(c, [[X + 30, Y + 50], e], 104, '#2f8f93'); line(c, [[X + 24, Y + 40], [e[0] - 20, e[1]]], 54, '#45a9ab'); line(c, [[X + 30, Y + 50], [X + 44, Y + 74]], 118, '#1f6a70'); circ(c, X, Y, 50, R.PIEL, 9); c.fillStyle = 'rgba(70,72,120,.14)'; c.beginPath(); c.arc(X + 6, Y + 8, 42, .2, 2.4); c.fill();};
  if (va < 1 && gira === 0) mano(x + 96 + 420 * va, y + 120 + 520 * va); if (a > 2.6 && a < 3.9) {const k = ss(2.6, 2.95, a), g = ss(2.95, 3.6, a); mano(lerp(1200, 850, k) - 760 * g, lerp(1500, 1190, k) - 120 * Math.sin(Math.PI * g));} c.restore();
  // las luces de fuera pasan por encima de la página
  c.save(); c.globalCompositeOperation = 'soft-light'; for (let i = 0; i < 3; i++) {const X = mod(1500 - t * 820 + i * 820, 2460) - 700; c.fillStyle = lg(c, X, 0, X + 420, 0, [[0, 'rgba(255,214,150,0)'], [.5, 'rgba(255,214,150,.75)'], [1, 'rgba(255,214,150,0)']]); poly(c, [[X + 120, -30], [X + 420, -30], [X + 240, H + 30], [X - 60, H + 30]], c.fillStyle);} c.restore();
};

// ---------- los años de él ----------
const EST = [[0, 1], [1.2, 2], [2.4, 3], [3.6, 1], [4.8, 4]];
S.anos = (c, t) => {
  const C = memo(1), a = t - PU(10), u = ss(.3, 5.2, a), g = lerp(.14, 1, u), pon = ss(4.95, 5.6, a), foc = ss(5.75, 7.7, a); let i = EST.length - 1; while (EST[i][0] > a) i--; i = Math.max(0, i); const k = EST[i][1], ant = EST[Math.max(0, i - 1)][1], m = i ? ss(0, .45, a - EST[i][0]) : 1, col = [0, 1, 2].map(q => mezcla(L.HOJA[ant][q], L.HOJA[k][q], m));
  const bx = 690 - lerp(58, 375, g) * .56, by = 1262 - lerp(150, 640, g) * .82 - 8, hilo = 12 + 52 * g, osc = .07 * Math.sin(t * 1.35), fw = lerp(84, 104, g), px = bx + Math.sin(-osc) * (hilo + fw * .6), py = by + hilo + fw * .6, z = Math.pow(5.6, foc) * 1.02, V = vista(z, lerp(502, px, ss(0, .55, foc)), lerp(930, py, ss(0, .55, foc)), 505, lerp(930, 850, foc)), zf = 1 + (z - 1) * .3;
  c.save(); c.translate(505, V.Y(930) > 4000 ? 0 : 0); c.restore(); const fondo = (q, al) => {c.save(); c.globalAlpha = al; c.translate(505, 930); c.scale(zf, zf); c.translate(-505 - 60 * foc, -930 + 40 * foc); c.drawImage(L.colina(q), -210, 0); c.restore();}; if (m < 1) fondo(ant, 1); fondo(k, m);
  const nieva = (k === 3 ? m : ant === 3 ? 1 - m : 0), otono = (k === 2 ? m : ant === 2 ? 1 - m : 0);
  V.on(c, q => {L.arbol(q, 690, 1262, g, col, t); ell(q, 700, 1266, 60 + 90 * g, 12, 'rgba(20,10,30,.25)');}); E.iluminar(c, {x: V.X(350), gy: V.Y(GY), S: 2 * z, caja: [V.X(150), V.Y(1030), 410 * z, 275 * z], proyecta: .7, apoya: 1}, q => V.on(q, k2 => {L.banco(k2, 190, GY, 385); if (nieva > .1) {k2.globalAlpha = nieva; rr(k2, 350, 1154, 222, 13, 7); k2.fillStyle = '#fff'; k2.fill();}}));
  // la otra taza, siempre servida
  const viejo = ss(.5, 5, a);
  V.on(c, q => R.taza(q, 540, 1164, 1.5, '#e2653f', t, 1)); if (pon > 0) V.on(c, q => R.estuche(q, lerp(330, 468, pon), lerp(1090, 1153, pon), 0, 2.05, ss(5.5, 5.8, a), t));
  const nor = {lean: 2 + 5 * viejo, tilt: 4 + 7 * viejo, aN: {h: [50, -126]}, aF: {h: [44, -122]}}, da = {lean: 8, tilt: 13, aN: {h: [84, -92]}, aF: {h: [44, -122]}};
  V.actor(c, 272, GY, SL, q => {el(q, mezclaP(sentado(SL, 152, nor), sentado(SL, 152, da), pon * (1 - ss(5.8, 6.3, a))), nieva > .5 ? 'cazadora' : i >= 3 ? 'camisa' : 'hilo', t, {a: viejo, v: .15, over: (q2, j) => {if (pon < .05) {const [x, y] = j.aN[1]; R.taza(q2, x + 3, y + 8, .74, '#3aa6a0', t); circ(q2, x - 7, y, 11, R.PIEL, 4);}}});});
  V.on(c, q => {line(q, [[bx, by], [bx + Math.sin(-osc) * hilo, by + hilo]], 3.5, '#efe0c0'); papel(q, px, py, fw, osc, C, [668, 905, 430], 'Todo', {T: .2, som: .4});});
  if (otono > 0) {c.save(); c.globalAlpha = otono; L.hojas(c, t, 22, ['#e88a34', '#c9612c', '#ffc05a'], 1.5, 500); c.restore();} if (nieva > 0) for (let j = 0; j < 70; j++) {const q = .4 + hash(j, 82), x = mod(hash(j, 80) * 1200 + 30 * Math.sin(t * 1.4 + j), 1200) - 60, y = mod(hash(j, 81) * 1700 + t * 260 * q, 1700); circ(c, x, y, 5.5 * q, `rgba(255,255,255,${.85 * nieva})`);} if (k === 4) L.hojas(c, t, 6, L.HOJA[4], .8, 500);
};

// ---------- luces y montaje ----------
const luz = (x, y, rgb, frio, suelo, foso, o = {}) => ({frio, si: o.si || .42, suelo, focos: [foco(x, y, rgb, o.i || .9, {sombra: o.som ?? .8, largo: o.largo || .3, estira: 1.1, filo: 1.05}), foco(o.x2 ?? 80, o.y2 ?? 480, o.rgb2 || '150,190,255', o.i2 ?? .3), ...(o.reb ? [foco(502, 2300, o.reb[0], o.reb[1], {reb: 1, filo: .7})] : [])], tono: o.tono || [[-1, 0, 6], [8, 4, -6]], foso: [505, 930, foso, o.f || .6], haz: o.haz, vin: o.vin});
const rayo = (x, y, rgb, a, abre, f) => ({p: [x, y], a, rgb, abre, n: 7, f});
const LUCES = {
  inicio: luz(560, 420, '255,214,140', '18,20,70', '14,10,34', '90,90,140', {f: .7, vin: .6, rgb2: '150,180,255', i2: .4, reb: ['255,190,110', .25]}),
  campo: luz(890, 560, '255,240,190', '40,60,100', '60,60,30', '190,180,150', {f: .35, vin: .35, reb: ['255,206,90', .35], haz: rayo(880, 560, '255,240,190', Math.PI * .72, 1.1, .1)}),
  noria: luz(500, 660, '255,214,140', '30,16,80', '20,10,40', '130,100,150', {f: .55, vin: .5, rgb2: '255,140,190', i2: .5, reb: ['120,220,220', .3]}),
  lluvia: luz(700, 760, '255,210,130', '22,20,74', '14,12,40', '110,104,160', {f: .6, vin: .55, rgb2: '150,180,255', i2: .55, reb: ['255,180,110', .3]}),
  arbol: luz(840, 700, '255,226,150', '60,40,90', '70,50,30', '170,140,120', {f: .45, vin: .45, rgb2: '190,190,255', i2: .3, reb: ['255,200,110', .3], haz: rayo(810, 700, '255,226,150', Math.PI * .74, 1.1, .12)}),
  casa: luz(514, 1000, '255,196,110', '24,26,60', '24,12,18', '90,80,90', {f: .75, vin: .6, rgb2: '140,160,255', x2: 900, i2: .2, largo: .36, reb: ['255,150,80', .25]}),
  album: {focos: [], frio: '20,20,50', si: .3, tono: [[-1, 0, 6], [8, 4, -6]], foso: [505, 850, '110,100,140', .5], vin: .5},
  anos: luz(800, 800, '255,220,150', '40,40,90', '40,30,40', '170,150,150', {f: .4, vin: .45, rgb2: '170,190,255', i2: .35, reb: ['255,200,140', .25]})
};
LUCES.adios = LUCES.inicio;
// el tren se va: sus ventanas pasan como fogonazos sobre él, y luego solo queda la farola
LUCES.todo = t => {const a = t - PU(8), mv = VT(a), f = a < 2 ? .55 : mv < 2700 ? .35 + .5 * Math.pow(.5 + .5 * Math.sin(mv / 270 * TAU), 2) : 0; return {...LUCES.inicio, focos: [foco(330, 330, '255,214,140', .7, {sombra: .8, largo: .2, estira: 1}), foco(900, 760, '255,200,110', f, {sombra: .5, largo: .36}), foco(80, 480, '150,180,255', .45)], vin: .6 + .2 * ss(3, 4.6, a)};};
LUCES.casa = (L0 => t => {const a = ss(2.15, 2.7, t - PU(5)), f = .9 + .1 * Math.sin(t * 13) * Math.sin(t * 7.3); return {...L0, focos: [{...L0.focos[0], i: .9 * f}, {...L0.focos[1], p: [880, 700], i: .2 + .55 * a}, L0.focos[2]]};})(LUCES.casa);
LUCES.noria = (L0 => t => {const a = t - PU(2), r = Math.max(0, ...[.1, .62, 1.25, 1.9, 2.45, 2.75].map(q => a < q ? 0 : Math.exp(-(a - q) * 3.4))); return {...L0, focos: [L0.focos[0], {...L0.focos[1], p: [480, 330], i: .3 + .75 * r}, L0.focos[2]]};})(LUCES.noria);
const luces = (k, t) => typeof LUCES[k] === 'function' ? LUCES[k](t) : LUCES[k];
const ESC = [], pon = (k, a, b, f, N, o = {}) => ESC.push({a, b, f, N, k, luces: t => luces(k, t), ...o});
pon('inicio', 0, PU(1), S.inicio, 5, {ent: .25, sac: [[4.06, .16]]});
for (const [k, i, q, nota, r] of MEM) pon(k, PU(i), PU(i + 1), recuerdo(k, S[k], CLIC(i) - .02, q, nota, r), 5, {golpe: i === 1 ? 1 : .35});
pon('casa', PU(5), PU(6), S.casa, 5, {golpe: .25}); pon('adios', PU(6), PU(8), S.adios, 5, {golpe: 1}); pon('todo', PU(8), PU(9), S.todo, 6, {sac: [[PU(8) + .93, .3]]}); pon('album', PU(9), PU(10), S.album, 6, {ent: .3}); pon('anos', PU(10), 60, S.anos, 5, {ent: .35});
module.exports = {ESC, LUZ};
