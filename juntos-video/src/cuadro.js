// Compone un cuadro: muestras de desenfoque de movimiento, destellos, resplandor, viñeta y grano.
const {nuevo} = require('./luz'), {LAT, sacude, createCanvas, W, H, cl, ss, layer, lg, rg, D} = require('./nucleo'); const {ESC, LUZ} = require('./escenas'); 
const tmp = createCanvas(W, H), ct = tmp.getContext('2d'), ac = createCanvas(W, H), ca = ac.getContext('2d'), sm = createCanvas(W / 8, H / 8), cs = sm.getContext('2d'), sm2 = createCanvas(W / 8, H / 8), c2 = sm2.getContext('2d');
const FPS = +(process.env.FPS || 60), DUR = 47.6;
const grano = i => layer('grano' + i, 540, 960, c => {const d = c.createImageData(540, 960); for (let k = 0; k < d.data.length; k += 4) {const v = 128 + (Math.random() + Math.random() - 1) * 120; d.data[k] = d.data[k + 1] = d.data[k + 2] = v; d.data[k + 3] = 255;} c.putImageData(d, 0, 0);});
const vin = () => layer('vin', W, H, c => {c.fillStyle = lg(c, 0, 0, 0, H, [[0, 'rgba(0,0,0,.62)'], [.2, 'rgba(0,0,0,.18)'], [.34, 'rgba(0,0,0,0)'], [.7, 'rgba(0,0,0,0)'], [.86, 'rgba(0,0,0,.3)'], [1, 'rgba(0,0,0,.72)']]); c.fillRect(0, 0, W, H); c.save(); c.translate(W / 2, 960); c.scale(1, 1.5); c.fillStyle = rg(c, 0, 0, 860, [[0, 'rgba(0,0,0,0)'], [.6, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,.6)']]); c.fillRect(-700, -900, 1400, 1800); c.restore();});
/** Oscuridad alrededor de la zona iluminada y haces de luz con polvo en el aire. */
const ambiente = (c, L, t) => {
  if (L.foso) {const [x, y, rgb, f] = L.foso, q = rgb.split(',').map(v => Math.round(255 - (255 - v) * f * .9)); c.save(); c.globalCompositeOperation = 'multiply'; c.translate(x, y); c.scale(1, 1.25); c.fillStyle = rg(c, 0, 0, 980, [[0, '#fff'], [.3, '#fff'], [.62, `rgb(${q.map(v => Math.round((v + 255) / 2))})`], [1, `rgb(${q})`]]); c.fillRect(-1200, -1200, 2400, 2700); c.restore();}
  if (L.haz) {const {p, a, rgb, abre, n, f} = L.haz; cs.save(); cs.globalCompositeOperation = 'copy'; cs.fillStyle = 'rgba(0,0,0,0)'; cs.fillRect(0, 0, W / 8, H / 8); cs.globalCompositeOperation = 'lighter'; cs.scale(1 / 8, 1 / 8);
    for (let i = 0; i < n; i++) {const u = a + ((i + .5) / n - .5) * abre + .05 * Math.sin(t * .5 + i * 2.1), w = abre / n * (.22 + .2 * Math.sin(i * 4.7 + t * .35)), k = f * (.55 + .45 * Math.sin(i * 2.9 + t * .8)); if (k <= 0) continue; cs.fillStyle = rg(cs, p[0], p[1], 1050, [[0, `rgba(${rgb},${k})`], [.45, `rgba(${rgb},${k * .45})`], [1, `rgba(${rgb},0)`]]); cs.beginPath(); cs.moveTo(...p); cs.lineTo(p[0] + Math.cos(u - w) * 1300, p[1] + Math.sin(u - w) * 1300); cs.lineTo(p[0] + Math.cos(u + w) * 1300, p[1] + Math.sin(u + w) * 1300); cs.fill();} cs.restore();
    c2.globalCompositeOperation = 'copy'; c2.filter = 'blur(2.5px)'; c2.drawImage(sm, 0, 0); c2.filter = 'none'; c.save(); c.imageSmoothingQuality = 'high'; c.globalCompositeOperation = 'screen'; c.drawImage(sm2, 0, 0, W, H); c.restore();}
};
/** Etalonaje: curva de contraste en S con sombras y luces teñidas por separado. */
const tablas = new Map();
const tabla = tono => {const k = JSON.stringify(tono); let T = tablas.get(k); if (!T) {T = [0, 1, 2].map(ch => Uint8ClampedArray.from({length: 256}, (_, i) => {const v = i / 255, s = v * v * (3 - 2 * v), y = v + (s - v) * .42; return 255 * y + tono[0][ch] * Math.pow(1 - v, 2) * Math.min(1, v * 9) + tono[1][ch] * v * v * (1 - .55 * v);})); tablas.set(k, T);} return T;};
const etalonar = (c, tono) => {const im = c.getImageData(0, 0, W, H), d = im.data, [r, g, b] = tabla(tono); for (let i = 0; i < d.length; i += 4) {d[i] = r[d[i]]; d[i + 1] = g[d[i + 1]]; d[i + 2] = b[d[i + 2]];} c.putImageData(im, 0, 0);};
/** La imagen late con la canción: cada pulso empuja la cámara y enciende un poco el cuadro, tanto como golpea de verdad (tools/pulsos.py). */
const PUL = require('./pulsos.json'), late = t => {let i = -1; while (i + 1 < PUL.length && PUL[i + 1][0] <= t + .004) i++; if (i < 0) return [0, 1]; const [t0, w] = PUL[i]; return [Math.pow(w, 1.35) * Math.exp(-(t - t0) * 7), i % 2 ? 1 : -1, t - t0];};
/** nivel: 1 = calidad final; <1 = menos muestras para pruebas. */
const cuadro = (f, nivel = 1) => {
  const T = (f + .5) / FPS, e = ESC.find(s => T >= s.a && T < s.b) || ESC[ESC.length - 1], N = Math.max(1, Math.round(e.N * .7 * nivel)), sh = .5 / Math.max(60, FPS);
  for (let i = 0; i < N; i++) {
    const t = Math.min(e.b - 1e-4, Math.max(e.a, T + ((i + .5) / N - .5) * sh)); ct.save(); ct.globalAlpha = 1; ct.globalCompositeOperation = 'source-over'; ct.fillStyle = '#000'; ct.fillRect(0, 0, W, H);
    LUZ.aire = LUZ.suelo = null; Object.assign(LUZ, e.luces(t)); nuevo(); const [w, s, a0] = late(t); LAT.w = w; if (w > .004) {const m = e.k === 'E3' ? .45 : 1, g = a0 * 6.283; ct.translate(502 + s * m * w * 27 * Math.sin(g * 8 + .9), 930 + m * w * 34 * Math.cos(g * 7.1)); ct.scale(1 + .085 * w, 1 + .085 * w); ct.rotate(.013 * s * m * w * Math.cos(g * 5.2)); ct.translate(-502, -930);} if (e.sac) sacude(ct, t, e.sac); e.f(ct, t); ct.restore(); ca.globalAlpha = 1 / (i + 1); ca.drawImage(tmp, 0, 0);
  }
  ca.globalAlpha = 1; const L = e.luces(Math.min(e.b - 1e-4, Math.max(e.a, T))); ambiente(ca, L, T);
  // resplandor: sólo las luces altas
  cs.globalCompositeOperation = 'copy'; cs.imageSmoothingQuality = 'high'; cs.filter = 'none'; cs.drawImage(ac, 0, 0, W / 8, H / 8); cs.globalCompositeOperation = 'multiply'; cs.drawImage(sm, 0, 0); c2.globalCompositeOperation = 'copy'; c2.filter = 'blur(9px)'; c2.drawImage(sm, 0, 0); c2.filter = 'none';
  ca.save(); ca.imageSmoothingQuality = 'high'; ca.globalCompositeOperation = 'screen'; ca.globalAlpha = .34; ca.drawImage(sm2, 0, 0, W, H); ca.restore();
  c2.globalCompositeOperation = 'copy'; c2.filter = 'blur(2.6px)'; c2.drawImage(sm, 0, 0); c2.filter = 'none'; ca.save(); ca.imageSmoothingQuality = 'high'; ca.globalCompositeOperation = 'screen'; ca.globalAlpha = .16; ca.drawImage(sm2, 0, 0, W, H); ca.restore(); // halo corto
  if (L.tono) etalonar(ca, L.tono);
  ca.save(); ca.globalAlpha = Math.min(1, (L.vin ?? .5) * .55 + .5); ca.drawImage(vin(), 0, 0); ca.restore();
  {const w = late(T)[0]; if (w > .02) {ca.save(); ca.globalCompositeOperation = 'soft-light'; ca.fillStyle = `rgba(255,250,235,${.5 * w})`; ca.fillRect(0, 0, W, H); ca.restore();}}
  const a = T - e.a; if (e.golpe) {const g = e.golpe * Math.exp(-a * (e.golpe === 1 ? 11 : 20)); if (g > .01) {ca.fillStyle = `rgba(255,246,228,${cl(g)})`; ca.fillRect(0, 0, W, H);}}
  let n = 0; if (e.ent) n = 1 - ss(0, e.ent, a); if (e.sal) n = Math.max(n, ss(e.sal[0], e.sal[1], T)); n = Math.max(n, ss(DUR - 1.7, DUR - .45, T)); if (n > 0) {ca.fillStyle = `rgba(0,0,0,${n})`; ca.fillRect(0, 0, W, H);}
  ca.save(); ca.globalCompositeOperation = 'overlay'; ca.globalAlpha = .06; ca.drawImage(grano((f >> 1) % 5), 0, 0, W, H); ca.restore();
  return ac;
};
module.exports = {cuadro, FPS, DUR, W, H};
