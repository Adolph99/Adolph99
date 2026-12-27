// La familia, a cualquier edad, siempre de perfil y con el modelo sencillo de «Eres solo mi mamá».
const n = require('./nucleo'), G = require('./gente'), K = require('./cosas'); const {TAU, INK, cl, lerp, ss, mod, mix2, mezcla, shade, line, circ, poly, fig, solve, rad, C, TOR, tubo, mechon, coleta, txt} = n, {enCabeza} = G;
const PIEL = '#fdfdff', CAFE = '#5a3320';
const TALLA = e => lerp(1.08, 2.08, ss(3, 19, e)), HS = e => lerp(1.42, 1, ss(3, 20, e));
const rayas = (c, J, L) => {const a = Math.atan2(J.hip[0] - J.sh[0], J.hip[1] - J.sh[1]); C.dentroLado(c, J, TOR, {k: L.tk}, () => {c.save(); c.translate(...J.sh); c.rotate(-a); for (let y = 12; y < 92; y += 19) {c.fillStyle = L.rayas; c.fillRect(-30, y, 60, 8.5);} c.restore();});};
const cortos = (c, J, col) => {for (const [q, k] of [[J.lF, -.24], [J.lN, 0]]) {const e = mix2(J.hip, q[0], .86); line(c, [J.hip, e], 39, INK); line(c, [J.hip, e], 30, shade(col, k));} line(c, [[J.hip[0] - 11, J.hip[1] - 6], [J.hip[0] + 11, J.hip[1] - 6]], 16, col);};
/** Pelo del hijo: castaño y revuelto, con un remolino en la coronilla que conserva toda la vida. */
const mechas = (k, col, lw, Q) => {k.lineCap = 'round'; k.lineWidth = lw; k.strokeStyle = col; for (const q of Q) {k.beginPath(); k.moveTo(q[0], q[1]); k.quadraticCurveTo(q[2], q[3], q[4], q[5]); k.stroke();}};
const remate = (k, col) => {k.closePath(); k.fillStyle = col; k.fill(); k.lineWidth = 4.5; k.lineJoin = 'round'; k.strokeStyle = INK; k.stroke();};
const pelo = (k, e) => {const j = 1 - ss(6, 20, e); k.beginPath(); k.moveTo(-31, 14); k.quadraticCurveTo(-41, 6, -38, -8); k.quadraticCurveTo(-46, -12, -47, -22); k.quadraticCurveTo(-40, -21, -36, -23); k.quadraticCurveTo(-39, -35, -34, -44); k.quadraticCurveTo(-28, -38, -22, -38); k.quadraticCurveTo(-17, -49, -4, -52); k.quadraticCurveTo(-3, -46, 3, -45); k.quadraticCurveTo(12, -52, 24, -48); k.quadraticCurveTo(23, -43, 25, -39); k.quadraticCurveTo(39, -30, 37, -10 + 4 * j); k.quadraticCurveTo(30, -20 + 4 * j, 23, -13 + 5 * j); k.quadraticCurveTo(17, -22 + 3 * j, 8, -12 + 4 * j); k.quadraticCurveTo(1, -18, -6, -8); k.quadraticCurveTo(-7, 6, -13, 10); k.quadraticCurveTo(-20, 4, -21, 18); k.quadraticCurveTo(-28, 19, -31, 14); remate(k, CAFE); mechas(k, '#93603f', 2.6, [[-26, -14, -22, -30, -8, -36], [2, -34, 16, -36, 26, -24], [-10, -28, 0, -34, 8, -34]]);};
/** Pelo del papá: hacia atrás, y la patilla baja hasta la barba. */
const peloP = (k, col, claro, a) => {k.beginPath(); k.moveTo(-29, 20); k.quadraticCurveTo(-41, 10, -39, -10); k.bezierCurveTo(-42, -34, -24, -48, -2, -47); k.bezierCurveTo(16, -54, 38, -46, 40, -28); k.quadraticCurveTo(40, -22, 35, -17); k.quadraticCurveTo(27, -26, 13, -22); k.quadraticCurveTo(5, -18, 2, -7); k.lineTo(-1, 5); k.lineTo(-8, 5); k.quadraticCurveTo(-16, 2, -17, 14); k.quadraticCurveTo(-21, 24, -29, 20); remate(k, col); mechas(k, claro, 2.4, [[8, -27, 18, -40, 34, -34], [-4, -20, 2, -40, 20, -43], [-15, -10, -14, -34, 6, -42], [-25, -2, -28, -26, -12, -38]].slice(0, a > .35 ? 4 : 3)); if (a > .35) mechas(k, claro, 2, [[-30, 2, -33, -12, -28, -22], [-11, -4, -12, -14, -4, -22]]);};
const tinta = a => mezcla('#17131b', '#8a8590', ss(.3, 1, a)), clara = a => mezcla('#4a4352', '#d8d3da', ss(.3, .85, a));
/** Una coleta corta de niña, atada con un lazo rojo. */
const colita = (c, J, t, z) => {const s = Math.sin(J.ha), k = Math.cos(J.ha), p = [J.hd[0] + (-28 * k + 14 * s) * z, J.hd[1] + (-28 * s - 14 * k) * z], P = mechon(...p, 52, t, () => .25, 1, {hang: .5}), f = u => 17 * (.6 + .7 * Math.sin(Math.PI * Math.pow(u, .6))) * (1 - .75 * u * u); tubo(c, P, f, 9, INK); tubo(c, P, f, 0, CAFE); circ(c, ...p, 8, '#e4362e', 4);};
const corbata = (c, J, t, w) => {const p = [J.sh[0] + 13, J.sh[1] + 2], P = [p]; for (let i = 1; i <= 8; i++) {const u = i / 8, g = lerp(.02, -1.9, w * (.5 + .5 * u)) + w * .5 * Math.sin(t * 17 - u * 5); P.push([P[i - 1][0] + Math.sin(g) * 9.5, P[i - 1][1] + Math.cos(g) * 9.5]);} line(c, P, 15, INK); line(c, P, 8, '#1f8f8a'); circ(c, ...p, 6, '#1f8f8a', 3.5);};
const cuello = (o, t) => (k, j) => {if (o.panuelo !== undefined) K.panuelo(k, j, t, o.panuelo);};
/** El hijo (y la nieta, con coletas). L: ropa. o: panuelo (viento), corbata (viento), coletas + lo de fig. */
const hijo = (c, J, e, L, t, o = {}) => {const ch = 1 - ss(9, 19, e), M = {hair: CAFE, hs: HS(e), br: lerp(1, .84, ch), tk: lerp(1, .88, ch), pk: lerp(1, .86, ch), ms: lerp(1, .93, ch), rubor: ch, largo: o.coletas, ...L}; fig(c, J, M, {t, ...o,
  pre: (k, j) => {if (L.rayas) rayas(k, j, M); if (L.cortos) cortos(k, j, L.cortos); if (o.corbata !== undefined) corbata(k, j, t, o.corbata); if (o.pre) o.pre(k, j);}, melena: cuello(o, t),
  front: (k, j) => {if (o.coletas) colita(k, j, t, HS(e)); else enCabeza(k, j, q => pelo(q, e), HS(e)); if (o.front) o.front(k, j);}});};
