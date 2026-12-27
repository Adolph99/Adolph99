// Núcleo: matemáticas, figura articulada, ciclo de carrera y coletas.
// Unidades de figura: cabeza de radio 34, talla ≈ 300. +x = hacia delante, y negativa = arriba, suelo en y = 0.
const {createCanvas} = require('@napi-rs/canvas');
const W = 1080, H = 1920, TAU = Math.PI * 2, INK = '#11111b';
const B = .6545, D = 10.42; // pulso de la música y segundo exacto de la explosión
const beat = n => D + n * B;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => {const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k);};
const out = (a, b, x) => 1 - Math.pow(1 - cl((x - a) / (b - a)), 3);
const inn = (a, b, x) => Math.pow(cl((x - a) / (b - a)), 3);
const back = (a, b, x, s = 2.2) => {const k = cl((x - a) / (b - a)) - 1; return 1 + k * k * ((s + 1) * k + s);};
const mod = (a, n) => ((a % n) + n) % n;
const hash = (i, s = 0) => {const v = Math.sin(i * 127.1 + s * 311.7 + 7.3) * 43758.5453; return v - Math.floor(v);};
const kick = t => t < D || t > beat(24) ? 0 : Math.exp(-mod(t - D, B) * 11);
const rad = d => d * Math.PI / 180;
const dir = a => [Math.sin(a), Math.cos(a)];
const add = (p, a, l) => [p[0] + Math.sin(a) * l, p[1] + Math.cos(a) * l];
const mix2 = (p, q, k) => [lerp(p[0], q[0], k), lerp(p[1], q[1], k)];

// Pasada en seco: averigua dónde quedaría la cabeza de ella sin pintar nada, para poder clavarla en un punto.
const SECO = {on: false, hd: null, p: null, cam: null};
const nada = new Proxy(function () {}, {get: (t, k) => k === Symbol.toPrimitive ? () => 0 : nada, set: () => true, apply: () => nada});
// ---------- dibujo ----------
const cache = new Map();
/** Lienzo que se pinta una sola vez. */
const layer = (key, w, h, fn) => {let c = cache.get(key); if (!c) {c = createCanvas(w, h); fn(c.getContext('2d'), w, h); cache.set(key, c);} return c;};
/** Capa que se repite en horizontal y se desplaza x píxeles hacia la izquierda. */
const tile = (c, key, w, h, y, x, fn) => {if (SECO.on) return; const l = layer(key, w, h, fn); let o = -mod(x, w); const m = 260; o -= w * Math.ceil((o + m) / w > 0 ? (o + m) / w : 0); for (; o < W + m; o += w) c.drawImage(l, o, y, w + 1.5, h);};
const lg = (c, x0, y0, x1, y1, st) => {const g = c.createLinearGradient(x0, y0, x1, y1); st.forEach(([k, s]) => g.addColorStop(k, s)); return g;};
const rg = (c, x, y, r, st, r0 = 0) => {const g = c.createRadialGradient(x, y, r0, x, y, r); st.forEach(([k, s]) => g.addColorStop(k, s)); return g;};
const glow = (c, x, y, r, rgb, a = 1, op = 'screen') => {c.save(); c.globalCompositeOperation = op; c.fillStyle = rg(c, x, y, r, [[0, `rgba(${rgb},${a})`], [.35, `rgba(${rgb},${a * .42})`], [.7, `rgba(${rgb},${a * .1})`], [1, `rgba(${rgb},0)`]]); c.fillRect(x - r, y - r, 2 * r, 2 * r); c.restore();};
const rr = (c, x, y, w, h, r) => {c.beginPath(); c.roundRect(x, y, w, h, r);};
const box = (c, x, y, w, h, r, fill, lw = 5, ink = INK) => {rr(c, x, y, w, h, r); c.fillStyle = fill; c.fill(); if (lw) {c.lineWidth = lw; c.strokeStyle = ink; c.stroke();}};
const poly = (c, pts, fill, lw = 0, ink = INK) => {c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.closePath(); if (fill) {c.fillStyle = fill; c.fill();} if (lw) {c.lineJoin = 'round'; c.lineWidth = lw; c.strokeStyle = ink; c.stroke();}};
const line = (c, pts, w, col) => {c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.lineCap = 'round'; c.lineJoin = 'round'; c.lineWidth = w; c.strokeStyle = col; c.stroke();};
const circ = (c, x, y, r, fill, lw = 0, ink = INK) => {c.beginPath(); c.arc(x, y, r, 0, TAU); if (fill) {c.fillStyle = fill; c.fill();} if (lw) {c.lineWidth = lw; c.strokeStyle = ink; c.stroke();}};
const ell = (c, x, y, a, b, fill, rot = 0) => {c.beginPath(); c.ellipse(x, y, a, b, rot, 0, TAU); c.fillStyle = fill; c.fill();};
const txt = (c, s, x, y, size, col, o = {}) => {c.save(); c.font = `${o.w || 600} ${size}px "${o.f || 'Inter Display'}"`; c.textAlign = o.al || 'center'; c.textBaseline = 'middle'; c.fillStyle = col; if (o.ls) c.letterSpacing = o.ls + 'px'; c.fillText(s, x, y); c.restore();};

