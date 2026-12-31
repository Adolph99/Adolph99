// Toby: perro articulado. Unidades de figura: cruz a ~92 del suelo; +x = hacia delante, suelo en y = 0.
const {TAU, INK, B, cl, lerp, ss, mod, mix2, shade, mezcla, mechon, tubo, line, circ, ell, ik, rad, SECO, D} = require('./nucleo');
const PELO = '#d98a3d', CREMA = '#fbe9cf', ROJO = '#f2382a';
const bez = (a, b, d, n = 14) => [...Array(n + 1)].map((_, i) => {const u = i / n, v = 1 - u; return [v * v * a[0] + 2 * u * v * b[0] + u * u * d[0], v * v * a[1] + 2 * u * v * b[1] + u * u * d[1]];});
/** Pose: h cadera, s cruz, b arco del lomo, hd cabeza, ha giro, patas tn/tf (traseras) y dn/df (delanteras), cola: grados (0 abajo, 90 atrás, 170 arriba). */
const PIE = {h: [-46, -82], s: [40, -84], b: 0, hd: [80, -134], ha: 0, tn: [-52, -7], tf: [-34, -7], dn: [44, -7], df: [30, -7], cola: 120, curva: 40, codo: -1};
const pose = o => ({...PIE, ...o});
const SENTADO = pose({h: [-34, -40], s: [26, -88], b: 6, hd: [52, -140], tn: [-4, -7], tf: [6, -7], dn: [38, -7], df: [28, -7], cola: 84, curva: 30});
const ECHADO = pose({h: [-46, -31], s: [36, -36], b: 5, hd: [84, -36], ha: .06, tn: [-10, -7], tf: [0, -7], dn: [86, -7], df: [74, -7], cola: 82, curva: 6, codo: .5});
const REVERENCIA = pose({h: [-48, -92], s: [34, -44], b: -8, hd: [76, -76], ha: -.12, tn: [-54, -7], tf: [-38, -7], dn: [84, -7], df: [72, -7], cola: 160, curva: 30, codo: .4});
/** Galope: una zancada por pulso; las delanteras caen con el bombo. k = energía (1 joven, .6 viejo). */
const galope = (t, k = 1) => {
  const p = (t - D) / B + .45, pata = (f, de, a, alto) => {const u = mod(f, 1), q = .27; if (u < q) {const v = u / q; return [lerp(de, a, v), -7];} const v = (u - q) / (1 - q), e = v * v * (3 - 2 * v); return [lerp(a, de, e) + 16 * k * Math.sin(Math.PI * v) * (v - .35), -7 - alto * Math.pow(Math.sin(Math.PI * Math.pow(v, .85)), 1.2)];};
  const g = Math.cos(TAU * (p - .85)), y = Math.sin(TAU * (p - .1)), bob = -5 * k * Math.sin(TAU * p + 1.2), a = k;
  const h = [-47 + 7 * a * g, -83 + 6.5 * a * y + bob], s = [40 - 5 * a * g, -85 - 6.5 * a * y + bob], T = (f, o) => {const q = pata(f, 44 * a + 6, -46 * a - 4, 30 * a + 4); return [h[0] + q[0] + o, q[1]];}, F = (f, o) => {const q = pata(f, 42 * a + 6, -40 * a - 4, 34 * a + 6); return [s[0] + q[0] + o, q[1]];};
  return {h, s, b: 15 * a * g, hd: [s[0] + 45, s[1] - 38], ha: .02, tn: T(p, 0), tf: T(p - .11, 4), dn: F(p - .45, 0), df: F(p - .57, 4), cola: 98 + 10 * g, curva: 16, codo: -1};
};
/** Lo que cuelga se posa en el suelo en vez de atravesarlo. */
const posa = p => {let e = 0; return p.map(q => {if (q[1] > -6) {e += Math.min(3, q[1] + 6) * .5; return [q[0] - e, -6];} return [q[0] - e, q[1]];});};
/** Cinta de seda roja, como los lazos: cambia de cara mientras vuela. */
const cinta = (c, x, y, len, t, w, ph, an, sil, silr, o) => {const R = o.raida || 0, gasta = h => mezcla(h, '#6d5046', .78 * R), roto = u => 1 - R * (.16 + .5 * Math.pow(u, 1.5) + .34 * Math.abs(Math.sin(u * 23 + ph * 3)) * u), p = posa(mechon(x, y, len, t, w, ph, {amp: 1.2, ...o})), gira = u => Math.cos(TAU * (u * 1.05 - .9 * t / B) + ph), f = u => an * (.5 + .5 * Math.abs(gira(u))) * (1 - .2 * u) * roto(u); if (!sil) tubo(c, p, f, 6.5, INK); tubo(c, p, f, 0, sil ? silr : u => {const q = gira(u); return gasta(q > .35 ? '#ff5140' : q > 0 ? ROJO : '#a81a1c');}); if (R > .3 && !sil) {const k = p[p.length - 1], b = p[p.length - 4], l = Math.hypot(k[0] - b[0], k[1] - b[1]) || 1, d = [(k[0] - b[0]) / l, (k[1] - b[1]) / l]; for (const s of [-1, 0, 1]) {const q = [[k[0] - d[1] * s * 3, k[1] + d[0] * s * 3], [k[0] + d[0] * 13 * R - d[1] * s * 8, k[1] + d[1] * 13 * R + d[0] * s * 8]]; line(c, q, 6, INK); line(c, q, 2.6, gasta(ROJO));} for (const i of [8, 14]) circ(c, p[i][0], p[i][1] + 1, 2.3 * R, INK);}};
/** L: {edad 0..1 canas, cria 0..1 cachorro, panuelo, flaco 0..1, mugre 0..1, raida 0..1 (pañuelo gastado), pelo (otro color)}. o: {t, w(viento), menea 0..1, heroe, sil, silr, ojo 0..1, correa} */
const perro = (c, J, L = {}, o = {}) => {
  J = {...J, hd: mix2(J.s, J.hd, .93)}; // cabeza más recogida sobre el cuello
  if (SECO.on) {if (o.heroe) SECO.hd = J.hd; return;}
  const {t = 0, w = () => 0, sil, silr = '#ff3b28'} = o, E = L.edad || 0, K = L.cria || 0, F = L.flaco || 0, M = L.mugre || 0, RA = L.raida || 0, LODO = '#4b3a2e', pelo = mezcla(mezcla(L.pelo || PELO, '#b9a592', .8 * E), '#75624f', .8 * M), osc = shade(pelo, -.2), lej = shade(pelo, -.36), crema = mezcla(mezcla(L.crema || CREMA, '#ffffff', .6 * E), '#93816a', .72 * M), z = .85 + .27 * K, X = sil ? 0 : 9;
  const gr = (pts, f, col, luz) => {if (!sil) tubo(c, pts, f, X, INK); tubo(c, pts, f, 0, sil || shade(col, -.16)); if (!sil && luz !== 0) tubo(c, pts.map(p => [p[0] + 1, p[1] - 2.4]), u => f(u) * .66, 0, col);};
  // cola: ondea al correr, se menea cuando está contento
  const cola = () => {const q = [[J.h[0] - 10, J.h[1] - 6]], n = 14, ww = cl(w(t)), m = o.menea || 0; for (let i = 0; i < n; i++) {const u = i / n, a = rad(J.cola + J.curva * u) + m * (.25 + .75 * u) * .75 * Math.sin(t * 25 - u * 1.6) + ww * (.1 + .42 * u) * Math.sin(TAU * (u * .9 - t / B) + .6) + .05 * Math.sin(t * 2 - u * 2); const p = q[i]; q.push([p[0] - Math.sin(a) * 4.7, p[1] + Math.cos(a) * 4.7]);} const f = u => (11 + 11 * Math.sin(Math.PI * Math.pow(u, .75))) * (1 - .3 * u) * (1 - .34 * F); gr(q, f, pelo); if (!sil) tubo(c, q.slice(9), u => f(.64 + .36 * u) * .82, 0, crema);};
  const tras = (p, le) => {const col = le ? lej : pelo, H0 = [J.h[0] + (le ? 5 : 0), J.h[1] + 10], hk = [p[0] - 11, p[1] - 21], [r, k] = ik(H0, hk, 33, 31, 1); gr([k, mix2(k, p, .5), p], () => 13 - 2 * F, col); gr([H0, mix2(H0, r, .5), r, mix2(r, k, .5), k], u => lerp(38 - 12 * F, 14 - 2.5 * F, Math.pow(u, .7)), col); barro([k, p], 11, le); pie(p, le);};
  const del = (p, le) => {const col = le ? lej : pelo, S0 = [J.s[0] - (le ? 3 : 0), J.s[1] + 20], [r, k] = ik(S0, [p[0], p[1] - 2], 32, 34, J.codo); gr([S0, mix2(S0, r, .5), r, mix2(r, k, .5), k], u => lerp(27 - 7 * F, 14 - 2.5 * F, Math.pow(u, .6)), col); if (!sil && !le) {const q = mix2(S0, r, .12); circ(c, q[0] + 1, q[1] - 5, 17 - 4 * F, pelo);} barro([mix2(r, k, .35), k], 11, le); pie(p, le);};
  const pie = (p, le) => {const q = [[p[0] - 3, p[1]], [p[0] + 8, p[1] + 1]]; if (!sil) line(c, q, 21, INK); line(c, q, 13, sil || shade(mezcla(crema, LODO, .7 * M), le ? -.3 : 0));};
  const barro = (q, an, le) => {if (sil || M < .05) return; tubo(c, [mix2(q[0], q[1], 1 - .75 * M), mix2(q[0], q[1], 1 - .35 * M), q[1]], () => an, 0, le ? shade(LODO, -.25) : LODO);};
  const cs = Math.cos(J.ha), sn = Math.sin(J.ha), at = (x, y) => [J.hd[0] + (x * cs - y * sn) * z, J.hd[1] + (x * sn + y * cs) * z];
  const oreja = (x, y, le) => {const p = posa(mechon(...at(x, y), (le ? 58 : 63) * (1 + .1 * K), t - (le ? .05 : 0), w, le ? 2.2 : .3, {amp: .98, hang: .1 - J.ha, sway: .7, ...o.oreja})), f = u => (12 + 13 * Math.sin(Math.PI * Math.pow(u, 1.15) * .86)) * z * .92; gr(p, f, le ? shade(osc, -.22) : mezcla(osc, '#7a4218', .45 * (1 - E)));};
  cola(); tras(J.tf, true); del(J.df, true);
  oreja(2, -17, true);
  // tronco: pecho hondo y cintura recogida
  const T = bez([J.h[0] - 4, J.h[1] + 4], [(J.h[0] + J.s[0]) / 2, (J.h[1] + J.s[1]) / 2 - J.b * 1.7 + 2], [J.s[0] - 1, J.s[1] + 10]), an = u => ((1 + .1 * K) * lerp(45, 57, u) - 10 * Math.sin(Math.PI * u) * (1 - K)) * (1 - .2 * F) - 16 * F * Math.sin(Math.PI * Math.pow(cl(u * 1.12), .75));
  const nu = [J.s[0] - 4, J.s[1] + 6], cu = at(-6, 5), dq = [cu[0] - nu[0], cu[1] - nu[1]], C = bez(nu, [nu[0] + dq[0] * .62 + 3, nu[1] + dq[1] * .42 + 2], cu), cn = u => lerp(54, 34, Math.pow(u, .75)) * (1 + .1 * K) * (1 - .24 * F);
  // pelo apelmazado: mechones sueltos en el lomo y la panza
  if (!sil && M > .12) for (const [i, d] of [[2, -1], [5, -1], [8, -1], [11, -1], [3, 1], [6, 1], [9, 1], [12, 1]]) {const p = T[i], q = T[i - 1], l = Math.hypot(p[0] - q[0], p[1] - q[1]) || 1, g = [(p[0] - q[0]) / l, (p[1] - q[1]) / l], a = an(i / 14) / 2 - 3, e = (6 + 9 * M) * (.7 + .5 * Math.abs(Math.sin(i * 5.3))), v = [p[0] - g[1] * -d * a, p[1] + g[0] * d * a], z2 = [v[0] - g[0] * e * .9 + g[1] * d * e * .1, v[1] + d * e * .8]; line(c, [v, z2], 13, INK); line(c, [v, z2], 5.5, shade(pelo, d > 0 ? -.3 : -.1));}
  if (!sil) {tubo(c, T, an, X, INK); tubo(c, C, cn, X, INK);}
  tubo(c, T, an, 0, sil || shade(pelo, -.16)); tubo(c, C, cn, 0, sil || shade(pelo, -.16)); if (!sil) {tubo(c, T.map(p => [p[0] + 1, p[1] - 2.4]), u => an(u) * .66, 0, pelo); tubo(c, C.map(p => [p[0] - 1, p[1] - 3]), u => cn(u) * .7, 0, pelo);}
  if (!sil && M > .05) for (const [i, d, r, a] of [[2, .5, 10, .3], [5, .95, 11, .1], [9, .98, 11, -.2], [12, .8, 10, 0], [4, -.6, 7, .3], [12, -.35, 6, .2]]) ell(c, T[i][0], T[i][1] + d * (an(i / 14) / 2 - 6), r * (.35 + .8 * M), r * .55 * (.35 + .8 * M), LODO, a);
  if (!sil && F > .25) {c.save(); c.globalAlpha = cl((F - .2) * 1.7) * .9; c.lineCap = 'round'; c.lineWidth = 3.4; c.strokeStyle = shade(pelo, -.52); for (let i = 0; i < 5; i++) {const p = T[Math.round(5 + i * 1.5)], h = an((5 + i * 1.5) / 14) / 2 - 5; c.beginPath(); c.moveTo(p[0] + 3, p[1] - h * .55); c.quadraticCurveTo(p[0] - 7, p[1] + h * .1, p[0] + 1, p[1] + h * .8); c.stroke();} c.beginPath(); c.arc(J.h[0] + 1, J.h[1] - 2, 10, Math.PI * 1.05, Math.PI * 1.7); c.stroke(); c.restore();}
  tras(J.tn, false); del(J.dn, false);
  // pañuelo
  if (L.panuelo !== 0) {
    const m = C[8], q0 = C[6], q1 = C[10], l = Math.hypot(q1[0] - q0[0], q1[1] - q0[1]) || 1, g = [(q1[0] - q0[0]) / l, (q1[1] - q0[1]) / l], nn = [-g[1], g[0]], R = cn(8 / 14) / 2 + 1, a = [m[0] - nn[0] * R, m[1] - nn[1] * R], b = [m[0] + nn[0] * R, m[1] + nn[1] * R], ba = bez(a, [m[0] - g[0] * 13, m[1] - g[1] * 13], b), nudo = a, fr = b, col = sil ? silr : mezcla(ROJO, '#6d5046', .72 * RA), LZ = (L.lazo || 116) * (1 - .22 * K);
    cinta(c, nudo[0], nudo[1], LZ * (1 - .22 * RA), t, w, 2.2, 15, sil, silr, {hang: .28, up: .06, raida: RA}); cinta(c, nudo[0], nudo[1], LZ * .86 * (1 - .5 * RA), t, w, .4, 15, sil, silr, {hang: .08, up: -.1, raida: RA});
    if (!sil) line(c, ba, 23 - 5 * RA, INK); line(c, ba, 14.5 - 5 * RA, col); if (!sil) line(c, ba.slice(3, 12).map(p => [p[0] + g[0] * 3.5, p[1] + g[1] * 3.5]), 2.6, mezcla('#ff8a76', '#8d6c60', RA));
    circ(c, nudo[0], nudo[1], 8, col, sil ? 0 : 4); if (!sil && L.chapa) {const q = [fr[0] + 1, fr[1] + 9]; circ(c, q[0], q[1], 7, '#ffd34d', 3.6);}
    J.collar = fr; J.nudo = nudo;
  }
  // cabeza: cráneo, hocico, trufa; sin cara, como las personas, sólo un ojo pequeño
  const ho = [at(6, 5), at(22, 8), at(35, 9)], hf = u => lerp(30, 19, u) * z; if (!sil) {circ(c, ...J.hd, 26 * z, INK, 8.5); tubo(c, ho, hf, 9, INK);} circ(c, ...J.hd, 26 * z, sil || pelo); tubo(c, ho, hf, 0, sil || mezcla(pelo, crema, .92));
  if (!sil) {
    c.save(); c.beginPath(); c.arc(...J.hd, 26 * z, 0, TAU); c.clip(); ell(c, ...at(20, 9), 21 * z, 14 * z, mezcla(pelo, crema, .92), J.ha); ell(c, ...at(19, -14), 7 * z, 13 * z, mezcla(pelo, crema, .85), J.ha + .5); if (E > .15) {c.globalAlpha = E * .75; ell(c, ...at(9, -8), 17 * z, 13 * z, '#f4eee6', J.ha);} if (M > .1) {c.globalAlpha = 1; ell(c, ...at(-12, 14), 13 * M * z, 9 * M * z, LODO, .3); ell(c, ...at(-2, -21), 9 * M * z, 6 * M * z, LODO, -.4);} c.restore();
    const oj = at(12, -5), ab = o.ojo ?? 1; if (ab > .25) {circ(c, ...oj, 4 * z, INK); circ(c, oj[0] + 1.3 * z, oj[1] - 1.5 * z, 1.35 * z, '#fff');} else {c.beginPath(); c.arc(oj[0], oj[1] - 1.5, 4.8 * z, .15 + J.ha, Math.PI - .15 + J.ha); c.lineCap = 'round'; c.lineWidth = 3; c.strokeStyle = INK; c.stroke();}
    if (o.ladra > .02) {const k = o.ladra, q = [at(17, 13), at(38, 14), at(35, 19 + 13 * k), at(22, 20 + 11 * k)]; line(c, [q[3], q[2]], 16 * z, INK); line(c, [q[0], q[3], q[2], q[1]], 7, INK); c.beginPath(); q.forEach((v, i) => i ? c.lineTo(...v) : c.moveTo(...v)); c.closePath(); c.fillStyle = '#7a1c26'; c.fill(); line(c, [q[3], q[2]], 8 * z, mezcla(pelo, crema, .92)); line(c, [at(24, 16 + 9 * k), at(33, 16 + 9 * k)], 5, '#ff7d86');}
    if (o.lame > .02) {const k = o.lame, q = bez(at(31, 16), at(44, 24), at(46 + 6 * k, 16 - 20 * k), 8); tubo(c, q, () => 10 * z, 5.5, INK); tubo(c, q, () => 10 * z, 0, '#ff7d86');}
    const tr = at(42, 3); ell(c, tr[0], tr[1], 7.5 * z, 6.3 * z, INK, J.ha); ell(c, tr[0] + 1.6 * z, tr[1] - 2.4 * z, 2.2 * z, 1.4 * z, 'rgba(255,255,255,.7)');
    if (!(o.ladra > .02)) {const [m0, m1, m2] = [at(39, 13), at(29, 21 - 13 * (o.triste || 0)), at(17, 11 + 6 * (o.triste || 0))]; c.beginPath(); c.moveTo(...m0); c.quadraticCurveTo(...m1, ...m2); c.lineCap = 'round'; c.lineWidth = 2.9; c.strokeStyle = 'rgba(60,30,20,.8)'; c.stroke();} if (o.lengua) {const l0 = at(29, 17), q = [l0]; for (let i = 0; i < 5; i++) q.push([q[i][0] - (3.6 * cl(w(t)) + .4) * z, q[i][1] + (3 + Math.sin(t * 26 - i) * .9) * z]); tubo(c, q, u => 9 * z * (1 - .15 * u), 5, INK); tubo(c, q, u => 9 * z * (1 - .15 * u), 0, '#ff7d86');}
  }
  oreja(-8, -15, false);
  if (o.encima) o.encima(c, J, at);
};
module.exports = {PIE, pose, SENTADO, ECHADO, REVERENCIA, galope, perro, cinta};