/** El papá. a = años que se le notan, 0 joven … 1 mayor: llegan solas las canas y la barba. */
const papa = (c, J, a, L, t, o = {}) => fig(c, J, {hair: tinta(a), canas: ss(.35, .9, a), barba: ss(.2, .6, a), shoe: PIEL, sole: '#dcdce8', legs: '#3d4a6b', ...L}, {t, ...o, melena: cuello(o, t), front: (k, j) => {enCabeza(k, j, q => peloP(q, tinta(a), clara(a), a)); if (o.front) o.front(k, j);}});
/**
 * Marina, la mamá: es la protagonista joven de «Eres solo mi mamá» (solo-una-mama-video, edad -1): dos coletas con cintas rojas,
 * flequillo y la camiseta del 7. o.viento = 0..1; o.espejo = 1 si se dibuja volteada, para que el número no salga al revés.
 */
const mama = (c, J, t, o = {}) => {const w = () => o.viento ?? .2, at = (x, y) => {const s = Math.sin(J.ha), k = Math.cos(J.ha); return [J.hd[0] + x * k - y * s, J.hd[1] + x * s + y * k];};
  fig(c, J, {joven: 1, hair: '#8a4520', rubor: 1, top: '#ffffff', legs: '#e5482f', shoe: '#ffffff', sole: '#d9473a'}, {t, ...o,
    behind: k => coleta(k, ...at(-15, -25), t, w, {ph: 2.7, far: true, up: .15, edad: -1, len: 128}),
    pre: k => C.dentroLado(k, J, TOR, {}, () => {k.save(); k.translate(...J.sh); k.rotate(-Math.atan2(J.hip[0] - J.sh[0], J.hip[1] - J.sh[1])); k.fillStyle = '#e5482f'; k.fillRect(-20, 18, 40, 13); k.fillRect(-20, 74, 40, 40); circ(k, 1, 52, 14.5, '#fff'); k.translate(1, 53); if (o.espejo) k.scale(-1, 1); txt(k, '7', 0, 0, 23, '#1b1b28', {w: 900}); k.restore();}),
    front: k => coleta(k, ...at(-26, -10), t, w, {ph: 0, up: -.1, edad: -1, len: 134})});};