// ---------- figura ----------
const TH = 66, SH = 64, UA = 54, FA = 50, TOR = 90, NK = 43;
const shade = (hex, k) => {const n = parseInt(hex.slice(1), 16), f = v => Math.round(cl(k < 0 ? v * (1 + k) : v + (255 - v) * k, 0, 255)); return '#' + ((1 << 24) + (f(n >> 16) << 16) + (f(n >> 8 & 255) << 8) + f(n & 255)).toString(16).slice(1);};
/** Mezcla dos colores. */
const mezcla = (a, b, k) => {const p = parseInt(a.slice(1), 16), q = parseInt(b.slice(1), 16), f = s => Math.round(lerp(p >> s & 255, q >> s & 255, k)); return '#' + ((1 << 24) + (f(16) << 16) + (f(8) << 8) + f(0)).toString(16).slice(1);};
/** Color del pelo según la edad: −1 = joven (castaño vivo), 0 = adulta, 1 = mayor (canoso). */
const colorPelo = e => e < 0 ? mezcla(HAIR, '#8a4520', -e) : mezcla(HAIR, '#7c706b', .6 * e);
const ik = (a, b, l1, l2, s) => {let dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1e-6; const m = (l1 + l2) * .999; if (d > m) {dx *= m / d; dy *= m / d; d = m; b = [a[0] + dx, a[1] + dy];} const k = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - k * k)); return [[a[0] + dx / d * k + s * dy / d * h, a[1] + dy / d * k - s * dx / d * h], b];};
const GR = 180 / Math.PI, ang = (p, q) => Math.atan2(q[0] - p[0], q[1] - p[1]) * GR, norm = a => mod(a + 180, 360) - 180;
/** De las dos soluciones de un miembro, la que dobla en el sentido humano (sg = 1 codo, -1 rodilla). */
const doblaBien = (a, b, l1, l2, sg) => {const u = ik(a, b, l1, l2, 1), v = ik(a, b, l1, l2, -1), f = q => sg * norm(ang(q[0], q[1]) - ang(a, q[0])); return f(u) >= f(v) ? u : v;};
/** Convierte una pose en articulaciones. Piernas: {a:[muslo,espinilla,pie]} en grados o {p:[x,y],ft}. Brazos: {a:[brazo,antebrazo]} o {h:[x,y],s}. */
const solve = P => {
  const hip = P.hip, l = P.lean || 0, sh = [hip[0] + Math.sin(l) * TOR, hip[1] - Math.cos(l) * TOR];
  const hl = l * .55 + (P.tilt || 0), hd = [sh[0] + Math.sin(hl) * NK, sh[1] - Math.cos(hl) * NK];
  const pie = (sp, ft) => rad(sp + cl(norm(ft - sp), 52, 138));
  const leg = q => {if (q.a) {const m = cl(q.a[0], -38, 125), e = m - cl(m - q.a[1], 0, 145), k = add(hip, rad(m), TH), f = add(k, rad(e), SH); return [k, f, pie(e, q.a[2] ?? 90)];} const [k, f] = doblaBien(hip, q.p, TH, SH, -1); return [k, f, pie(ang(k, f), q.ft ?? 90)];};
  const s0 = [sh[0], sh[1] + 9];
  const arm = q => {if (q.a) {const h = cl(q.a[0] < -90 ? q.a[0] + 360 : q.a[0], -62, 192), f = h + cl(norm(q.a[1] - q.a[0]), 0, 148), e = add(s0, rad(h), UA); return [e, add(e, rad(f), FA)];} return doblaBien(s0, q.h, UA, FA, 1);};
  return {hip, sh, s0, hd, ha: P.look ?? hl * .7, lN: leg(P.lN), lF: leg(P.lF), aN: arm(P.aN), aF: arm(P.aF)};
};
const mixJ = (a, b, k) => {const o = {}; for (const n of ['hip', 'sh', 's0', 'hd', 'ha', 'lN', 'lF', 'aN', 'aF']) o[n] = typeof a[n] === 'number' ? lerp(a[n], b[n], k) : a[n].map((v, i) => typeof v === 'number' ? lerp(v, b[n][i], k) : mix2(v, b[n][i], k)); return o;};

