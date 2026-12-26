// Personajes dibujados en 2D: de la postura solo se toman las articulaciones; todo lo demás son manchas planas con tinta sobre un lienzo.
import {createRequire} from 'module'; import {V, cl, lerp, ss, hash, TAU} from './motor.js';
const n = createRequire(import.meta.url)('../../papa-video/src/nucleo.js'); export const {createCanvas, shade, INK} = n; const C = n.C;
export const hex = c => typeof c === 'string' ? c : '#' + c.getHexString();
const FRIO = {'#fdfdff': '#cfd3ea'}, osc = c => FRIO[c] || shade(c, -.2);

/** Un encuadre fijo: pasa puntos del patio a la hoja de 1080 × 1920. */
export class Hoja {
  constructor(cam) {this.cam = cam; cam.updateMatrixWorld(); const e = cam.matrixWorld.elements; this.X = V(e[0], e[1], e[2]); this.Y = V(e[4], e[5], e[6]); this.Z = V(e[8], e[9], e[10]); this.o = cam.position; this.f = 960 / Math.tan(cam.fov * Math.PI / 360);}
  z(v) {return -((v.x - this.o.x) * this.Z.x + (v.y - this.o.y) * this.Z.y + (v.z - this.o.z) * this.Z.z);}
  p(v) {const x = v.x - this.o.x, y = v.y - this.o.y, z = v.z - this.o.z, d = Math.max(.15, -(x * this.Z.x + y * this.Z.y + z * this.Z.z)), k = this.f / d; return [540 + (x * this.X.x + y * this.X.y + z * this.X.z) * k, 960 - (x * this.Y.x + y * this.Y.y + z * this.Y.z) * k];}
  /** Dirección en la hoja: derecha, abajo y hacia quien mira. */
  d(v) {return [v.dot(this.X), -v.dot(this.Y), v.dot(this.Z)];}
  e(v) {return this.f / Math.max(.15, this.z(v));}
}
// ---------- manchas ----------
const suave = (c, P) => {const N = P.length, m = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; let q = m(P[N - 1], P[0]); c.moveTo(q[0], q[1]); for (let i = 0; i < N; i++) {q = m(P[i], P[(i + 1) % N]); c.quadraticCurveTo(P[i][0], P[i][1], q[0], q[1]);} c.closePath();};
/** Contorno de una línea con grosor propio en cada punto. */
export const banda = (c, P, R) => {const N = P.length, r = P.map((_, i) => Math.max(.01, R(i))), nor = P.map((_, i) => {const a = P[Math.max(0, i - 1)], b = P[Math.min(N - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; return [-dy / l, dx / l];}); for (let i = 0; i < N; i++) {const [x, y] = P[i]; c.moveTo(x + r[i], y); c.arc(x, y, r[i], 0, TAU); if (i === N - 1) break; const q = P[i + 1], [a, b] = nor[i], [d, e] = nor[i + 1], K = [[x - a * r[i], y - b * r[i]], [q[0] - d * r[i + 1], q[1] - e * r[i + 1]], [q[0] + d * r[i + 1], q[1] + e * r[i + 1]], [x + a * r[i], y + b * r[i]]]; let ar = 0; for (let j = 0; j < 4; j++) {const u = K[j], v = K[(j + 1) % 4]; ar += u[0] * v[1] - v[0] * u[1];} if (ar < 0) K.reverse(); c.moveTo(...K[0]); c.lineTo(...K[1]); c.lineTo(...K[2]); c.lineTo(...K[3]); c.closePath();}};
/** Mancha de dos tonos: sombra plana y, encima, la misma forma corrida hacia la luz. */
export const mancha = (c, ruta, col, dx, dy, som) => {c.beginPath(); ruta(c); c.fillStyle = som || osc(col); c.fill('nonzero'); c.save(); c.clip('nonzero'); c.translate(dx, dy); c.beginPath(); ruta(c); c.fillStyle = col; c.fill('nonzero'); c.restore();};
export const linea = (c, P, w, col) => {c.beginPath(); P.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.lineCap = c.lineJoin = 'round'; c.lineWidth = w; c.strokeStyle = col; c.stroke();};
const mezP = (A, B, k) => A.map((p, i) => [lerp(p[0], B[i][0], k), lerp(p[1], B[i][1], k)]);

// ---------- cabeza: cinco vistas dibujadas (frente, tres cuartos, perfil, tres cuartos de espaldas, espaldas) ----------
const HIJO = [
  [[-1.02, .16], [-.84, .06], [-.74, -.2], [-.5, -.34], [-.22, -.26], [.1, -.4], [.42, -.28], [.72, -.24], [.84, .04], [1.02, .16]],
  [[-.72, .72], [-.52, .5], [-.42, .16], [-.36, -.12], [-.06, -.3], [.2, -.24], [.46, -.38], [.7, -.26], [.9, -.28], [1.02, -.16]],
  [[-.42, .92], [-.24, .66], [-.2, .36], [-.04, .22], [.08, .04], [.16, -.2], [.4, -.36], [.6, -.28], [.82, -.42], [.96, -.36]],
  [[-.5, .88], [-.2, .84], [.1, .74], [.32, .56], [.42, .34], [.54, .2], [.66, .02], [.76, -.16], [.9, -.26], [1, -.26]],
  [[-1, .3], [-.8, .52], [-.56, .68], [-.3, .74], [-.06, .8], [.18, .74], [.4, .72], [.62, .64], [.82, .5], [1, .3]]];
const PAPA = [
  [[-1.02, .1], [-.86, .06], [-.78, -.2], [-.62, -.34], [-.3, -.4], [.0, -.42], [.3, -.4], [.62, -.34], [.8, -.16], [1.02, .1]],
  [[-.72, .74], [-.5, .5], [-.42, .12], [-.32, -.16], [-.06, -.36], [.2, -.42], [.46, -.43], [.7, -.42], [.9, -.36], [1.0, -.26]],
  [[-.36, .94], [-.22, .66], [-.18, .3], [-.06, .1], [.1, -.02], [.2, -.24], [.4, -.4], [.6, -.44], [.8, -.46], [.93, -.42]],
  HIJO[3], HIJO[4]];
const BARBA = [ // borde de dentro, de izquierda a derecha
  [[-1.02, -.02], [-.8, .06], [-.7, .32], [-.4, .44], [0, .46], [.4, .44], [.7, .32], [.8, .06], [1.02, -.02]],
  [[-.62, .1], [-.42, .1], [-.32, .34], [-.06, .46], [.28, .5], [.56, .47], [.8, .38], [.94, .16], [1.03, .06]],
  [[-.2, .16], [-.06, .12], [.06, .3], [.22, .44], [.42, .5], [.6, .5], [.78, .46], [.92, .4], [1.0, .3]],
  [[.34, .5], [.44, .36], [.54, .4], [.62, .48], [.72, .48], [.8, .42], [.88, .32], [.94, .24], [1.0, .16]]];
const vista = (T, u) => {u = cl(u, 0, T.length - 1); const i = Math.min(T.length - 2, Math.floor(u)); return mezP(T[i], T[i + 1], u - i);};
/** Giro por posturas: la cabeza se queda en una vista y pasa rápido a la siguiente. */
const posa = u => Math.floor(u) + ss(.36, .64, u - Math.floor(u));
const cabeza = (H, J) => {
  const {F, P, cE} = J, k = H.e(J.cab) * F.alto, r = cE.r * k, [x, y] = H.p(J.cab), f = H.d(cE.Z), up = H.d(cE.Y), yaw = Math.atan2(f[0], f[2]), m = yaw < 0 ? -1 : 1, u = posa(Math.abs(yaw) / (Math.PI / 4)), rol = Math.atan2(up[0], -up[1]), uz = cl(up[2], -.6, .6), w = J.tinta / r, li = J.luz, hijo = F.corte === 'hijo', q = F.ralo || 0, t = P.t || 0, a = P.aire || 0, pc = F.pelo;
  const baja = p => {const d = Math.max(0, 1 - p[0] * p[0] - p[1] * p[1]); return [p[0], p[1] + uz * .85 * Math.sqrt(d)];}, viento = P.viento ? H.d(P.viento) : [-m, 0, 0], ca = Math.cos(rol), sa = Math.sin(rol), vl = [(viento[0] * ca + viento[1] * sa) * m, -viento[0] * sa + viento[1] * ca];
  // puntos del contorno exterior entre dos extremos, por arriba
  const arco = (A, B, R, fn) => {let g0 = Math.atan2(A[1], A[0]), g1 = Math.atan2(B[1], B[0]); if (g1 > g0) g1 -= TAU; const O = []; fn(O, g0, g1, R); return O;};
  const pelo = c => {
    if (hijo) {const L = vista(HIJO, u).map(baja), S = arco(L[L.length - 1], L[0], 1.12, (O, g0, g1) => {const N = 8, G = i => lerp(g0, g1, cl((i + (i > 0 && i < N ? .5 * (hash(i, 5) - .5) : 0)) / N)); for (let i = 0; i <= N; i++) {const g = G(i), al = ss(.0, .22, i / N) * ss(1, .8, i / N); O.push([1.1 * Math.cos(g), 1.1 * Math.sin(g), 0]); if (i < N) {const gm = lerp(G(i), G(i + 1), .34 + .1 * hash(i, 6)), R = 1.16 + al * (.12 + .26 * hash(i, 7)), wv = .05 * Math.sin(t * 9 + i * 1.9) * (.4 + a); O.push([R * Math.cos(gm) - .13 * al * (u > .5 && u < 3.5 ? 1 : 0) + al * .16 * a * vl[0] + wv, R * Math.sin(gm) - .05 * al + al * .07 * a * vl[1], 1]);}}});
      c.moveTo(...L[0]); for (let i = 1; i < L.length; i++) c.lineTo(...L[i]); for (let i = 0; i < S.length; i++) {const p = S[i]; if (p[2]) {const b = S[i + 1] || p, z = S[i - 1] || p; c.quadraticCurveTo(lerp(z[0], p[0], .4) * 1.1, lerp(z[1], p[1], .4) * 1.1, p[0], p[1]); c.quadraticCurveTo(lerp(b[0], p[0], .5) * .98, lerp(b[1], p[1], .5) * .98, b[0], b[1]);} else if (!i) c.lineTo(p[0], p[1]);} c.closePath(); return;}
    if (q < .32) {const L = vista(PAPA, u).map(p => [p[0], p[1] - q * .7 * ss(.15, -.2, p[1])]).map(baja), g0 = Math.atan2(L[9][1], L[9][0]); let g1 = Math.atan2(L[0][1], L[0][0]); if (g1 > g0) g1 -= TAU; c.moveTo(...L[0]); suaveAb(c, L); const N = 26, al = (1 - q * 2.4) * .2; for (let i = 0; i <= N; i++) {const g = lerp(g0, g1, i / N), cx = Math.cos(g), sy = Math.sin(g), tu = al * Math.exp(-Math.pow((g + Math.PI / 2 - (u < 3 ? .5 : 0)) / .62, 2)), R = lerp(1.0, 1.1, ss(0, .12, i / N) * ss(1, .88, i / N)) + tu; c.lineTo(R * cx, R * sy);} c.closePath(); return;}
    // calva: queda la herradura de los lados y la nuca
    const z = ss(.32, 1, q), alt = lerp(-.62, -.22, z), G = (cx, cy, rx, ry, g = 0) => {c.moveTo(cx + rx * Math.cos(g), cy + rx * Math.sin(g)); c.ellipse(cx, cy, rx, ry, g, 0, TAU);}; const B = vista([
      [[-1.05, .14], [-.9, .1], [-.84, -.1], [-.86, alt * .8], [-1, alt], [-1.1, alt * .6], [-1.1, -.02]],
      [[-.7, .72], [-.42, .2], [-.36, -.02], [-.46, alt * .9], [-.8, alt * 1.15], [-1.08, alt * .7], [-1.02, .3]],
      [[-.4, .92], [-.12, .3], [.06, .02], [-.06, alt * .8], [-.5, alt * 1.1], [-1.08, alt * .9], [-.96, .4]],
      [[-.5, .88], [.3, .56], [.6, .12], [.5, alt * .8], [-.3, alt * 1.1], [-1.08, alt * .8], [-.94, .44]],
      [[0, .8], [.7, .6], [1.08, .16], [1.06, alt * .8], [0, alt * 1.1], [-1.06, alt * .8], [-.98, .3]]], u).map(baja); suave(c, B); if (u < .9) {const s = 1 - u; suave(c, [[1.05, .14], [.9, .1], [.84, -.1], [.86, alt * .8], [1, alt], [1.1, alt * .6], [1.1, -.02]].map(p => [p[0] + (1 - s) * .12, p[1]]).map(baja));}
  };
  const barba = c => {const L = vista(BARBA, Math.min(3, u)).map(baja), g = F.barba, A = L[L.length - 1], g0 = Math.atan2(A[1], A[0]); let g1 = Math.atan2(L[0][1], L[0][0]); if (g1 < g0) g1 += TAU; c.moveTo(...L[0]); suaveAb(c, L); const N = 24; for (let i = 0; i <= N; i++) {const v = i / N, an = lerp(g0, g1, v), e = ss(0, .2, v) * ss(1, .8, v), R = 1.02 + e * (.07 + .2 * g * ss(.2, 1, Math.sin(an)) * (g > .5 ? 1 + .07 * Math.sin(an * 22) : 1)); c.lineTo(R * Math.cos(an), R * Math.sin(an));} c.closePath();};
  const enC = (c, f2) => {c.save(); c.translate(x, y); c.rotate(rol); c.scale(m * r, r); f2(c); c.restore();}, dl = [li[0] * m * ca + li[1] * m * sa, -li[0] * sa + li[1] * ca], conBarba = F.barba && u < 3.2, tin = (c, g, cc = pc) => {c.beginPath(); g(c); c.lineJoin = 'round'; c.lineWidth = 2 * w; c.strokeStyle = INK; c.stroke();};
  const cinta = F.cinta && P.cinta !== 0, atras = H.d(J.nudo.clone().sub(J.cab).normalize())[2] < .3;
  const colas = (c, sil) => {if (!cinta || P.colas === 0) return; const no = H.p(J.nudo), W = P.viento ? H.d(P.viento) : [0, .2, 0], L = (F.colas || 1.15) * k, A = P.aire ?? .3, ang0 = Math.atan2(W[1] * (.25 + A) + .85 * (1 - Math.min(1, A) * .8), W[0] * (.25 + A) + 1e-3); for (const s of [-1, 1]) {const N = 20, Q = [no]; for (let i = 0; i < N; i++) {const v = i / N, g = ang0 + s * .16 + (.2 + .75 * v) * (.35 + .6 * A) * Math.sin(t * (7 + 5 * A) - v * 5.6 + s * .7) + .22 * v * Math.sin(t * (4.3 + 3 * A) - v * 3.6 + s * 1.9), p = Q[i]; Q.push([p[0] + Math.cos(g) * L / N, p[1] + Math.sin(g) * L / N]);}
      const R = i => {const v = i / N; return (.056 + .03 * v) * k * (.55 + .45 * Math.abs(Math.cos(v * 4.4 - t * 6 + s)));}; c.beginPath(); banda(c, Q, i => R(i) + J.tinta); c.fillStyle = sil || INK; c.fill('nonzero'); if (sil) continue; for (let i = 0; i < N; i++) {const v = i / N, z = Math.cos(v * 4.4 - t * 6 + s) > 0; c.beginPath(); banda(c, Q.slice(i, i + 2), j => R(i + j)); c.fillStyle = z ? F.cinta : osc(F.cinta); c.fill('nonzero');}}
    if (!sil) {c.beginPath(); c.arc(no[0], no[1], .068 * k + J.tinta, 0, TAU); c.fillStyle = INK; c.fill(); c.beginPath(); c.arc(no[0], no[1], .068 * k, 0, TAU); c.fillStyle = F.cinta; c.fill();}};
  const pinta = (c, sil) => {
    if (sil) {enC(c, c => {c.fillStyle = c.strokeStyle = sil; c.beginPath(); c.arc(0, 0, 1 + w, 0, TAU); c.fill(); c.beginPath(); pelo(c); c.fill('nonzero'); if (conBarba) {c.beginPath(); barba(c); c.fill('nonzero');}}); return;}
    enC(c, c => {
      tin(c, pelo); if (conBarba) tin(c, barba); c.beginPath(); c.arc(0, 0, 1 + w, 0, TAU); c.fillStyle = INK; c.fill();
      mancha(c, c => c.arc(0, 0, 1, 0, TAU), F.piel, dl[0] * .13, dl[1] * .13);
      if (F.rubor) for (const s of [-1, 1]) {const g = Math.min(u, 4) * Math.PI / 4 + s * .55; if (Math.cos(g) > .15) {const p = baja([Math.sin(g) * .82, .2]); c.beginPath(); c.ellipse(p[0], p[1], .17 * Math.cos(g * .7), .1, 0, 0, TAU); c.fillStyle = '#ffb3c0'; c.fill();}}
      const lw = Math.min(w * 1.1, .07); if (conBarba) {c.beginPath(); barba(c); c.lineWidth = lw; c.lineJoin = 'round'; c.strokeStyle = INK; c.stroke(); mancha(c, barba, F.barbaCol || pc, dl[0] * .07, dl[1] * .07); if (F.barba > .5) for (let i = -2; i <= 2; i++) {const X = .16 * i + .3 * Math.min(2, u) * .8; linea(c, [[X, .66], [X * .95, .9]], .03, shade(hex(F.barbaCol || pc), .35));}}
      c.beginPath(); pelo(c); c.lineWidth = lw; c.strokeStyle = INK; c.lineJoin = 'round'; c.stroke(); mancha(c, pelo, pc, dl[0] * .09, dl[1] * .09);
      c.save(); c.beginPath(); pelo(c); c.clip('nonzero'); for (const [A0, A1, A2] of hijo ? [[[-.5, -.95], [-.3, -1.1], [-.05, -1.08]], [[.2, -.96], [.42, -.92], [.6, -.78]]] : q < .3 ? [[[-.45, -.86], [-.1, -1.06], [.3, -.96]], [[.42, -.9], [.6, -.8], [.7, -.68]]] : []) {c.beginPath(); c.moveTo(...A0); c.quadraticCurveTo(...A1, ...A2); c.lineWidth = .06; c.lineCap = 'round'; c.strokeStyle = shade(hex(F.brillo || pc), .12); c.stroke();} c.restore();
      if (cinta) {const cy = Math.cos(Math.min(4, u) * Math.PI / 4), Q = []; for (let i = 0; i <= 24; i++) {const X = lerp(-1.13, 1.13, i / 24), cf = Math.sqrt(Math.max(0, 1 - X * X / 1.28)), ade = X * Math.sin(Math.min(4, u) * Math.PI / 4); Q.push([X, -.36 + uz * .95 * cf + .1 * cf * cy + .09 * ade]);} linea2(c, Q, .22 + 1.7 * w, INK); linea2(c, Q, .22, F.cinta); linea2(c, Q.map(p => [p[0], p[1] + .075]), .055, osc(F.cinta));}
    });
  };
  return {pinta, colas, atras, r, x, y};
};
const suaveAb = (c, L) => {c.lineTo(...L[0]); for (let i = 1; i < L.length - 1; i++) {const a = L[i], b = L[i + 1]; c.quadraticCurveTo(a[0], a[1], i === L.length - 2 ? b[0] : (a[0] + b[0]) / 2, i === L.length - 2 ? b[1] : (a[1] + b[1]) / 2);}};
const linea2 = (c, P, w, col) => {c.beginPath(); P.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.lineCap = 'butt'; c.lineJoin = 'round'; c.lineWidth = w; c.strokeStyle = col; c.stroke();};

/** Puño cerrado: bloque redondeado, nudillos y pulgar cruzado. Dedos hacia +y, pulgar hacia +x. */
const puno = (c, x, y, g, m, s, o) => {c.save(); c.translate(x, y); c.rotate(-g); c.scale(s * m, s); c.lineJoin = c.lineCap = 'round'; const f = c => {c.moveTo(-8.6, -7); c.quadraticCurveTo(-11, 0, -10, 6); c.quadraticCurveTo(-8.6, 10, -5, 9.2); c.quadraticCurveTo(-3, 11.6, 0, 10.2); c.quadraticCurveTo(3, 11.6, 5.2, 9.2); c.quadraticCurveTo(9.4, 9.4, 10, 5); c.quadraticCurveTo(11, -2, 8, -8); c.quadraticCurveTo(0, -11, -8.6, -7); c.closePath();}; c.beginPath(); f(c); c.lineWidth = o.borde; c.strokeStyle = c.fillStyle = o.sil || INK; c.stroke(); c.fill(); if (!o.sil) {mancha(c, f, o.col, -1.6, -1.8); c.strokeStyle = INK; c.lineWidth = Math.min(1.7, o.borde * .42); for (const u of [-5, -.2, 4.6]) {c.beginPath(); c.moveTo(u, 8.8); c.lineTo(u + .2, 3.6); c.stroke();} c.beginPath(); c.moveTo(9, -3.4); c.quadraticCurveTo(5, 1.6, -2.4, .8); c.lineWidth = 5.4 + o.borde * .8; c.stroke(); c.lineWidth = 5.2; c.strokeStyle = o.col; c.stroke();} c.restore();};
// ---------- cuerpo ----------
/** Trocea la figura en piezas planas con su profundidad: {z, f(c, silueta)}. luz = hacia dónde queda la luz en la hoja. */
export const piezas = (H, J, luz = [-.6, -.8]) => {
  const {F, P} = J, A = F.alto, pel = J.esp[3], pecho = J.esp[8], k = H.e(pecho.c) * A, tin = J.tinta = Math.max(2.2, .031 * H.e(pecho.c) * Math.pow(A, .55)), Z0 = H.z(pecho.c), O = [], hx = v => H.p(v), lu = J.luz = luz, [lx, ly] = luz, pon = (z, f, n) => O.push({z, f, n});
  const miembro = (Q, R, col, raiz, o = {}) => (c, sil) => {const S = o.ink ?? tin, ow = i => S * (raiz ? ss(.0, raiz, i / (Q.length - 1)) : 1); c.beginPath(); banda(c, Q, i => R[i] * k + ow(i)); c.fillStyle = sil || INK; c.fill('nonzero'); if (sil) return; const r = R[0] * k; mancha(c, c => banda(c, Q, i => R[i] * k), col, lx * r * .42, ly * r * .3);};
  // piernas y zapatos
  for (const q of ['pI', 'pD']) {
    const L = J.pn[q], Q = L.Q.map(hx), zc = H.z(pel.c), zr = H.z(J[q + 'rod']), del = zr < zc - .42 * A, lj = ss(-.02, .07, (H.z(L.Q[0]) - zc) / A), lejos = lj > .5, pc = hex(F.pantalon), col = shade(pc, -.14 * lj), pi = J.pie[q], corto = F.bajo < 2, n1 = corto ? L.U.findIndex(u => u >= F.bajo) : Q.length - 1;
    const zap = (c, sil) => {const d = H.d(pi.Z), up = H.d(pi.Y), [x, y] = hx(pi.p), s = .0106 * pi.s * k, lado = Math.abs(d[0]) > .5, m = d[0] < 0 ? -1 : 1, g = lado ? Math.atan2(d[1], Math.abs(d[0])) * .9 : 0, co = shade(F.zapato, -.14 * lj); c.save(); c.translate(x, y); c.scale(m * s * (lado ? lerp(.82, 1, ss(.5, .9, Math.abs(d[0]))) : 1), s); c.rotate(g); if (!lado && Math.abs(up[2]) > .5) c.scale(1, 1.5);
      const f = lado ? c => {c.moveTo(-9, -7); c.quadraticCurveTo(-13, 2, -11, 8.4); c.lineTo(24, 8.4); c.quadraticCurveTo(30, 6.5, 26.5, .5); c.quadraticCurveTo(22, -3.8, 14.5, -4.4); c.quadraticCurveTo(9.5, -5.5, 8.5, -9); c.closePath();} : d[2] < 0 ? c => {c.moveTo(-8, -8); c.quadraticCurveTo(-11, 1, -10, 8.6); c.lineTo(10, 8.6); c.quadraticCurveTo(11, 1, 8, -8); c.closePath();} : c => {c.moveTo(-8, -7); c.quadraticCurveTo(-12, 1, -11, 9.5); c.quadraticCurveTo(1, 12.5, 14, 9.5); c.quadraticCurveTo(15.5, 0, 8.5, -7); c.closePath();};
      c.lineJoin = 'round'; c.beginPath(); f(c); c.lineWidth = 2 * tin / s; c.strokeStyle = c.fillStyle = sil || INK; c.stroke(); c.fill(); if (!sil) {mancha(c, f, co, lx * m * 2, ly * 2.5); linea(c, lado ? [[-9.4, 7], [24.5, 7]] : [[-9.6, 8.4], [d[2] < 0 ? 9.6 : 13, 8.4]], 3, F.suela); if (lado) {linea(c, [[10.5, -3], [14, 1]], 1.7, shade(co, -.35)); linea(c, [[15, -2.8], [18.5, 1]], 1.7, shade(co, -.35));} else if (d[2] > 0) for (const v of [-3, .4]) linea(c, [[-3.4, v], [6, v]], 1.7, shade(co, -.35));} c.restore();};
    const pier = (c, sil) => {zap(c, sil); if (corto) miembro(Q.slice(Math.max(0, n1 - 2)), L.R.slice(Math.max(0, n1 - 2)).map(r => r * .93), n.mezcla(F.piel, '#dfe1f0', lj), 0)(c, sil); const e = corto ? .014 : 0, Qa = corto ? Q.slice(0, n1 + 1) : Q, R = L.R.map((r, i) => r + e + (corto ? .03 * i / n1 : .02 * ss(1.4, 2, L.U[i]))); if (!corto) {const a = Q[Q.length - 2], b = Q[Q.length - 1]; const Q2 = [...Q.slice(0, -1), [lerp(a[0], b[0], .8), lerp(a[1], b[1], .8)]]; miembro(Q2, R, col, .14)(c, sil);} else miembro(Qa, R, col, .14)(c, sil);
      if (!sil && !corto) {const i = Math.round(Q.length * .42), p = Q[i], a = Q[i - 3], b = Q[Math.min(Q.length - 1, i + 5)], v1 = [p[0] - a[0], p[1] - a[1]], v2 = [b[0] - p[0], b[1] - p[1]], cr = (v1[0] * v2[1] - v1[1] * v2[0]) / ((Math.hypot(...v1) || 1) * (Math.hypot(...v2) || 1)); if (Math.abs(cr) > .35) {const mx = (a[0] + b[0]) / 2 - p[0], my = (a[1] + b[1]) / 2 - p[1], l = Math.hypot(mx, my) || 1, r = L.R[i] * k; linea(c, [[p[0] + mx / l * r * .95, p[1] + my / l * r * .95], [p[0] + mx / l * r * .25, p[1] + my / l * r * .25]], tin * .55, shade(col, -.4));}}};
    pon(del ? Math.min(Z0 - .05 * A, zr + .1) - (lejos ? 0 : .02) : Z0 + (lejos ? .09 : .05) * A, pier, 'pierna');
  }
  // tronco: pantalón, camiseta y cuello en una sola silueta
  {const E = J.esp.map(r => {const X = H.d(r.X), Z = H.d(r.Z); return {p: hx(r.c), w: Math.hypot(r.a * Math.hypot(X[0], X[1] * .5), r.b * Math.hypot(Z[0], Z[1] * .5)) * k, h: r.h};}), sen = (a, b, ex = 0) => {const L = [], D = [], S = E.slice(a, b + 1); S.forEach((e, i) => {const p = S[Math.max(0, i - 1)].p, q = S[Math.min(S.length - 1, i + 1)].p, dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l; L.push([e.p[0] + nx * (e.w + ex), e.p[1] + ny * (e.w + ex)]); D.push([e.p[0] - nx * (e.w + ex), e.p[1] - ny * (e.w + ex)]);}); return [L, D];};
    const forma = (a, b, ex) => c => {const [L, D] = sen(a, b, ex), T = [...L, ...D.reverse()], N = L.length; c.moveTo(...T[0]); for (let i = 1; i < N - 1; i++) c.quadraticCurveTo(...T[i], (T[i][0] + T[i + 1][0]) / 2, (T[i][1] + T[i + 1][1]) / 2); c.lineTo(...T[N - 1]); c.lineTo(...T[N]); for (let i = N + 1; i < T.length - 1; i++) c.quadraticCurveTo(...T[i], (T[i][0] + T[i + 1][0]) / 2, (T[i][1] + T[i + 1][1]) / 2); c.lineTo(...T[T.length - 1]); c.closePath();};
    const cu = [J.esp[12].c, J.esp[13].c.clone().lerp(J.cab, .55)].map(hx), fr = H.d(pecho.Z), cam = hex(J.camisa), pan = hex(F.pantalon), sen0 = Math.abs(H.d(pecho.X)[0]);
    O.camisa = forma(4, 13); O.espalda = fr[2] < -.2;
    pon(Z0, (c, sil) => {
      linea(c, cu, F.cuello * 2 * k + 2 * tin, sil || INK); if (!sil) {linea(c, cu, F.cuello * 2 * k, F.piel); linea(c, [cu[1], [lerp(cu[1][0], cu[0][0], .5), lerp(cu[1][1], cu[0][1], .5)]], F.cuello * 1.9 * k, osc(F.piel));}
      c.lineJoin = 'round'; c.beginPath(); forma(0, 6)(c); if (sil) c.fillStyle = sil; else {const g = c.createLinearGradient(...E[0].p, ...E[3].p); g.addColorStop(0, pan + '00'); g.addColorStop(.35, pan + '00'); g.addColorStop(1, pan); c.fillStyle = g;} c.fill();
      c.beginPath(); forma(4, 13)(c); c.lineWidth = 2 * tin; c.strokeStyle = c.fillStyle = sil || INK; c.stroke(); c.fill(); if (sil) return; mancha(c, forma(4, 13), cam, lx * k * .09, ly * k * .05);
      c.save(); c.beginPath(); forma(4, 13)(c); c.clip(); const at = (h, x) => {let i = 0; while (i < E.length - 2 && h > E[i + 1].h) i++; const u = cl((h - E[i].h) / (E[i + 1].h - E[i].h)), p = [lerp(E[i].p[0], E[i + 1].p[0], u), lerp(E[i].p[1], E[i + 1].p[1], u)], a = E[Math.max(0, i - 1)].p, b = E[Math.min(E.length - 1, i + 2)].p, dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; return [p[0] - dy / l * x * k, p[1] + dx / l * x * k];};
      // escote y pliegues
      if (sen0 > .55 && !F.largo) {const s = F.cuello * 1.5; if (fr[2] > 0) {c.beginPath(); c.moveTo(...at(.95, s)); c.quadraticCurveTo(...at(.6, 0), ...at(.95, -s)); c.closePath(); c.fillStyle = INK; c.lineWidth = tin * .9; c.strokeStyle = INK; c.stroke(); c.fillStyle = F.piel; c.fill();}}
      const m = F.mus; if (m > .12 && sen0 > .6) {const cx = fr[0] * .1; for (const s of [-1, 1]) {c.beginPath(); c.moveTo(...at(.52, cx + s * .03)); c.quadraticCurveTo(...at(fr[2] > 0 ? .42 : .4, cx + s * F.pecho[0] * .45), ...at(.55, cx + s * F.pecho[0] * .84)); c.lineWidth = tin * .55; c.lineCap = 'round'; c.strokeStyle = shade(cam, -.36); c.stroke();} if (fr[2] <= 0) linea(c, [at(.7, 0), at(.2, 0)], tin * .5, shade(cam, -.32));} else if (sen0 > .4) linea(c, [at(.16, F.pecho[0] * .5), at(.24, F.pecho[0] * .15)], tin * .5, shade(cam, -.3));
      if (F.cinto) {linea(c, [at(.1, .6), at(.1, -.6)], .075 * k, F.cinto);} c.restore(); c.beginPath(); const [a, b] = sen(4, 5, 0); c.moveTo(...a[0]); c.lineTo(...b[0]); c.lineWidth = tin * .8; c.strokeStyle = INK; c.stroke();
    }, 'tronco');}
  // brazos con su mano
  for (const q of ['mI', 'mD']) {
    const B = J.br[q], M = J.mn[q], Q = B.Q.map(hx), zS = H.z(B.Q[0]), zC = H.z(J[q + 'co']), zM = H.z(M.p), lj = ss(.04, .22, (zS - Z0) / A), piel = n.mezcla(F.piel, '#dfe1f0', lj), cam = shade(hex(J.camisa), -.14 * lj), z = .25 * zS + .35 * zC + .4 * zM - .1 * A;
    pon(z, (c, sil) => {
      const d = H.d(M.d), ll = Math.hypot(d[0], d[1]), g = ll > .12 ? Math.atan2(d[0], d[1]) : Math.atan2(Q[Q.length - 1][0] - Q[Q.length - 5][0], Q[Q.length - 1][1] - Q[Q.length - 5][1]), S = H.d(M.S), v = S[0] * Math.cos(g) - S[1] * Math.sin(g), nz = H.d(M.n)[2], mm = Math.abs(v) > .15 ? Math.sign(v) : nz > 0 ? 1 : -1, s = .0109 * M.s * k * (M.c > .7 ? 1.12 : 1), t = M.c > .68 ? 'pu' : M.c > .28 ? 'rel' : 'jun', p = hx(M.p), an = Q.slice(); const f = an[an.length - 1], mu = [p[0] - Math.sin(g) * 8 * s, p[1] - Math.cos(g) * 8 * s];
      const mano = o => {const q = {s, col: piel, borde: Math.min(5.4, 2 * tin / s), ...o}; if (t === 'pu') puno(c, p[0], p[1], g, mm, s, q); else C.mano(c, p[0], p[1], g, t, mm, q);};
      if (!sil && O.espalda && Q[10][1] < Q[0][1]) {c.beginPath(); c.rect(-3000, -3000, 9000, 9000); O.camisa(c); c.clip('evenodd');}
      if (sil) {linea(c, [f, mu], B.R[B.R.length - 1] * 2 * k + 2 * tin, sil); miembro(Q, B.R, piel, 0)(c, sil); mano({sil, mas: 2 * tin / s}); return;}
      linea(c, [f, mu], B.R[B.R.length - 1] * 2 * k + 2 * tin, INK); if (F.largo) {mano(); miembro(Q, B.R.map((r, i) => r + .016 + .012 * i / Q.length), cam, .22)(c);} else {miembro(Q, B.R, piel, .14 * (1 - lj) + .01)(c); linea(c, [f, mu], B.R[B.R.length - 1] * 1.9 * k, piel); if (B.venda) {const i = Q.length - 5; miembro(Q.slice(i), B.R.slice(i).map(r => r + .012), B.venda, 0)(c); for (const j of [i + 1, i + 3]) linea(c, [[Q[j][0] - B.R[j] * k * .7, Q[j][1] - B.R[j] * k * .4], [Q[j][0] + B.R[j] * k * .7, Q[j][1] + B.R[j] * k * .4]], tin * .5, shade(B.venda, -.3));} mano(B.venda ? {col: B.venda} : {});}
      // músculo: una sola línea de tinta suave en el bíceps y el codo
      if (!F.largo && F.mus > .12) {const i = 4, a = Q[0], e = Q[10], h = Q[Q.length - 1], cr = (e[0] - a[0]) * (h[1] - e[1]) - (e[1] - a[1]) * (h[0] - e[0]), si = cr > 0 ? 1 : -1, r = B.R[i] * k, dx = e[0] - a[0], dy = e[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l * si, ny = dx / l * si, P0 = Q[i - 2], P1 = Q[i + 3]; c.beginPath(); c.moveTo(P0[0] + nx * r * .15, P0[1] + ny * r * .15); c.quadraticCurveTo(Q[i][0] - nx * r * .35, Q[i][1] - ny * r * .35, P1[0] + nx * r * .2, P1[1] + ny * r * .2); c.lineWidth = tin * .5; c.lineCap = 'round'; c.strokeStyle = '#a9aecb'; c.stroke();}
    }, 'brazo');
  }
  // cabeza y cinta
  const K = cabeza(H, J), zK = Math.min(H.z(J.cab), Z0 - .02); pon(zK, K.pinta, 'cabeza'); pon(K.atras ? zK + .3 * A : zK - .03, K.colas, 'colas'); O.k = k; return O;
};
