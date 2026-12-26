// Hijo y papá en 2D plano: muñecos recortados que solo existen de perfil, de frente o de espaldas.
// Unidades de figura del motor de papa-video: talla ≈ 305, suelo en y = 0, y negativa = arriba, +x = hacia delante.
const n = require('../../papa-video/src/nucleo'); const {INK, TAU, C, cl, lerp, ss, rad, mix2, mezcla, shade, line, circ, ell, poly, solve, mechon, tubo, ik} = n;
const PIEL = '#fdfdff', LEJOS = '#c9cbdc', ROJO = '#ee3328', GRANATE = '#a3161b';
const UA = 54, FA = 50;

// ---------- edades ----------
const HIJO = (e, o = {}) => {const m = ss(17, 29, e); return {h: 1, e, s: lerp(1.42, 2.55, ss(4, 23, e)), hs: lerp(1.38, 1.04, ss(5, 22, e)), br: lerp(.82, 1.2, ss(6, 26, e)), m, tk: lerp(.9, 1.2, ss(8, 28, e)), an: lerp(.86, 1.24, ss(8, 29, e)), pk: lerp(.84, 1.08, ss(8, 26, e)), ms: lerp(1, 1.16, m), top: '#3c4056', legs: '#3f66c4', corto: e < 10, shoe: '#e2342c', sole: '#ffffff', hair: '#1b1630', cinta: 1, ...o};};
const PAPA = (v, o = {}) => ({v, s: lerp(2.72, 2.3, ss(.3, 1, v)), hs: 1, br: lerp(1.24, .82, ss(.25, 1, v)), m: 1 - ss(.15, .8, v), tk: lerp(1.24, .92, ss(.25, 1, v)), an: lerp(1.3, .94, ss(.25, 1, v)), pk: lerp(1.08, .84, ss(.3, 1, v)), ms: lerp(1.16, 1, v), top: '#f0a92c', legs: '#46603a', shoe: '#5a3a2a', sole: '#2c1c16', hair: v < .3 ? mezcla('#1a141c', '#2c2730', v / .3) : v < .65 ? mezcla('#2c2730', '#6d6a76', (v - .3) / .35) : mezcla('#6d6a76', '#c9c8d2', (v - .65) / .35), calva: ss(.5, .92, v), ...o});

// ---------- brazos con músculo ----------
const bulto = (u, a, b) => Math.exp(-(u - a) * (u - a) / (2 * b * b));
const ancho = m => u => C.BRAZO(u) * (1 + m * (.26 * bulto(u, .08, .1) + .44 * bulto(u, .27, .1) + .26 * bulto(u, .66, .1)));
const brazo = (c, raiz, codo, h, L, lejos, fase) => {
  const W = ancho(L.m || 0), p = C.muneca(h), pts = [raiz, codo, mix2(p, codo, .05)], col = L.sleeve ? (lejos ? shade(L.sleeve, -.2) : L.sleeve) : lejos ? LEJOS : PIEL; if (fase) return C.miembro(c, pts, W, L.br, col, {fase, r: 7});
  if (h.t) line(c, [mix2(codo, p, .8), [h.x, h.y]], 9.5 * h.s + 4.4, INK); C.miembro(c, pts, W, L.br, col, {tela: L.sleeve ? 1 : 0, puno: !!L.sleeve, r: 7});
  if (h.venda) {const q = mix2(codo, p, .62); line(c, [q, p], 13 * L.br, '#f1e4c8'); for (const k of [.2, .5, .8]) {const z = mix2(q, p, k); line(c, [[z[0] - 5, z[1] - 3], [z[0] + 5, z[1] + 3]], 1.6, '#c9b48c');}}
  if (h.t) C.pinta(c, {...h, col: h.venda ? '#f1e4c8' : lejos ? LEJOS : PIEL});
};