// ciclo de carrera medido sobre el original: 14 claves por zancada completa (un pulso)
const KT = [2, -10, -22, -26, -18, -10, 8, 34, 54, 61, 62, 52, 36, 17], KS = [-7, -24, -45, -66, -98, -112, -104, -76, -22, 38, 58, 50, 31, 9], KF = [90, 84, 62, 22, -20, -30, -20, 4, 60, 122, 140, 134, 118, 98];
const cyc = (K, p) => {const n = K.length, x = mod(p, 1) * n, i = Math.floor(x), f = x - i, g = j => K[mod(i + j, n)], a = g(-1), b = g(0), c = g(1), d = g(2); return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)));};
const legA = p => [cyc(KT, p), cyc(KS, p), cyc(KF, p)];
const depth = p => {const a = legA(p), f = add(add([0, 0], rad(a[0]), TH), rad(a[1]), SH), t = add(f, rad(a[2]), 20); return Math.max(f[1], t[1]) + 9;};
const HIPT = (() => {const n = 280, raw = [...Array(n)].map((_, i) => Math.max(depth(i / n), depth(i / n + .5))); const o = raw.map((_, i) => {let s = 0, w = 0; for (let j = -34; j <= 34; j++) {const g = Math.exp(-j * j / 420); s += g * raw[mod(i + j, n)]; w += g;} return s / w;}); const gap = Math.max(...raw.map((v, i) => (mod(i, 140) < 34 || mod(i, 140) > 126) ? v - o[i] : -99)); return o.map(v => v + Math.max(0, gap - 1));})();
const hipH = p => {const x = mod(p, 1) * 280, i = Math.floor(x); return lerp(HIPT[i], HIPT[(i + 1) % 280], x - i);};
/** Pose de carrera; p = fase (1 = zancada completa, dos apoyos). */
const run = (p, o = {}) => {
  const c = Math.cos(TAU * (p - 3 / 14)), k = o.arm ?? 1, A = q => {const u = 4 + 50 * q * k; return {a: [u, u + 82 + 26 * q]};};
  return {hip: [o.x || 0, -hipH(p)], lean: rad(o.lean ?? 17) + rad(2) * Math.sin(TAU * 2 * p), tilt: rad(o.tilt ?? -6) + rad(2.5) * Math.sin(TAU * 2 * p + 1), lN: {a: legA(p)}, lF: {a: legA(p + .5)}, aN: o.aN || A(c), aF: o.aF || A(-c)};
};
/** Rapidez del suelo (unidades de figura por segundo) para que el pie apoyado no patine. */
const VEL = (() => {const x = p => {const a = legA(p); return add(add([0, 0], rad(a[0]), TH), rad(a[1]), SH)[0];}; return (x(13.2 / 14) - x(2 / 14)) / (2.8 / 14 * B);})();
const fase = t => (t - D) / B + .93; // el pie cae con cada golpe de bombo

