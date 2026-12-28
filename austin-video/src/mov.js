// Animación de correr y de nadar, por claves: cada articulación pasa por posturas medidas de una zancada y de una brazada reales.
const n = require('./nucleo'); const {TAU, cl, lerp, mod, rad, add, solve} = n;
/** Curva cerrada y suave que pasa por [fase, valor]…; la última clave (fase 1) puede ser distinta de la primera (giros completos). */
const ciclo = K => {const m = K.length - 1, D = K[m][1] - K[0][1], v = i => {const q = Math.floor(i / m); return [K[i - q * m][0] + q, K[i - q * m][1] + q * D];}; return p => {const f = Math.floor(p), u = p - f; let i = 0; while (i < m - 1 && u >= K[i + 1][0]) i++; const [a, b, c, d] = [v(i - 1), v(i), v(i + 1), v(i + 2)], h = c[0] - b[0], k = (u - b[0]) / h, m1 = (c[1] - a[1]) / (c[0] - a[0]) * h, m2 = (d[1] - b[1]) / (d[0] - b[0]) * h, k2 = k * k, k3 = k2 * k; return (2 * k3 - 3 * k2 + 1) * b[1] + (k3 - 2 * k2 + k) * m1 + (3 * k2 - 2 * k3) * c[1] + (k3 - k2) * m2;};};
// ---------- correr ----------
// fase 0 = el pie toca; .1 = el peso encima y la rodilla cede; .27 = empuja con la punta; .5 = talón al glúteo; .72 = rodilla arriba; .88 = la pierna se estira
const DESP = .27, MUSLO = ciclo([[0, 31], [.1, 13], [.27, -31], [.38, -24], [.5, 8], [.62, 50], [.74, 76], [.87, 55], [1, 31]]), RODI = ciclo([[0, 15], [.1, 37], [.19, 24], [.27, 9], [.38, 62], [.5, 116], [.62, 112], [.74, 88], [.87, 36], [1, 15]]), PIE = ciclo([[0, 101], [.07, 90], [.18, 84], [.27, 34], [.38, 8], [.5, 0], [.62, 42], [.74, 86], [.87, 108], [1, 101]]);
const pierna = p => {const m = MUSLO(p), r = Math.max(0, RODI(p)); return [m, m - r, PIE(p)];};
const planta = p => {const [a, b, f] = pierna(p), t = add(add([0, 0], rad(a), 66), rad(b), 64), q = add(t, rad(f), 20); return Math.max(t[1], q[1]) + 9;};
const apoyoX = p => {const [a, b] = pierna(p); return add(add([0, 0], rad(a), 66), rad(b), 64)[0];};
/** Altura de la cadera: con un pie en el suelo manda ese pie; en el aire, una parábola entre el despegue y la caída. */
const cadera = (p, salto = 15) => {const u = mod(p, .5); if (u <= DESP) return planta(u); const s = (u - DESP) / (.5 - DESP); return lerp(planta(DESP), planta(0), s) + 4 * salto * s * (1 - s);};
/** Unidades de suelo por zancada completa (dos pisadas), para que el pie apoyado no patine. */
const PASO = (apoyoX(.02) - apoyoX(.25)) / .23;
const BRA = ciclo([[0, -58], [.22, -20], [.5, 48], [.74, -4], [1, -58]]), COD = ciclo([[0, 84], [.22, 70], [.5, 112], [.74, 80], [1, 84]]);
/** p = fase; o.lean inclinación, o.f = fuerza (1 a tope, .6 cansado), o.salto. */
const correr = (p, o = {}) => {
  const f = o.f ?? 1, c2 = Math.cos(TAU * 2 * (p - .1)), brazo = q => {const a = BRA(q) * lerp(.7, 1, f), k = COD(q); return {a: [a, a + k]};};
  const J = solve({hip: [0, -cadera(p, (o.salto ?? 15) * f)], lean: rad((o.lean ?? 15) + 3.4 * c2), tilt: rad((o.tilt ?? -9) - 5 * Math.cos(TAU * 2 * (p - .2))), lN: {a: pierna(p)}, lF: {a: pierna(p + .5)}, aN: o.aN || brazo(p), aF: o.aF || brazo(p + .5)});
  return J;
};
// ---------- crol ----------
// brazo y antebrazo por separado (0 = hacia los pies, 90 = hacia el fondo, 180 = por delante, −90 = hacia el cielo)
// 0 = la mano entra; .3 = tira por debajo; .52 = sale por la cadera; .52–1 = el codo va alto y el antebrazo cuelga hasta volver delante
const HUM = ciclo([[0, 181], [.13, 168], [.3, 112], [.44, 44], [.54, 0], [.64, -46], [.76, -92], [.88, -142], [1, -179]]), ANT = ciclo([[0, 172], [.13, 132], [.3, 74], [.44, 24], [.54, 12], [.64, 48], [.76, 104], [.88, 156], [1, 172]]);
const brazada = (s0, u) => {const v = mod(u, 1), a = rad(HUM(v)), e = add(s0, a, 54 * (1 - .16 * Math.sin(Math.PI * cl((v - .54) / .46)))); return [e, add(e, rad(ANT(v)), 50)];};
/** p = ciclos de brazada; respira cada dos. */
const crol = p => {
  const gi = Math.sin(TAU * (p + .06)), pat = f => {const s = Math.sin(TAU * 3 * p + f), r = Math.max(0, Math.sin(TAU * 3 * p + f + 1.2)); return {a: [3 + 13 * s, 3 + 13 * s - 6 - 24 * r, 90]};}, aire = mod(p, 2) > 1 ? Math.exp(-Math.pow((mod(p, 1) - .62) / .17, 2)) : 0;
  const J = solve({hip: [0, -138], lean: rad(3 + 3 * gi), tilt: rad(-13 - 20 * aire + 5 * Math.sin(TAU * 2 * p)), lN: pat(0), lF: pat(Math.PI), aN: {a: [0, 0]}, aF: {a: [0, 0]}});
  const des = (q, k) => [q[0] - 7 * k, q[1] - 5 * k]; J.aN = brazada(des(J.s0, gi), p); J.aF = brazada(des(J.s0, -gi), p + .5); for (const q of [J.lN, J.lF]) q[2] = Math.atan2(q[1][0] - q[0][0], q[1][1] - q[0][1]) + rad(12); return J;
};
module.exports = {ciclo, correr, cadera, PASO, DESP, crol, pierna};