// ---------- la cinta roja: ondea como las coletas de la mamá ----------
const colas = (c, x, y, t, w, len, z = 1, ph = 0) => {
  const M = [[1, 0, 11], [.86, 1.5, 9.5]].map(([k, d, wd]) => ({p: mechon(x, y, len * k, t, w, ph + d, {amp: 1.05, abre: .12 * (d ? 1 : -1), sway: 1.1}), f: u => z * wd * (.62 + .38 * Math.abs(Math.cos(TAU * (u * .9 - .9 * t) + d))), col: u => Math.cos(TAU * (u * .9 - .9 * t) + d) > -.15 ? ROJO : GRANATE}));
  for (const m of M) tubo(c, m.p, m.f, 7, INK); for (const m of M) tubo(c, m.p, m.f, 0, m.col);
};
const nudo = (c, x, y, z = 1) => {for (const s of [-1, 1]) {c.save(); c.translate(x, y); c.rotate(s * .9 - .3); c.beginPath(); c.ellipse(0, -7 * z, 4.6 * z, 8 * z, 0, 0, TAU); c.fillStyle = ROJO; c.fill(); c.lineWidth = 3.4; c.strokeStyle = INK; c.stroke(); c.restore();} circ(c, x, y, 5.6 * z, ROJO, 3.4);};