// ---------- coletas ----------
const RED = '#f2382a', REDD = '#a81a1c', HAIR = '#573221', HAIRL = '#8f573a';
/** Curva de un mechón. w(t) = viento 0..1; la orden viaja de la raíz a la punta, por eso da latigazo al arrancar. */
const mechon = (x, y, len, t, w, ph, o = {}) => {
  const N = 22, pts = [[x, y]], f = (o.f ?? 1) / B, sw = o.sway ?? 1, am = o.amp ?? 1;
  for (let i = 0; i < N; i++) {
    const u = (i + .5) / N, ww = cl(w(t - u * .17), 0, 1.25), sv = Math.min(1, ww);
    const hang = (o.hang ?? .2) + (o.abre || 0) * (.6 + .5 * u) + sw * (.05 + .13 * u) * Math.sin(1.9 * t - u * 1.7 + ph) + (o.pull ? o.pull(t - u * .12) * (.5 + u) : 0);
    const stream = 1.62 + (o.up ?? 0) - .12 * u + .1 * Math.sin(1.3 * t + ph);
    const a = 1 - Math.pow(1 - sv, 1.6);
    const rip = am * ww * ((.17 + .62 * u) * Math.sin(TAU * (u * 1.12 - f * t) + ph) + (.05 + .16 * u) * Math.sin(TAU * (u * 2.05 - 1.63 * f * t) + ph * 1.9) + .1 * u * Math.sin(TAU * (u * .8 - 2 * f * t) + 1.1));
    const q = lerp(hang, stream, a) + rip, l = len / N, p = pts[i]; pts.push([p[0] - Math.sin(q) * l, p[1] + Math.cos(q) * l]);
  }
  return pts;
};
const tubo = (c, pts, wf, extra, col) => {c.lineCap = 'round'; c.lineJoin = 'round'; for (let i = 0; i < pts.length - 1; i++) {const u = (i + .5) / (pts.length - 1); c.beginPath(); c.moveTo(...pts[i]); c.lineTo(...pts[i + 1]); c.lineWidth = wf(u) + extra; c.strokeStyle = typeof col === 'function' ? col(u) : col; c.stroke();}};
/** Una coleta: tres mechones que comparten raíz + lazo rojo de dos cintas que giran como seda. */
const coleta = (c, x, y, t, w, o = {}) => {
  const L = o.len ?? 104, ph = o.ph ?? 0, far = o.far, sil = o.sil, E = Math.max(0, o.edad || 0), Y = Math.max(0, -(o.edad || 0)), pelo = colorPelo(o.edad || 0), hc = sil || (far ? shade(pelo, -.35) : pelo), M = [[.95, 0, 17], [.82, .85, 13], [.86, -.75, 13]].map(([k, d, wd]) => ({p: mechon(x, y, L * k, t, w, ph + d, o), f: u => wd * (1 + .2 * Y) * (.55 + .75 * Math.sin(Math.PI * Math.pow(u, .55))) * (1 - .82 * Math.pow(u, 2.6))}));
  const cinta = (k, d, wd) => ({p: mechon(x, y, L * k, t, w, ph + d, {...o, amp: (o.amp ?? 1) * 1.1, abre: .1 * Math.sign(d)}), d, f: u => wd * (.42 + .58 * Math.abs(Math.cos(TAU * (u * 1.05 - .9 * t / B) + d))) * (1 - .25 * u), s: u => {const q = Math.cos(TAU * (u * 1.05 - .9 * t / B) + d); return far ? shade(q > 0 ? '#c42b22' : '#7d1316', -.12) : q > .35 ? '#ff5140' : q > 0 ? RED : REDD;}});
  const C = far ? [cinta(1.02, 1.9, 9)] : [cinta(1.06, 2.2, 10), cinta(.94, -1.7, 10)];
  if (!sil) for (const m of M) tubo(c, m.p, m.f, 8, INK);
  M.forEach((m, i) => tubo(c, m.p, m.f, 0, i === 1 && E && !sil ? mezcla(hc, far ? '#8f8986' : '#bdb6b2', .7 * E) : hc));
  if (!sil && !far) for (const [m, k] of [[M[0], -.22], [M[0], .25], [M[1], 0], [M[2], .1]]) {const q = m.p.map((p, i) => {const n = m.p[Math.min(i + 1, m.p.length - 1)], b = m.p[Math.max(0, i - 1)], dx = n[0] - b[0], dy = n[1] - b[1], l = Math.hypot(dx, dy) || 1, u = i / (m.p.length - 1); return [p[0] - dy / l * m.f(u) * k, p[1] + dx / l * m.f(u) * k];}).slice(3, 18); line(c, q, 1.7 + .7 * E, Y ? mezcla(HAIRL, '#d08a4c', Y) : mezcla(HAIRL, '#d8d2ce', E));}
  for (const r of C) {if (!sil) tubo(c, r.p, r.f, 6.5, INK); tubo(c, r.p, r.f, 0, sil ? o.silr || RED : r.s);}
  // lazo
  const kn = sil ? o.silr || RED : far ? '#b5261f' : RED;
  for (const s of [-1, 1]) {c.save(); c.translate(x, y); c.rotate(s * 1.0 - .35); c.beginPath(); c.ellipse(0, -9, 5.6, 9.5, 0, 0, TAU); c.fillStyle = kn; c.fill(); if (!sil) {c.lineWidth = 3.4; c.strokeStyle = INK; c.stroke();} c.restore();}
  circ(c, x, y, 7, kn, sil ? 0 : 3.4);
};

