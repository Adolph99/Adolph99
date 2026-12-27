// Dibujo a tinta sobre Canvas 2D: curvas, líneas de grosor variable, planos, rayados y tramas.
export const TINTA = '#0c0a0d', BLANCO = '#f7f3ea', GRIS = '#8d8883', OSCURO = '#3d393b', CLARO = '#cbc6bd', ROJO = '#ff2036';
export const G = {vez: 0, warp: null, tinta: TINTA};                 // vez: cambia unas 10 veces por segundo, para que la línea «respire»
export const lim = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mez = (a, b, k) => a + (b - a) * k, sua = (a, b, x) => {x = lim((x - a) / (b - a)); return x * x * (3 - 2 * x);}, sale = x => 1 - (1 - lim(x)) ** 3, entra = x => lim(x) ** 3;
export const azar = s => {let h = (s * 374761393 + 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296;};
export const ruido = (x, s = 0) => {const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return mez(azar(i + s * 7919), azar(i + 1 + s * 7919), u) * 2 - 1;};
export const dado = s => {let k = s * 1013 + 1; return (a = 0, b = 1) => a + (b - a) * azar(k++);};
// puntos [x, y] = paso suave; [x, y, 1] = esquina
export function curva(P, cer = false, paso = 7) {
  const n = P.length, r = [], Q = i => cer ? P[(i + n) % n] : P[lim(i, 0, n - 1)];
  for (let i = 0; i < (cer ? n : n - 1); i++) {
    let a = Q(i - 1), b = Q(i), c = Q(i + 1), d = Q(i + 2); const L = Math.hypot(c[0] - b[0], c[1] - b[1]), m = Math.max(2, Math.ceil(L / paso)), ea = b[2], eb = c[2];
    let t1 = [(c[0] - a[0]) / 2, (c[1] - a[1]) / 2], t2 = [(d[0] - b[0]) / 2, (d[1] - b[1]) / 2]; if (ea) t1 = eb ? [c[0] - b[0], c[1] - b[1]] : [(c[0] - b[0]) * 1.5 - t2[0] / 2, (c[1] - b[1]) * 1.5 - t2[1] / 2]; if (eb) t2 = ea ? [c[0] - b[0], c[1] - b[1]] : [(c[0] - b[0]) * 1.5 - t1[0] / 2, (c[1] - b[1]) * 1.5 - t1[1] / 2];
    for (const t of [t1, t2]) {const k = Math.min(1, 1.5 * L / (Math.hypot(...t) + 1e-6)); t[0] *= k; t[1] *= k;}
    for (let j = 0; j < m; j++) {const t = j / m, u = t * t, v = u * t, A = 2 * v - 3 * u + 1, B = v - 2 * u + t, C = -2 * v + 3 * u, D = v - u; r.push([A * b[0] + B * t1[0] + C * c[0] + D * t2[0], A * b[1] + B * t1[1] + C * c[1] + D * t2[1]]);}
  }
  if (!cer) r.push([P[n - 1][0], P[n - 1][1]]); return G.warp ? r.map(p => G.warp(p[0], p[1])) : r;
}
export const via = (c, D, cer = true) => {c.beginPath(); D.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); if (cer) c.closePath();};
const normales = (D, cer) => D.map((p, i) => {const n = D.length, a = D[cer ? (i - 1 + n) % n : Math.max(0, i - 1)], b = D[cer ? (i + 1) % n : Math.min(n - 1, i + 1)], x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1; return [-y / l, x / l];});
// línea abierta; ini y fin: grosor relativo en las puntas
export function trazo(c, P, w = 7, o = {}) {
  const D = o.densa ? P : curva(P, false, o.paso || 7), n = D.length; if (n < 2) return; const {ini = .1, fin = 0, col = G.tinta, sem = Math.abs(Math.round(P[0][0] * 7 + P[0][1] * 3 + n)), a = 1} = o, N = normales(D), I = [], J = [], q = sem + G.vez * 17;
  D.forEach((p, i) => {const u = i / (n - 1), g = Math.min(ini + (1 - ini) * lim(u / .35) ** .7, fin + (1 - fin) * lim((1 - u) / .5) ** .8) * (1 + .2 * ruido(i / 9, q)) * w / 2, d = ruido(i / 14, q + 5) * w * .12, m = N[i]; I.push([p[0] + m[0] * (g + d), p[1] + m[1] * (g + d)]); J.push([p[0] - m[0] * (g - d), p[1] - m[1] * (g - d)]);});
  via(c, I.concat(J.reverse())); c.globalAlpha *= a; c.fillStyle = col; c.fill(); c.globalAlpha /= a;
}
export function borde(c, D, w = 8, col = G.tinta, sem = 1) {      // contorno cerrado, más gordo por abajo y a la derecha
  const n = D.length, N = normales(D, true); let ar = 0; for (let i = 0; i < n; i++) {const a = D[i], b = D[(i + 1) % n]; ar += a[0] * b[1] - b[0] * a[1];} const s = ar > 0 ? -1 : 1, q = sem + G.vez * 17, E = [], I = [], per = Math.max(2, Math.round(n / 11));
  D.forEach((p, i) => {const u = i / n * per, r0 = mez(azar(Math.floor(u) + q * 31), azar((Math.floor(u) + 1) % per + q * 31), u % 1) * 2 - 1, m = N[i], ox = m[0] * s, oy = m[1] * s, g = w * (.62 + .42 * lim(ox * .45 + oy * .9 + .1, 0, 1) + .2 * r0); E.push([p[0] + ox * g * .62, p[1] + oy * g * .62]); I.push([p[0] - ox * g * .38, p[1] - oy * g * .38]);});
  c.beginPath(); for (const L of [E, I]) {L.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.closePath();} c.fillStyle = col; c.fill('evenodd');
}
// figura: relleno, lo de dentro recortado y contorno
export function forma(c, P, col, w = 8, dentro, o = {}) {const D = o.densa ? P : curva(P, true, o.paso || 7); if (col) {via(c, D); c.fillStyle = col; c.fill();} if (dentro) {c.save(); via(c, D); c.clip(); dentro(D); c.restore();} if (w) borde(c, D, w, o.col || G.tinta, o.sem || Math.abs(Math.round(P[0][0] + P[0][1] * 3))); return D;}
export const plano = (c, P, col, a = 1) => {via(c, curva(P, true)); const k = c.globalAlpha; c.globalAlpha = k * a; c.fillStyle = col; c.fill(); c.globalAlpha = k;};
export const elip = (x, y, a, b, r = 0, n = 14) => Array.from({length: n}, (_, i) => {const t = i / n * 2 * Math.PI, p = a * Math.cos(t), q = b * Math.sin(t); return [x + p * Math.cos(r) - q * Math.sin(r), y + p * Math.sin(r) + q * Math.cos(r)];});
// grupo de rayitas paralelas: de la línea A-B salen n trazos en dirección (dx, dy)
export function rayas(c, a, b, n, dx, dy, w = 4, o = {}) {const r = dado(o.sem || Math.round(a[0] * 3 + a[1])); for (let i = 0; i < n; i++) {const u = n > 1 ? i / (n - 1) : .5, x = mez(a[0], b[0], u), y = mez(a[1], b[1], u), k = r(.55, 1.1) * (o.panza ? .5 + .5 * Math.sin(Math.PI * u) : 1), cu = o.curva || 0; trazo(c, [[x, y], [x + dx * k * .5 - dy * cu, y + dy * k * .5 + dx * cu], [x + dx * k, y + dy * k]], w * r(.75, 1.15), {ini: .8, fin: 0, col: o.col});}}
const mota = {};
export function puntos(c, col = TINTA, paso = 14, r = 4) {const k = [col, paso, r].join(); if (!mota[k]) {const q = document.createElement('canvas'); q.width = q.height = paso * 2; const g = q.getContext('2d'); g.fillStyle = col; for (const [x, y] of [[0, 0], [2, 0], [0, 2], [2, 2], [1, 1]]) {g.beginPath(); g.arc(x * paso, y * paso, r, 0, 7); g.fill();} mota[k] = c.createPattern(q, 'repeat'); mota[k].setTransform(new DOMMatrix().rotate(18));} return mota[k];}
// punto a lo largo de una extremidad: contorno de a a b con perfil [[u, izq, der], …]
export function miembro(a, b, perfil) {const x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1, nx = -y / l, ny = x / l, I = [], J = []; for (const [u, i, d] of perfil) {const px = a[0] + x * u, py = a[1] + y * u; I.push([px + nx * i, py + ny * i]); J.push([px - nx * d, py - ny * d]);} return I.concat(J.reverse());}
export const enM = (a, b) => {const x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1, nx = -y / l, ny = x / l; return (u, v) => [a[0] + x * u + nx * v, a[1] + y * u + ny * v];};   // coordenadas (largo 0-1, lado)