// ---------- cabezas (círculo de radio 34, centradas en el origen) ----------
const forma = (c, P, col, lw = 4.6) => {c.beginPath(); c.moveTo(...P[0]); for (const p of P.slice(1)) p.length === 2 ? c.lineTo(...p) : c.quadraticCurveTo(...p); c.closePath(); c.lineJoin = 'round'; c.lineWidth = lw; c.strokeStyle = INK; c.stroke(); c.fillStyle = col; c.fill();};
const mecha = (c, L, col, w = 2.4) => {c.lineCap = 'round'; c.strokeStyle = col; c.lineWidth = w; for (const q of L) {c.beginPath(); c.moveTo(q[0], q[1]); c.quadraticCurveTo(q[2], q[3], q[4], q[5]); c.stroke();}};
const banda = (c, P, w = 9.5) => {for (const [e, col] of [[7, INK], [0, ROJO]]) {c.beginPath(); c.moveTo(P[0], P[1]); c.quadraticCurveTo(P[2], P[3], P[4], P[5]); c.lineCap = 'butt'; c.lineWidth = w + e; c.strokeStyle = col; c.stroke();}};
const craneo = (c, cara) => {circ(c, 0, 0, 34, PIEL, 5); c.save(); c.beginPath(); c.arc(0, 0, 31.6, 0, TAU); c.clip(); c.fillStyle = '#e3e5f2'; c.beginPath(); c.arc(-8, 5, 40, 0, TAU); c.arc(6, -4, 36, 0, TAU, true); c.fill(); if (cara) cara(c); c.restore();};
const rubor = (c, L) => {for (const x of L) ell(c, x, 11, 6.6, 4.2, 'rgba(255,110,120,.5)');};
const CAB = {
  hijo: {
    perfil: (c, L) => {craneo(c); if (L.e < 12) rubor(c, [17]);
      forma(c, [[33, -13], [44, -30], [27, -30], [33, -52], [14, -41], [10, -64], [-5, -44], [-20, -60], [-25, -38], [-46, -43], [-38, -20], [-58, -14], [-41, 0], [-50, 17], [-33, 14], [-31, 28], [-18, 23], [-11, 9], [0, 10], [2, -9], [17, -7]], L.hair);
      mecha(c, [[-14, -34, 0, -42, 14, -34], [-31, -20, -24, -32, -14, -36]], '#5b4f8c');
      if (L.cinta) banda(c, [34, -17, 0, -10, -36, -10]);},
    frente: (c, L) => {craneo(c); if (L.e < 12) rubor(c, [-15, 15]);
      forma(c, [[-33, 8], [-42, -4], [-39, -20], [-52, -28], [-34, -34], [-38, -52], [-20, -44], [-14, -64], [0, -46], [14, -62], [19, -43], [38, -50], [34, -32], [52, -26], [39, -16], [42, -2], [33, 9], [28, -8], [18, -12], [12, -7], [3, -13], [-7, -7], [-14, -13], [-27, -8]], L.hair);
      mecha(c, [[-22, -30, -8, -40, 6, -35], [15, -34, 24, -32, 29, -24]], '#5b4f8c');
      if (L.cinta) banda(c, [-37, -13, 0, -20, 37, -13]);},
    espalda: (c, L) => {forma(c, [[-31, 18], [-46, 12], [-38, -4], [-55, -20], [-36, -28], [-41, -50], [-21, -43], [-15, -64], [0, -46], [14, -62], [20, -42], [40, -48], [35, -27], [55, -18], [38, -3], [46, 13], [31, 18], [25, 33], [12, 26], [2, 37], [-10, 26], [-23, 34]], L.hair); mecha(c, [[-20, -28, -6, -38, 9, -33], [-14, 12, -9, 20, -12, 25], [10, 10, 8, 19, 11, 24]], '#5b4f8c'); if (L.cinta) banda(c, [-39, -10, 0, -3, 39, -10]);},
  },
  papa: {
    perfil: (c, L) => {const p = L.calva, h = L.hair, br = shade(h, L.v < .4 ? .3 : L.v < .7 ? .25 : -.28); craneo(c);
      if (p < .5) {const q = p * 2; forma(c, [[-6, 6], [-9, -6], [6, lerp(-13, -20, q)], [22, lerp(-15, -24, q), lerp(35, 24, q), lerp(-12, -26, q)], [lerp(43, 28, q), lerp(-36, -40, q), lerp(15, 8, q), lerp(-45, -42, q)], [-22, lerp(-48, -42, q), -37, -16], [-44, 4, -36, 22], [-24, 30, -16, 20]], h); mecha(c, [[-18, -30, -4, -38, 12, -34]], br);}
      else forma(c, [[-7, 6], [-10, -6], [-18, -13], [-26, -22, -34, -15], [-43, 2, -36, 20], [-24, 30, -16, 20]], h);
      const l = 6 * L.v; forma(c, [[-12, -2], [2, -2], [3, 14, 15, 18], [24, 20, 30, 15], [38, 26 + l, 25, 36 + l], [8, 43 + l, -8, 33], [-17, 20, -12, -2]], h, 4.2); mecha(c, [[7, 25, 8, 30, 7, 34 + l * .6], [17, 27, 18, 31, 17, 34 + l * .6], [-4, 12, -4, 18, -2, 23]], br, 2);
      if (p > .5) mecha(c, [[9, -5, 16, -7, 24, -5], [11, 0, 17, -1.5, 23, 0]], 'rgba(92,84,120,.45)', 1.9);},
    frente: (c, L) => {const p = L.calva, h = L.hair, br = shade(h, L.v < .4 ? .3 : L.v < .7 ? .25 : -.28); craneo(c);
      if (p < .5) {const q = p * 2, y = lerp(-13, -23, q); forma(c, [[-31, 8], [-42, -10, -34, -28], [-24, lerp(-50, -43, q), 0, lerp(-47, -41, q)], [24, lerp(-50, -43, q), 34, -28], [42, -10, 31, 8], [28, -2, 24, y], [0, y - 7 + 8 * q, -24, y], [-28, -2, -31, 8]], h); mecha(c, [[-20, -31, -4, -39, 13, -34]], br);}
      else for (const s of [-1, 1]) forma(c, [[s * 30, 10], [s * 43, 2, s * 38, -12], [s * 34, -22, s * 29, -13], [s * 26, -2, s * 30, 10]], h);
      const l = 7 * L.v; forma(c, [[-35, -2], [-27, -2], [-25, 13, -11, 16], [0, 18, 11, 16], [25, 13, 27, -2], [35, -2], [37, 22, 18, 34 + l * .7], [0, 42 + l * 1.3, -18, 34 + l * .7], [-37, 22, -35, -2]], h, 4.2); mecha(c, [-14, -5, 5, 14].map(u => [u, 24, u * 1.05, 29, u * .95, 32 + l * .7]), br, 2);
      if (p > .5) mecha(c, [[-11, -8, 0, -10.5, 11, -8], [-9, -3, 0, -5.5, 9, -3]], 'rgba(92,84,120,.45)', 1.9);},
    espalda: (c, L) => {craneo(c); forma(c, [[-34, -14], [0, -6, 34, -14], [40, 12, 24, 30], [0, 38, -24, 30], [-40, 12, -34, -14]], L.hair);},
  },
};
const cabeza = (c, J, L, vista) => {c.save(); c.translate(...J.hd); c.rotate(J.ha); c.scale(L.hs, L.hs); (L.h ? CAB.hijo : CAB.papa)[vista](c, L); c.restore();};
const enCab = (J, L, x, y) => {const s = Math.sin(J.ha), k = Math.cos(J.ha); return [J.hd[0] + (x * k - y * s) * L.hs, J.hd[1] + (x * s + y * k) * L.hs];};

