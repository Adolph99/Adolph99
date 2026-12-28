// Anatomía: brazos y piernas con volumen, manos con palma y dedos, torsos con hombros fundidos, cuello y zapatos.
// Ángulos en radianes con 0 = hacia abajo y π/2 = hacia +x (como dir() del núcleo).
module.exports = n => {
  const {INK, TAU, cl, lerp, ss, mix2, mezcla, shade, line, circ, ell, poly} = n, PIEL = '#fdfdff';
  // curva suave que pasa por todas las medidas, sin escalones
  const curva = K => u => {let i = 0; while (i < K.length - 2 && u > K[i + 1][0]) i++; const p = j => K[Math.max(0, Math.min(K.length - 1, j))], m = j => (p(j + 1)[1] - p(j - 1)[1]) / ((p(j + 1)[0] - p(j - 1)[0]) || 1), [a, y0] = K[i], [b, y1] = K[i + 1], h = b - a, k = cl((u - a) / h), k2 = k * k, k3 = k2 * k; return (2 * k3 - 3 * k2 + 1) * y0 + (k3 - 2 * k2 + k) * h * m(i) + (3 * k2 - 2 * k3) * y1 + (k3 - k2) * h * m(i + 1);};
  // anchos medidos a lo largo del miembro: hombro, bíceps, codo, antebrazo, muñeca / cadera, muslo, rodilla, pantorrilla, tobillo
  const BRAZO = curva([[0, 20], [.2, 21.5], [.5, 17.5], [.64, 18.5], [1, 12.5]]), PIERNA = curva([[0, 27], [.2, 26], [.5, 20.5], [.66, 21], [1, 16.5]]), DESNUDA = curva([[0, 22], [.2, 21.5], [.5, 16], [.66, 17.5], [1, 10.5]]);
  /** Eje de un miembro de tres puntos: la articulación se redondea, y comba (gemelo) desplaza la masa hacia un lado. */
  const eje = (a, b, d, r = 8, comba = 0) => {
    const l1 = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, l2 = Math.hypot(d[0] - b[0], d[1] - b[1]) || 1, p = mix2(b, a, Math.min(.45, r / l1)), q = mix2(b, d, Math.min(.45, r / l2)), P = [];
    for (let i = 0; i <= 16; i++) P.push(mix2(a, p, i / 16)); for (let i = 1; i < 9; i++) {const k = i / 9; P.push(mix2(mix2(p, b, k), mix2(b, q, k), k));} for (let i = 0; i <= 18; i++) P.push(mix2(q, d, i / 18));
    if (comba) {const nx = -(d[1] - b[1]) / l2, ny = (d[0] - b[0]) / l2; for (let i = 25; i < P.length; i++) {const k = Math.sin(Math.PI * Math.pow((i - 24) / (P.length - 24), .7)); P[i] = [P[i][0] + nx * comba * k, P[i][1] + ny * comba * k];}}
    let s = 0; const U = [0]; for (let i = 1; i < P.length; i++) {s += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); U.push(s);} return {P, U: U.map(u => u / (s || 1))};
  };
  const traza = (c, {P, U}, f, mas, col, dx = 0, dy = 0, k = 1) => {c.lineCap = 'round'; const fc = typeof col === 'function', fm = typeof mas === 'function'; if (!fc) c.strokeStyle = col; for (let i = 0; i < P.length - 1; i++) {const u = (U[i] + U[i + 1]) / 2, ex = fm ? mas(u) : mas, w = f(u) * k + ex; if (w <= .3 || fm && ex < .5) continue; if (fc) c.strokeStyle = col(u); c.beginPath(); c.moveTo(P[i][0] + dx, P[i][1] + dy); c.lineTo(P[i + 1][0] + dx, P[i + 1][1] + dy); c.lineWidth = w; c.stroke();}};
  /** Miembro con volumen. pts = [raíz, articulación, extremo]; W = perfil de anchos; k = grosor. */
  const miembro = (c, pts, W, k, col, o = {}) => {
    const e = eje(...pts, o.r, o.comba), f = u => W(u) * k; if (o.sil) return traza(c, e, f, 0, o.sil); if (o.fase === 'tinta') return traza(c, e, f, 9, INK);
    // nace: la línea aparece poco a poco desde la axila, y el color sale del propio torso
    const osc = shade(col, -.15), de = o.nace, tono = (q, u) => mezcla(de, q, ss(.04, .42, u)); if (o.fase === 'cose') return traza(c, e, u => f(u) * (1 - ss(.05, .34, u)), 0, u => tono(col, u));
    traza(c, e, f, de && !o.entero ? u => 9 * ss(.03, .3, u) : 9, INK); traza(c, e, f, 0, de ? u => tono(osc, u) : osc); traza(c, e, f, 0, de ? u => tono(col, u) : col, 1.5, -1.5, .7);
    const [a, b, d] = pts, x1 = b[0] - a[0], y1 = b[1] - a[1], x2 = d[0] - b[0], y2 = d[1] - b[1], cr = (x1 * y2 - y1 * x2) / ((Math.hypot(x1, y1) || 1) * (Math.hypot(x2, y2) || 1));
    if (o.tela !== 0 && Math.abs(cr) > .5) {const s = Math.sign(cr), m = mix2(a, d, .5), l = Math.hypot(m[0] - b[0], m[1] - b[1]) || 1, ux = (m[0] - b[0]) / l, uy = (m[1] - b[1]) / l, w = f(.5) / 2; c.beginPath(); c.moveTo(b[0] + ux * w * 1.02 - uy * w * .3, b[1] + uy * w * 1.02 + ux * w * .3); c.quadraticCurveTo(b[0] + ux * w * .3, b[1] + uy * w * .3, b[0] + ux * w * .25 + uy * w * .55, b[1] + uy * w * .25 - ux * w * .55); c.lineCap = 'round'; c.lineWidth = 2; c.strokeStyle = shade(col, -.27); c.stroke();}
    if (o.puno) {const i = e.P.length - 4, [p, q] = [e.P[i], e.P[i + 3]], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, w = f(.97) / 2, nx = -(q[1] - p[1]) / l, ny = (q[0] - p[0]) / l, x = lerp(p[0], q[0], .35), y = lerp(p[1], q[1], .35); line(c, [[x - nx * w, y - ny * w], [x + nx * w, y + ny * w]], 2.4, shade(col, -.36));}
  };

  // ---------- manos ----------
  // Marco propio: origen en el centro de la palma, dedos hacia +y, pulgar hacia +x. Cada dedo: base, punta, grosor.
  const DEDOS = {
    rel: {d: [[5.4, 5, 6.2, 13.6, 5.1], [1.9, 6, 2.9, 16, 5.3], [-1.8, 6, -.7, 15.2, 5.2], [-5.4, 4.5, -4, 12, 4.7]], p: [5.6, -4, 10.2, 5, 5.2]},
    abi: {d: [[5.8, 5, 9.4, 16.4, 5.2], [2, 6, 3, 20, 5.4], [-2, 6, -3.8, 18.8, 5.3], [-5.9, 4.5, -10.2, 13.6, 4.7]], p: [5, -4.5, 14, 2.6, 5.6]},
    jun: {d: [[5.6, 5, 5.8, 16.4, 5.1], [1.9, 6, 2, 19, 5.3], [-1.8, 6, -1.9, 18, 5.2], [-5.5, 4.5, -5.6, 14, 4.7]], p: [5.6, -5, 10.6, 5.5, 5.2]},
    pu: {d: [[6, 2, 6.2, 7, 5.6], [2, 3, 2.1, 8.6, 5.8], [-2.1, 3, -2.1, 8.4, 5.7], [-6, 2, -6, 6.6, 5.2]], p: [7, -4.5, 9.4, 3.4, 5.4]},
  };
  const palma = c => {c.beginPath(); c.moveTo(-5.4, -11); c.lineTo(5.4, -11); c.quadraticCurveTo(8.6, -6, 8.8, 0); c.quadraticCurveTo(9, 5, 7.6, 7); c.quadraticCurveTo(0, 9.4, -7.4, 6.4); c.quadraticCurveTo(-9, 4, -8.8, -.6); c.quadraticCurveTo(-8.4, -6, -5.4, -11); c.closePath();};
  const trazos = (c, D, sin, mas, col) => {c.lineCap = 'round'; c.strokeStyle = col; for (const [a, b, d, e, w] of sin === 'pulgar' ? D.d : sin === 'dedos' ? [D.p] : [...D.d, D.p]) {c.beginPath(); c.moveTo(a, b); c.lineTo(d, e); c.lineWidth = w + mas; c.stroke();}};
  /** Mano. a = dirección de los dedos; m = 1/-1 lado del pulgar; t = rel | abi | jun | pu; o: s, col, solo ('dedos'|'pulgar' por delante de lo que agarra), sombra, borde. */
  const mano = (c, x, y, a, t = 'rel', m = 1, o = {}) => {
    const D = DEDOS[t] || DEDOS.rel, col = o.col || PIEL, w = o.borde ?? 4.4, s = o.s || 1; c.save(); c.translate(x, y); c.rotate(-a); c.scale(s * m, s); c.lineJoin = 'round';
    if (o.sil) {palma(c); c.fillStyle = o.sil; c.fill(); trazos(c, D, 0, o.mas || 0, o.sil); c.restore(); return;}
    if (o.sombra) {c.save(); c.globalAlpha *= .2; c.translate(1.6 * m, 2.6); palma(c); c.fillStyle = INK; c.fill(); trazos(c, D, 0, w + 1, INK); c.restore();}
    if (o.solo) {const q = o.solo === 'pulgar' ? 'dedos' : 'pulgar'; trazos(c, D, q, w, INK); trazos(c, D, q, 0, col); c.restore(); return;}
    palma(c); c.lineWidth = w; c.strokeStyle = INK; c.stroke(); trazos(c, D, 0, w, INK); palma(c); c.fillStyle = col; c.fill(); trazos(c, D, 0, 0, col);
    c.fillStyle = 'rgba(70,72,120,.14)'; c.beginPath(); c.moveTo(-5.4, -10); c.quadraticCurveTo(-9.6, -3, -8, 6); c.lineTo(-4.6, 6); c.quadraticCurveTo(-6, -3, -1, -10); c.fill();
    c.lineCap = 'round'; c.strokeStyle = o.raya || 'rgba(17,17,27,.78)'; c.lineWidth = Math.min(1.7, w * .42); for (let i = 0; i < 3; i++) {const p = D.d[i], q = D.d[i + 1], b = t === 'pu' ? .1 : .3, k = t === 'abi' ? .32 : t === 'pu' ? 1.15 : .92; c.beginPath(); c.moveTo((p[0] + q[0]) / 2, lerp((p[1] + q[1]) / 2, (p[3] + q[3]) / 2, b - .3)); c.lineTo(lerp((p[0] + q[0]) / 2, (p[2] + q[2]) / 2, k), lerp((p[1] + q[1]) / 2, (p[3] + q[3]) / 2, k)); c.stroke();}
    c.beginPath(); c.moveTo(6.2, -5.6); c.quadraticCurveTo(5.4, -.6, 7.4, 3.4); c.stroke(); c.restore();
  };
  /** Dónde va la mano de un brazo [codo, centro de la palma]; o = {t, a (grados), m, s}. */
  const enMano = (e, T, o, def) => {const f = Math.atan2(T[0] - e[0], T[1] - e[1]), q = typeof o === 'string' ? {t: o} : o || {}, a = q.a === undefined ? f + def.gira : n.rad(q.a); return {x: T[0], y: T[1], a, t: q.t === undefined ? 'rel' : q.t, m: q.m || (typeof def.m === 'function' ? def.m(a) : def.m), s: q.s || def.s || 1, col: def.col};};
  const muneca = h => [h.x - Math.sin(h.a) * 10.5 * h.s, h.y - Math.cos(h.a) * 10.5 * h.s];
  const pinta = (c, h, o = {}) => mano(c, h.x, h.y, o.a === undefined ? h.a : n.rad(o.a), o.t || h.t || 'rel', o.m || h.m, {s: h.s, col: h.col, ...o});
  /** Brazo entero. raiz, codo, h = mano (de enMano). */
  const brazo = (c, raiz, codo, h, col, k = 1, o = {}) => {const p = muneca(h), piel = !!o.piel, pts = [raiz, codo, mix2(p, codo, .06)]; if (o.fase) return miembro(c, pts, BRAZO, k, col, {...o, r: 7}); if (!o.sil && h.t) line(c, [mix2(codo, p, .8), [h.x, h.y]], 9.5 * h.s + 4.4, INK); miembro(c, pts, BRAZO, k, col, {sil: o.sil, nace: o.nace, entero: o.entero, puno: !piel, tela: piel ? 0 : 1, r: 7}); if (h.t) o.sil ? mano(c, h.x, h.y, h.a, h.t, h.m, {s: h.s, sil: o.sil}) : pinta(c, h);};
  /** Sombra suave del brazo sobre lo que tiene detrás (llamar con el recorte ya puesto). */
  const roce = (c, raiz, codo, h, k = 1) => {const e = eje(raiz, codo, muneca(h), 7), P = e.P.slice(7).map(p => [p[0] + 2.6, p[1] + 5]); line(c, P, 25 * k, 'rgba(24,20,58,.17)');};

  // ---------- piernas y pies ----------
  const pierna = (c, pts, col, o = {}) => miembro(c, pts, o.piel ? DESNUDA : PIERNA, o.k || 1, col, {r: 9, comba: o.comba || 0, sil: o.sil, puno: !o.piel && !o.sil, tela: o.piel ? 0 : 1});
  /** Zapato de lado: f = tobillo, a = hacia dónde apunta el pie (π/2 = plano). */
  const zapato = (c, f, a, col, sil, suela) => {c.save(); c.translate(...f); c.rotate(Math.PI / 2 - a); c.beginPath(); c.moveTo(-9, -6); c.quadraticCurveTo(-12.5, 2, -10.5, 8); c.lineTo(23, 8); c.quadraticCurveTo(29.5, 6.5, 26, .5); c.quadraticCurveTo(22, -3.6, 14.5, -4); c.quadraticCurveTo(9.5, -5, 8.5, -9); c.closePath(); c.lineJoin = 'round'; if (!sil) {c.lineWidth = 9; c.strokeStyle = INK; c.stroke();} c.fillStyle = sil || col; c.fill(); if (!sil) {line(c, [[-8.6, 6.8], [24, 6.8]], 3.4, suela || shade(col, -.3)); line(c, [[11, -2.4], [14.5, 1.4]], 1.8, shade(col, -.32)); line(c, [[15.4, -2], [18.4, 1.4]], 1.8, shade(col, -.32));} c.restore();};
  /** Zapato de frente o desde atrás (talón). */
  const zapatoF = (c, x, y, s, col, esp, suela) => {c.save(); c.translate(x, y); c.scale(s, 1); c.beginPath(); if (esp) {c.moveTo(-8, -7); c.quadraticCurveTo(-10.5, 1, -10, 8.5); c.lineTo(11, 8.5); c.quadraticCurveTo(12, 1, 8, -7);} else {c.moveTo(-8, -6); c.quadraticCurveTo(-12.5, 1, -11.5, 9.5); c.quadraticCurveTo(1, 12.5, 16, 9.5); c.quadraticCurveTo(17.5, 0, 8.5, -6);} c.closePath(); c.lineJoin = 'round'; c.lineWidth = 9; c.strokeStyle = INK; c.stroke(); c.fillStyle = col; c.fill(); line(c, [[-9.6, 8], [esp ? 10 : 14.4, 8]], 3.2, suela || shade(col, -.3)); if (esp) line(c, [[1, -5], [1, 3]], 2, shade(col, -.32)); else {line(c, [[-3, -2], [6, -2]], 1.8, shade(col, -.32)); line(c, [[-3.5, 1.4], [7, 1.4]], 1.8, shade(col, -.32));} c.restore();};

  // ---------- torsos y cuello ----------
  const cuello = (c, a, b, piel, w = 15) => {line(c, [a, b], w + 9, INK); line(c, [a, b], w, piel); line(c, [mix2(a, b, .45), b], w * .9, 'rgba(70,72,120,.16)');};
  /** Contorno de perfil, en el marco del torso: origen en el hombro, +y hacia la cadera, +x hacia delante. */
  const sendaLado = (c, T, g = 0, k = 1) => {c.beginPath(); c.moveTo(-8 * k, -7); c.bezierCurveTo(-17 * k, -4, -21.5 * k, 12, -20 * k, 30); c.bezierCurveTo(-18.5 * k, 48, -14 * k, 56, -15 * k, T - 24); c.bezierCurveTo(-19.5 * k, T - 12, -19.5 * k, T + 4, -16 * k, T + 13); c.lineTo(17 * k, T + 12); c.bezierCurveTo(20 * k, T - 4, (18.5 + g) * k, T - 18, (17.5 + g) * k, T - 32); c.bezierCurveTo((18 + g * .5) * k, 44, 21.5 * k, 34, 20 * k, 20); c.bezierCurveTo(18.5 * k, 4, 14 * k, -5, 8 * k, -7); c.closePath();};
  const torsoLado = (c, J, T, top, o = {}) => {const a = Math.atan2(J.hip[0] - J.sh[0], J.hip[1] - J.sh[1]); c.save(); c.translate(...J.sh); c.rotate(-a); sendaLado(c, T, o.panza || 0, o.k || 1); c.lineJoin = 'round'; if (o.sil) {c.fillStyle = o.sil; c.fill(); c.restore(); return;} c.lineWidth = 9; c.strokeStyle = INK; c.stroke(); c.fillStyle = shade(top, -.13); c.fill(); c.save(); c.clip(); c.translate(4.5, -2); sendaLado(c, T, o.panza || 0, (o.k || 1) * .92); c.fillStyle = top; c.fill(); c.restore(); line(c, [[-13, T + 7], [14.5, T + 6]], 2, shade(top, -.3)); if (o.dentro) o.dentro(c); c.restore();};
  /** Torso de frente o de espaldas, con trapecios, deltoides, cintura y cadera. fem estrecha hombros y cintura. */
  const sendaF = (c, J, an, fem, sigue) => {const [x, y] = J.hip, [a, b] = J.sh, W = (fem ? 16 : 20) * an, C = (fem ? 22.5 : 21) * an; if (!sigue) c.beginPath(); c.moveTo(a - 8.5, b - 12); c.quadraticCurveTo(a - 12 * an, b - 5, a - 23 * an, b - 1.5); c.quadraticCurveTo(a - 32.5 * an, b + 2, a - 31.5 * an, b + 17); c.quadraticCurveTo(a - 27 * an, b + 32, a - 24.5 * an, b + 38); c.quadraticCurveTo(x - W, y - 34, x - W, y - 24); c.quadraticCurveTo(x - C, y - 10, x - C, y + 10); c.lineTo(x + C, y + 10); c.quadraticCurveTo(x + C, y - 10, x + W, y - 24); c.quadraticCurveTo(x + W, y - 34, a + 24.5 * an, b + 38); c.quadraticCurveTo(a + 27 * an, b + 32, a + 31.5 * an, b + 17); c.quadraticCurveTo(a + 32.5 * an, b + 2, a + 23 * an, b - 1.5); c.quadraticCurveTo(a + 12 * an, b - 5, a + 8.5, b - 12); c.closePath();};
  /** Ejecuta f solo dentro del torso. */
  const dentroF = (c, J, an, fem, f) => {c.save(); sendaF(c, J, an, fem); c.clip(); f(); c.restore();};
  /** Vuelve a pintar un brazo de frente cuando hay algo entre él y el cuerpo; la línea exterior solo se ve fuera del torso. */
  const brazoSobre = (c, J, an, fem, raiz, codo, h, col, k = 1) => {c.save(); c.beginPath(); c.rect(-900, -900, 1800, 1800); sendaF(c, J, an, fem, 1); c.clip('evenodd'); brazo(c, raiz, codo, h, col, k, {fase: 'tinta'}); c.restore(); brazo(c, raiz, codo, h, col, k, {nace: col});};
  const dentroLado = (c, J, T, o, f) => {const a = Math.atan2(J.hip[0] - J.sh[0], J.hip[1] - J.sh[1]); c.save(); c.translate(...J.sh); c.rotate(-a); sendaLado(c, T, o.panza || 0, o.k || 1); c.rotate(a); c.translate(-J.sh[0], -J.sh[1]); c.clip(); f(); c.restore();};
  const torsoF = (c, J, top, an, o = {}) => {const [a, b] = J.sh, [x, y] = J.hip; sendaF(c, J, an, o.fem); c.lineJoin = 'round'; c.lineWidth = 5; c.fillStyle = top; c.fill(); c.save(); c.clip(); c.fillStyle = shade(top, -.13); c.beginPath(); c.moveTo(a - 34 * an, b + 16); c.quadraticCurveTo(a - 16 * an, b + 50, x - 11 * an, y + 12); c.lineTo(x - 40, y + 12); c.fill(); if (o.esp) {line(c, [[a, b + 14], [x, y - 14]], 2.2, shade(top, -.16)); for (const s of [-1, 1]) {c.beginPath(); c.moveTo(a + s * 17 * an, b + 18); c.quadraticCurveTo(a + s * 8 * an, b + 30, a + s * 13 * an, b + 42); c.lineWidth = 2.2; c.strokeStyle = shade(top, -.2); c.stroke();}} c.restore(); sendaF(c, J, an, o.fem); c.lineWidth = 5; c.strokeStyle = INK; c.stroke();
    if (!o.esp) {c.beginPath(); c.moveTo(a - 9, b - 11); c.quadraticCurveTo(a, b + 7, a + 9, b - 11); c.closePath(); c.fillStyle = o.piel || PIEL; c.fill(); c.lineWidth = 3; c.stroke();} else line(c, [[a - 8, b - 9], [a, b - 6.5], [a + 8, b - 9]], 3.4, shade(top, -.24)); line(c, [[x - 18 * an, y + 5], [x + 18 * an, y + 5]], 2, shade(top, -.3));};

  // ---------- primeros planos ----------
  /** Mano grande con su manga. (x, y) = palma; a = dirección de los dedos en grados; b = hacia dónde se va el brazo, en grados; s = tamaño. */
  const manoGrande = (c, x, y, a, b, s, o = {}) => {
    const A = n.rad(a), Bz = n.rad(b), w = [x - Math.sin(A) * 10.5 * s, y - Math.cos(A) * 10.5 * s], L = o.largo || 1500, cod = [w[0] + Math.sin(Bz) * 3.4 * s, w[1] + Math.cos(Bz) * 3.4 * s], f = [cod[0] + Math.sin(Bz) * L, cod[1] + Math.cos(Bz) * L], col = o.manga || '#8cc0f0', nx = Math.cos(Bz), ny = -Math.sin(Bz), lw = o.lw || 13;
    const M = q => {c.beginPath(); c.moveTo(cod[0] - nx * (8.2 * s + q), cod[1] - ny * (8.2 * s + q)); c.quadraticCurveTo(lerp(cod[0], f[0], .16) - nx * (12.6 * s + q), lerp(cod[1], f[1], .16) - ny * (12.6 * s + q), f[0] - nx * (14 * s + q), f[1] - ny * (14 * s + q)); c.lineTo(f[0] + nx * (14 * s + q), f[1] + ny * (14 * s + q)); c.quadraticCurveTo(lerp(cod[0], f[0], .16) + nx * (11.6 * s + q), lerp(cod[1], f[1], .16) + ny * (11.6 * s + q), cod[0] + nx * (8.2 * s + q), cod[1] + ny * (8.2 * s + q)); c.closePath();};
    line(c, [cod, w, mix2(w, [x, y], .45)], 11 * s + 2 * lw, INK);
    mano(c, x, y, A, o.t || 'abi', o.m || 1, {s, col: o.col, borde: 2 * lw / s, raya: 'rgba(17,17,27,.85)', sombra: o.sombra ?? 1});
    line(c, [cod, w, mix2(w, [x, y], .5)], 11 * s, o.col || PIEL); {const g = [Math.sin(A), Math.cos(A)]; line(c, [[w[0] - Math.cos(A) * 2.4 * s, w[1] + Math.sin(A) * 2.4 * s], [w[0] + Math.cos(A) * 2.4 * s, w[1] - Math.sin(A) * 2.4 * s]], .55 * s, 'rgba(70,72,120,.3)');}
    c.save(); c.translate(x, y); c.rotate(-A); c.scale(s * (o.m || 1), s); c.lineCap = 'round'; if (o.dorso !== 0) {c.strokeStyle = 'rgba(70,72,120,.42)'; c.lineWidth = .7; const D = DEDOS[o.t || 'abi'].d; for (const [p, q, d, e] of D) for (const k of [.05, .56]) {const X = lerp(p, d, k), Y = lerp(q, e, k), g = Math.atan2(d - p, e - q), cx = Math.cos(g), sy = -Math.sin(g); c.beginPath(); c.moveTo(X - cx * 1.3, Y - sy * 1.3); c.quadraticCurveTo(X + Math.sin(g) * .7, Y + Math.cos(g) * .7, X + cx * 1.3, Y + sy * 1.3); c.stroke();} for (const [p, q, d, e, w2] of [...D, DEDOS[o.t || 'abi'].p]) {const g = Math.atan2(d - p, e - q); c.save(); c.translate(d, e); c.rotate(-g); c.beginPath(); c.ellipse(0, .5, w2 * .27, w2 * .34, 0, 0, TAU); c.fillStyle = 'rgba(255,190,200,.5)'; c.fill(); c.lineWidth = .4; c.strokeStyle = 'rgba(70,72,120,.4)'; c.stroke(); c.restore();}} c.restore();
    M(0); c.lineJoin = 'round'; c.lineWidth = lw * 2; c.strokeStyle = INK; c.stroke(); c.fillStyle = shade(col, -.15); c.fill(); c.save(); M(0); c.clip(); c.translate(nx * 2.4 * s, ny * 2.4 * s); M(-1.4 * s); c.fillStyle = col; c.fill(); c.restore();
    for (const k of [.9, 3.2]) {const p = [cod[0] + Math.sin(Bz) * k * s, cod[1] + Math.cos(Bz) * k * s], h = 8.4 + k * .28; line(c, [[p[0] - nx * h * s, p[1] - ny * h * s], [p[0] + nx * h * s, p[1] + ny * h * s]], k < 1 ? lw * 1.1 : lw * .5, k < 1 ? INK : shade(col, -.35));}
  };
  /** Huella de una manita: rechoncha, dedos hacia arriba. */
  const huella = (c, x, y, s, col, r = 0) => {c.save(); c.translate(x, y); c.rotate(r); mano(c, 0, 2 * s, Math.PI, 'abi', -1, {s: 1.18 * s, sil: col, mas: 1.1}); c.restore();};
  // ---------- el modelo sencillo, que es el que se usa ----------
  /** Brazo de cápsula con mano de bola. */
  const brazoB = (c, raiz, codo, h, col, k = 1) => {n.limb(c, [raiz, codo, [h.x, h.y]], 20 * k, col); if (h.t) circ(c, h.x, h.y, 11.5 * (h.s || 1), h.col || PIEL, 4);};
  const bola = (c, h) => circ(c, h.x, h.y, 11.5 * (h.s || 1), h.col || PIEL, 4);
  const zapatoB = (c, f, a, col, sil, suela) => {const h = [f[0] - Math.sin(a) * 4, f[1] - Math.cos(a) * 4], t = [f[0] + Math.sin(a) * 22, f[1] + Math.cos(a) * 22], m = [Math.cos(a), -Math.sin(a)]; line(c, [h, t], 25, INK); line(c, [h, t], 16, col); if (suela) line(c, [[h[0] - m[0] * 6, h[1] - m[1] * 6], [t[0] - m[0] * 6, t[1] - m[1] * 6]], 3.2, suela);};
  const dentroB = (c, J, T, o, f) => {const a = Math.atan2(J.hip[0] - J.sh[0], J.hip[1] - J.sh[1]), w = 17 * (o.k || 1); c.save(); c.translate(...J.sh); c.rotate(-a); n.rr(c, -w, 4 - w, 2 * w, T + 2 * w - 4, w); c.rotate(a); c.translate(-J.sh[0], -J.sh[1]); c.clip(); f(); c.restore();};
  return {zapatoDet: zapato, zapato: zapatoB, brazo: brazoB, pinta: bola, dentroLado: dentroB, miembro, mano, enMano, brazoSobre, roce, dentroF, pierna, zapatoF, cuello, torsoLado, torsoF, manoGrande, huella, muneca, BRAZO, DEDOS};
};