/** Su retrato, con marco. (x, y) = centro. */
const retrato = (c, x, y, s, t = 0, oval = 0) => {c.save(); c.translate(x, y); c.scale(s, s); const forma = d => {c.beginPath(); if (oval) c.ellipse(0, 0, 60 + d, 72 + d, 0, 0, TAU); else c.rect(-58 - d, -72 - d, 116 + 2 * d, 144 + 2 * d);}; forma(13); c.fillStyle = INK; c.fill(); forma(9); c.fillStyle = '#d9a552'; c.fill(); forma(2); c.fillStyle = INK; c.fill(); c.save(); forma(0); c.clip(); c.fillStyle = '#bfe6e0'; c.fillRect(-80, -90, 160, 180); c.translate(6, 268 * .96 - 6); c.scale(.96, .96); mama(c, solve(G.recto({tilt: 3})), 1.3, {viento: .14}); c.restore(); c.restore();};
// ---------- los festejos: mismos parámetros que una pose de frente (hL, hR, y), dibujados de perfil ----------
const festeja = Q => solve({hip: [0, -138.5 - (Q.y || 0)], lean: rad(-2), tilt: rad(-8 + 40 * (Q.ha || 0)), lN: {p: [10, -9 - (Q.y || 0) * .8]}, lF: {p: [-11, -9 - (Q.y || 0)], ft: 84}, aN: {h: Q.hR}, aF: {h: Q.hL}});
const hijoF = (c, Q, e, L, t, o = {}) => hijo(c, festeja(Q), e, L, t, o), papaF = (c, Q, a, L, t, o = {}) => papa(c, festeja(Q), a, L, t, o);
// ---------- posturas de esta historia ----------
const PARED = 132; // distancia del cuerpo a lo que empuja, en unidades de figura
/** Empujar con las dos manos. p = fase de los pies (patinan hacia atrás), k = cuánto se mueven, h = cuánto se hunde. */
const empujar = (p, k = 1, o = {}) => {const pie = q => {q = mod(q, 1); if (q < .68) return [lerp(-14, -88, q / .68), -9, 88 - 24 * q]; const u = (q - .68) / .32; return [lerp(-88, -14, u * u * (3 - 2 * u)), -9 - 26 * Math.sin(Math.PI * u), 62 + 26 * u];}, q = f => {const a = pie(f), b = f > .6 ? [-70, -9, 74] : [-30, -9, 88]; return a.map((v, i) => lerp(b[i], v, k));}, a = q(p), b = q(p + .5), hh = o.h || 0; return {hip: [2 + 5 * hh, -114 + 13 * hh + 2 * Math.sin(p * TAU * 2) * k], lean: rad((o.lean ?? 33) + 8 * hh), tilt: rad((o.tilt ?? 4) + 26 * hh), lN: {p: [a[0], a[1]], ft: a[2]}, lF: {p: [b[0], b[1]], ft: b[2]}, aN: {h: [PARED - 9, -176 + 6 * hh + (o.my || 0)]}, aF: {h: [PARED - 8, -154 + 6 * hh + (o.my || 0)]}};};
/** Tirar de la cuerda, con ella al hombro. */
const tirar = (p, k = 1) => {const e = empujar(p, k, {lean: 34, tilt: 0}); return {...e, aN: {h: [66, -168]}, aF: {h: [80, -150]}};};
/** Doblado, recobrando el aire; r = respiración, s = 0 doblado … 1 derecho. */
const jadear = (r, s, o = {}) => ({hip: [lerp(-14, 0, s), lerp(-134, -138.5, s)], lean: rad(lerp(46 + 4 * r, 1, s)), tilt: rad(lerp(8 - 10 * r, o.tilt ?? 2, s)), lN: {p: [lerp(16, 9, s), -9]}, lF: {p: [lerp(-14, -9, s), -9]}, aN: s < .5 ? {h: [36, -78 + 3 * r]} : o.aN || {a: [4, 10]}, aF: s < .5 ? {h: [44, -84 + 3 * r]} : o.aF || {a: [-6, 4]}});
const mezclaP = (A, B, k) => n.mixJ(solve(A), solve(B), k);
module.exports = {mama, retrato, hijoF, papaF, PIEL, TALLA, HS, hijo, papa, empujar, tirar, jadear, mezclaP, PARED};