// ---------- piernas ----------
const pierna = (c, q, L, lejos, comba) => {const col = lejos ? shade(L.legs, -.22) : L.legs, f = [q[0], q[1], mix2(q[1], q[2], .97)]; if (L.corto) {C.pierna(c, f, lejos ? LEJOS : PIEL, {piel: true, k: L.pk * .95, comba}); C.pierna(c, [q[0], q[1], mix2(q[1], q[2], .3)], col, {k: L.pk * .9});} else C.pierna(c, f, col, {k: L.pk, comba});};

/** De perfil. P = pose del núcleo + {mN, mF: mano}. o: t, w (viento), sinN (el brazo de delante lo pinta luego J.brazoN), encima(c, J) sobre el torso. */
const perfil = (c, P, L, o = {}) => {
  const J = solve(P), {t = 0, w = () => .15} = o, q0 = {gira: .1, m: 1, s: L.ms}; for (const k of ['N', 'F']) {const m = P['m' + k]; J['m' + k] = C.enMano(J['a' + k][0], J['a' + k][1], m, q0); if (m && m.venda) J['m' + k].venda = 1;}
  brazo(c, J.s0, J.aF[0], J.mF, L, true); pierna(c, [J.hip, J.lF[0], J.lF[1]], L, true, 1.6); C.zapato(c, J.lF[1], J.lF[2], shade(L.shoe, -.22), 0, shade(L.sole, -.2));
  if (o.medio) o.medio(c, J); C.cuello(c, mix2(J.sh, J.hip, .04), mix2(J.sh, J.hd, .75), PIEL, 16 * Math.sqrt(L.br));
  pierna(c, [J.hip, J.lN[0], J.lN[1]], L, false, 1.6); C.zapato(c, J.lN[1], J.lN[2], L.shoe, 0, L.sole);
  C.torsoLado(c, J, n.TOR, L.top, {k: L.tk}); if (o.encima) o.encima(c, J);
  const kn = enCab(J, L, -37, -9), fin = k => {if (L.cinta) {colas(k, ...kn, t, w, 112, L.hs);} cabeza(k, J, L, 'perfil'); if (L.cinta) nudo(k, ...kn, L.hs);}; J.brazoN = k => brazo(k, J.s0, J.aN[0], J.mN, L, false);
  if (o.cabezaAtras) {fin(c); if (!o.sinN) J.brazoN(c);} else {if (!o.sinN) J.brazoN(c); fin(c);} return J;
};
/** De frente o de espaldas (o.esp). P: x, y (salto), ld, hx, hy, ha, hL/hR manos (izquierda y derecha de la pantalla), mL/mR, fuera, atras (brazos por detrás), cad (altura de cadera), pie (separación), alzaL/alzaR (pies). */
const frente = (c, P, L, o = {}) => {
  const {t = 0, w = () => .15} = o, an = L.an, x = P.x || 0, y = P.y || 0, H = -(P.cad ?? 138.5) - y, sx = x + (P.ld || 0), sy = H - 90 * (P.tr ?? 1), J = {hip: [x, H], sh: [sx, sy], hd: [sx + (P.hx || 0), sy - 43 + (P.hy || 0) - 4 * (L.hs - 1) * 10], ha: P.ha || 0}, pie = P.pie ?? 14, at = P.atras || (o.esp ? 'LR' : ''), no = P.sin || '';
  for (const s of [-1, 1]) {const k = s < 0 ? 'L' : 'R', S0 = [sx + s * 25 * an, sy + 12], T = P['h' + k] || [sx + s * 37 * an, H + 20], u = ik(S0, T, UA, FA, 1), v = ik(S0, T, UA, FA, -1), f = q => s * (q[0][0] - (S0[0] + q[1][0]) / 2) + ((P.fuera || '').includes(k) ? 0 : 1.7 * (q[0][1] - (S0[1] + q[1][1]) / 2)), z = ss(-26, 26, f(u) - f(v)); J['a' + k] = [S0, mix2(v[0], u[0], z), u[1]];
    const al = P['alza' + k] || 0, baja = 138.5 + H + y, fx = x + s * pie, fy = -9 - y - al, ry = Math.max(H + 10, fy - 63 + al * .2); J['l' + k] = [[x + s * 11 * an, H], [x + s * (Math.max(12 * an, pie * .94) + Math.min(30, baja * .34) + al * .1), baja > 1 ? ry : H + 66 - al * .7], [fx, fy]];
    const m = P['m' + k]; J['m' + k] = C.enMano(J['a' + k][1], J['a' + k][2], m, {gira: 0, s: L.ms, m: a => Math.cos(a) > .3 ? -s : Math.cos(a) > -.5 ? Math.sign(Math.sin(a)) || s : s}); if (m && m.venda) J['m' + k].venda = 1;}
  const kn = o.esp ? enCab(J, L, 0, -5) : enCab(J, L, -31, -7), lado = o.lado || 1; const cola = () => {if (!L.cinta) return; c.save(); if (lado < 0 && !o.esp) {const q = enCab(J, L, 31, -7); c.translate(q[0], q[1]); c.scale(-1, 1); colas(c, 0, 0, t, w, 118, L.hs);} else colas(c, ...kn, t, w, o.esp ? 100 : 118, L.hs); c.restore();};
  const br = (k, l, f) => brazo(c, J['a' + k][0], J['a' + k][1], J['m' + k], L, l, f); if (!o.esp) cola(); if (o.detras) o.detras(c, J);
  for (const k of 'LR') if (at.includes(k) && !no.includes(k)) br(k, false); C.cuello(c, [J.sh[0], J.sh[1] - 2], mix2(J.sh, J.hd, .7), PIEL, 17 * Math.sqrt(L.br));
  for (const [k, s] of [['L', -1], ['R', 1]]) {if (o.sinPies) continue; pierna(c, J['l' + k], L, false, 0); C.zapatoF(c, J['l' + k][2][0] + s, J['l' + k][2][1], s, L.shoe, o.esp, L.sole);}
  C.torsoF(c, J, L.top, an, {esp: o.esp, piel: PIEL}); if (!o.esp && L.m > .35) mecha(c, [[J.sh[0] - 17 * an, J.sh[1] + 30, J.sh[0] - 8 * an, J.sh[1] + 41, J.sh[0], J.sh[1] + 33], [J.sh[0], J.sh[1] + 33, J.sh[0] + 8 * an, J.sh[1] + 41, J.sh[0] + 17 * an, J.sh[1] + 30]], shade(L.top, -.3), 2.4); if (o.pre) o.pre(c, J);
  const cab = () => {cabeza(c, J, L, o.esp ? 'espalda' : 'frente'); if (o.esp && L.cinta && !o.sinNudo) {cola(); nudo(c, ...kn, L.hs);}}; if (!o.cabDelante) cab(); if (o.front) o.front(c, J); for (const k of 'LR') if (!at.includes(k) && !no.includes(k)) br(k, false); if (o.cabDelante) cab(); J.brazo = br; J.cab = cab; if (o.over) o.over(c, J); return J;
};
/** Plancha: s = 0 brazos estirados … 1 pecho abajo. */
const plancha = (s, o = {}) => {const F = [-158, -13], hs = lerp(104, 56, s), th = Math.asin((hs - 13) / 219), d = [Math.cos(th), -Math.sin(th)], hip = [F[0] + 129 * d[0], F[1] + 129 * d[1]], hx = F[0] + 219 * Math.cos(Math.asin(91 / 219)) + (o.dx || 4); return {hip, lean: Math.PI / 2 - th, tilt: rad(o.tilt ?? -34), look: rad(o.look ?? 6), lN: {p: F, ft: 12}, lF: {p: [F[0] - 9, F[1]], ft: 12}, aN: {h: [hx, -9]}, aF: {h: [hx + 10, -9]}, mN: {t: 'jun', a: 88}, mF: {t: 'jun', a: 88}};};
/** Sentado en algo de altura h (en unidades). */
const sentado = (h, o = {}) => ({hip: [0, -h - 14], lean: rad(o.lean ?? 8), tilt: rad(o.tilt ?? 0), look: o.look === undefined ? undefined : rad(o.look), lN: {p: [o.px ?? 62, -9]}, lF: {p: [(o.px ?? 62) + 12, -9]}, aN: {a: [20, 60]}, aF: {a: [20, 60]}, ...o.P});
module.exports = {n, HIJO, PAPA, perfil, frente, plancha, sentado, colas, nudo, ROJO, PIEL, forma};