const limb = (c, pts, w, col, sil) => {if (!sil) line(c, pts, w + 9, INK); line(c, pts, w, sil || shade(col, -.17)); if (!sil) line(c, pts.map(p => [p[0] + 1.6, p[1] - 1.6]), w * .62, col);};
/** Dibuja la figura. L = vestuario; o = {t, w(viento), front(c,J), mid(c,J)}. */
const fig = (c, J, L, o = {}) => {
  if (SECO.on) {if (L.heroe) SECO.hd = J.hd; return;} const {t = 0, w = () => 0, sil} = o, S = L.skin || '#fdfdff', far = h => shade(h, -.3), top = L.top, sl = L.sleeve || S;
  const C = module.exports.C, kb = L.br || 1, piel = L.piernas === 'piel', q0 = {gira: .1, m: 1, s: L.ms || 1}; J.mN = C.enMano(J.aN[0], J.aN[1], o.mN, {...q0, col: S}); J.mF = C.enMano(J.aF[0], J.aF[1], o.mF, {...q0, col: '#cfd0dc'});
  const leg = (q, f) => {const lc = f ? far(L.legs) : L.legs; C.pierna(c, [J.hip, q[0], mix2(q[0], q[1], .97)], lc, {sil, piel, k: L.pk, comba: 1.6}); C.zapato(c, q[1], q[2], f ? shade(L.shoe || '#ffffff', -.26) : L.shoe || '#ffffff', sil, L.sole || '#d9473a');};
  const arm = (q, f, fase) => {C.brazo(c, J.s0, q[0], f ? J.mF : J.mN, f ? far(sl) : sl, kb, {sil, fase, piel: !L.sleeve, nace: !f && !sil && !L.chaleco && L.sleeve ? top : 0});};
  const hx = J.hd[0], hy = J.hd[1], hr = 34 * (L.hs || 1), at = (x, y) => {const s = Math.sin(J.ha), k = Math.cos(J.ha), z = L.hs || 1; return [hx + (x * k - y * s) * z, hy + (x * s + y * k) * z];};
  if (o.behind) o.behind(c, J);
  if (L.tails) coleta(c, ...at(-15, -25), t, w, {ph: 2.7, far: true, up: .15, edad: L.edad, len: L.len ? L.len * .97 : 128, sil, silr: o.silr, ...o.hair});
  arm(J.aF, true); leg(J.lF, true);
  if (o.mid) o.mid(c, J);
  if (!sil && !o.headless) C.cuello(c, mix2(J.sh, J.hip, .04), mix2(J.sh, J.hd, .75), S, 15 * (L.br || 1));
  leg(J.lN, false); if (!sil) arm(J.aN, false, 'tinta'); C.torsoLado(c, J, TOR, top, {sil, panza: L.panza, k: L.tk}); const tr = [[J.sh[0], J.sh[1] + 4], J.hip];
  if (L.jersey && !sil) {const a = Math.atan2(tr[1][0] - tr[0][0], tr[1][1] - tr[0][1]); c.save(); c.translate(...tr[0]); c.rotate(-a); rr(c, -17, -17, 34, 34 + TOR, 17); c.clip(); c.fillStyle = L.jersey; c.fillRect(-20, 14, 40, 13); c.fillRect(-20, 70, 40, 40); circ(c, 1, 48, 14.5, '#fff'); txt(c, L.num || '7', 1, 49, 23, '#1b1b28', {w: 900}); c.restore();}
  if (L.apron && !sil) {const n = [Math.cos(Math.atan2(J.sh[0] - J.hip[0], J.hip[1] - J.sh[1])), Math.sin(Math.atan2(J.sh[0] - J.hip[0], J.hip[1] - J.sh[1]))], k = mix2(J.lN[0], J.lF[0], .5), fw = Math.max(J.lN[0][0], J.lF[0][0], J.hip[0] + 6), bw = Math.min(J.lN[0][0], J.hip[0] - 4), P = [[J.sh[0] + n[0] * 5, J.sh[1] + 14], [J.sh[0] + n[0] * 18, J.sh[1] + 18], [J.hip[0] + n[0] * 21, J.hip[1] - 4], [fw + 16, k[1] - 4], [bw - 13, k[1] + 2], [J.hip[0] - n[0] * 20, J.hip[1] - 12], [J.hip[0] - n[0] * 13, J.hip[1] - 24]]; poly(c, P, lg(c, P[4][0], 0, P[3][0], 0, [[0, shade(L.apron, -.16)], [.6, L.apron], [1, shade(L.apron, .12)]]), 5);}
  if (o.pre) o.pre(c, J);
  if (!sil) C.dentroLado(c, J, TOR, {panza: L.panza, k: L.tk}, () => {if (!o.headless) ell(c, hx, hy + 6, hr + 3, hr, 'rgba(24,20,58,.2)'); C.roce(c, J.s0, J.aN[0], J.mN, kb);}); // sombras de contacto
  if (o.brazoBajo) arm(J.aN, false); if (o.melena) o.melena(c, J); // el pelo y la barba caen por encima del hombro
  // cabeza
  if (o.headless) return;
  circ(c, hx, hy, hr, sil || S, sil ? 0 : 5);
  if (!sil) {
    c.save(); c.beginPath(); c.arc(hx, hy, hr - 2.2, 0, TAU); c.clip(); c.translate(hx, hy); c.rotate(J.ha); c.scale(L.hs || 1, L.hs || 1);
    c.fillStyle = 'rgba(70,72,120,.13)'; c.beginPath(); c.arc(-9, 5, 40, 0, TAU); c.arc(7, -5, 36, 0, TAU, true); c.fill();
    const ed = L.tails ? L.edad || 0 : 0, E = Math.max(0, ed), Y = Math.max(0, -ed), pelo = L.hair || colorPelo(ed); c.fillStyle = pelo; c.beginPath();
    if (L.cap) {const p = L.calva || 0, g = lerp(-18, -156, p) * Math.PI / 180; if (p < .02) {c.moveTo(40, -12); c.quadraticCurveTo(16, -15, 3, -9);} else {c.moveTo(48 * Math.cos(g), 48 * Math.sin(g)); c.quadraticCurveTo(lerp(16, -8, p), lerp(-15, -20, p), 3, -9);} c.lineTo(1, 1); c.quadraticCurveTo(-8, 2, -10, 10); c.quadraticCurveTo(L.nuca ? 0 : -12, 22, L.nuca ? 0 : -15, 36); c.lineTo(-46, 40); if (L.calva) c.arc(0, 0, 48, Math.PI, lerp(-18, -156, L.calva) * Math.PI / 180 + TAU); else {c.lineTo(-46, -46); c.lineTo(40, -46);}} else {c.moveTo(27, -30); c.quadraticCurveTo(12, -13, -10, -12); c.quadraticCurveTo(-17, 8, -25, 26); c.lineTo(-46, 24); c.lineTo(-46, -46); c.lineTo(27, -46);}
    c.closePath(); c.fill(); c.strokeStyle = shade(pelo, .16); c.lineWidth = 2; c.beginPath(); if (L.cap) {if (!(L.calva > .3)) c.arc(2, 8, 33, -2.3, -1.2);} else {c.moveTo(8, -27); c.quadraticCurveTo(-8, -26, -18, -20);} c.stroke();
    if (Y > 0) {c.fillStyle = pelo; c.beginPath(); c.moveTo(-14, -34); c.lineTo(36, -34); c.lineTo(36, -20); c.quadraticCurveTo(33, lerp(-22, -5, Y), 27, lerp(-22, -3, Y)); c.quadraticCurveTo(26, lerp(-22, -13, Y), 21, -18); c.quadraticCurveTo(20, lerp(-20, -7, Y), 13, lerp(-19, -6, Y)); c.quadraticCurveTo(10, -14, 2, -15); c.lineTo(-14, -14); c.fill();
      c.lineCap = 'round'; c.strokeStyle = `rgba(226,152,88,${.8 * Y})`; c.lineWidth = 2.2; for (const q of [[6, -29, 17, -26, 23, -17], [-4, -27, 6, -25, 13, -16]]) {c.beginPath(); c.moveTo(q[0], q[1]); c.quadraticCurveTo(q[2], q[3], q[4], q[5]); c.stroke();}
      c.fillStyle = `rgba(255,120,120,${.42 * Y})`; c.beginPath(); c.ellipse(15, 11, 8, 5, 0, 0, TAU); c.fill();}
    if (E > 0) {c.lineCap = 'round'; c.strokeStyle = `rgba(214,208,204,${.85 * E})`; c.lineWidth = 1.8; for (const q of [[22, -26, 2, -19, -20, -13], [12, -31, -8, -25, -22, -18], [-13, -8, -19, 6, -25, 19]]) {c.beginPath(); c.moveTo(q[0], q[1]); c.quadraticCurveTo(q[2], q[3], q[4], q[5]); c.stroke();}}
    c.restore();
    circ(c, hx, hy, hr, null, 5);
  }
  if (L.gorro) gorro(c, hx, hy, hr, J.ha, L.gorro);
  if (L.tails) coleta(c, ...at(-26, -10), t, w, {ph: 0, up: -.1, edad: L.edad, len: L.len || 134, sil, silr: o.silr, ...o.hair});
  if (o.front) o.front(c, J);
  if (!o.brazoBajo) arm(J.aN, false);
  if (o.over) o.over(c, J);
};
const gorro = (c, x, y, r, a, col) => {c.save(); c.translate(x, y); c.rotate(a); c.scale(r / 34, r / 34); circ(c, -2, -40, 7.5, '#fff', 4); c.beginPath(); c.arc(0, 0, 36, Math.PI * 1.02, Math.PI * 1.98); c.closePath(); c.fillStyle = lg(c, -36, 0, 36, 0, [[0, shade(col, -.2)], [.6, col], [1, shade(col, .15)]]); c.fill(); c.lineWidth = 4.5; c.strokeStyle = INK; c.stroke(); rr(c, -39, -13, 78, 13, 6.5); c.fillStyle = col; c.fill(); c.stroke(); c.restore();};
/** Niño a la espalda, sujeto con un rebozo. Úsalo dentro de `pre`. */
const alaespalda = (c, J, t, k = 0) => {
  const a = Math.atan2(J.sh[0] - J.hip[0], J.hip[1] - J.sh[1]); c.save(); c.translate(J.sh[0], J.sh[1]); c.rotate(a);
  limb(c, [[-31, 26], [-33, 66]], 30, '#f5b02e'); // cuerpo
  limb(c, [[-30, 74], [6, 80], [2, 108]], 15, '#5566a8'); line(c, [[2, 110], [12, 112]], 17, INK); line(c, [[2, 110], [12, 112]], 10, '#fff');
  const by = 6 + k; circ(c, -37, by, 25, '#fdfdff', 4.5); gorro(c, -37, by, 25, -.12, '#f5b02e');
  // rebozo cruzado
  for (const [w, col] of [[19, INK], [12, '#d9473a'], [3, '#f07a5c']]) line(c, [[16, 8], [-8, 40], [-46, 66]], w, col);
  for (const [w, col] of [[19, INK], [12, '#d9473a'], [3, '#f07a5c']]) line(c, [[-46, 66], [-10, 72], [17, 62]], w, col);
  limb(c, [[-28, 30], [0, 22], [16, 26]], 12, '#f5b02e'); circ(c, 19, 27, 7, '#fff', 3.5);
  c.restore();
};
module.exports = {SECO, nada, mezcla, createCanvas, W, H, TAU, INK, B, D, beat, cl, lerp, ss, out, inn, back, mod, hash, kick, rad, dir, add, mix2, layer, tile, lg, rg, glow, rr, box, poly, line, circ, ell, txt, shade, ik, ang, norm, solve, mixJ, run, hipH, VEL, fase, mechon, tubo, coleta, limb, fig, gorro, alaespalda, RED, REDD, HAIR, HAIRL, TOR, NK};
module.exports.C = require('./cuerpo')(module.exports);
