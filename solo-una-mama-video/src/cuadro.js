// Compone un cuadro: muestras de desenfoque de movimiento, destellos, resplandor, viñeta y grano.
const {createCanvas, W, H, cl, ss, kick, hash, layer, lg, rg, D} = require('./nucleo'); const {ESC} = require('./escenas');
const tmp = createCanvas(W, H), ct = tmp.getContext('2d'), ac = createCanvas(W, H), ca = ac.getContext('2d'), sm = createCanvas(W / 8, H / 8), cs = sm.getContext('2d'), sm2 = createCanvas(W / 8, H / 8), c2 = sm2.getContext('2d');
const FPS = 30, DUR = 38.6;
const grano = i => layer('grano' + i, 540, 960, c => {const d = c.createImageData(540, 960); for (let k = 0; k < d.data.length; k += 4) {const v = 128 + (Math.random() + Math.random() - 1) * 120; d.data[k] = d.data[k + 1] = d.data[k + 2] = v; d.data[k + 3] = 255;} c.putImageData(d, 0, 0);});
const vin = () => layer('vin', W, H, c => {c.fillStyle = lg(c, 0, 0, 0, H, [[0, 'rgba(0,0,0,.62)'], [.2, 'rgba(0,0,0,.18)'], [.34, 'rgba(0,0,0,0)'], [.7, 'rgba(0,0,0,0)'], [.86, 'rgba(0,0,0,.3)'], [1, 'rgba(0,0,0,.72)']]); c.fillRect(0, 0, W, H); c.save(); c.translate(W / 2, 960); c.scale(1, 1.5); c.fillStyle = rg(c, 0, 0, 860, [[0, 'rgba(0,0,0,0)'], [.6, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,.6)']]); c.fillRect(-700, -900, 1400, 1800); c.restore();});
/** nivel: 1 = calidad final; <1 = menos muestras para pruebas. */
const cuadro = (f, nivel = 1) => {
  const T = (f + .5) / FPS, e = ESC.find(s => T >= s.a && T < s.b) || ESC[ESC.length - 1], N = Math.max(1, Math.round(e.N * nivel)), sh = .46 / FPS;
  for (let i = 0; i < N; i++) {
    const t = Math.min(e.b - 1e-4, Math.max(e.a, T + ((i + .5) / N - .5) * sh)), k = e.golpe && e.k ? kick(t) : 0; ct.save(); ct.globalAlpha = 1; ct.globalCompositeOperation = 'source-over'; ct.fillStyle = '#000'; ct.fillRect(0, 0, W, H);
    if (e.k) {const z = 1.012 + .016 * k, a = t - e.a, w = Math.exp(-a * 16) * 46; ct.translate(W / 2 + w, 1000 + 7 * k); ct.scale(z, z); ct.translate(-W / 2, -1000);}
    e.f(ct, t); ct.restore(); ca.globalAlpha = 1 / (i + 1); ca.drawImage(tmp, 0, 0);
  }
  ca.globalAlpha = 1;
  // resplandor: sólo las luces altas
  cs.globalCompositeOperation = 'copy'; cs.imageSmoothingQuality = 'high'; cs.filter = 'none'; cs.drawImage(ac, 0, 0, W / 8, H / 8); cs.globalCompositeOperation = 'multiply'; cs.drawImage(sm, 0, 0); c2.globalCompositeOperation = 'copy'; c2.filter = 'blur(7px)'; c2.drawImage(sm, 0, 0); c2.filter = 'none';
  ca.save(); ca.imageSmoothingQuality = 'high'; ca.globalCompositeOperation = 'screen'; ca.globalAlpha = .34; ca.drawImage(sm2, 0, 0, W, H); ca.restore();
  ca.drawImage(vin(), 0, 0);
  const a = T - e.a; if (e.golpe) {const g = e.golpe * Math.exp(-a * (e.golpe === 1 ? 11 : 20)); if (g > .01) {ca.fillStyle = `rgba(255,246,228,${cl(g)})`; ca.fillRect(0, 0, W, H);}}
  if (T > 5.03 && T < 5.4) {ca.fillStyle = `rgba(255,246,228,${.8 * Math.exp(-(T - 5.03) * 15)})`; ca.fillRect(0, 0, W, H);} if (T >= 4.13 && T < 4.6) {ca.fillStyle = `rgba(255,226,190,${1 - ss(4.1, 4.5, T)})`; ca.fillRect(0, 0, W, H);} if (T > 3.95 && T < 4.13) {ca.fillStyle = `rgba(255,226,190,${ss(3.93, 4.14, T)})`; ca.fillRect(0, 0, W, H);}
  let n = 0; if (e.ent) n = 1 - ss(0, e.ent, a); if (e.sal) n = Math.max(n, ss(e.sal[0], e.sal[1], T)); if (T > 36.6) n = Math.max(n, ss(36.6, 38.3, T)); if (T < .1) n = Math.max(n, 0); if (n > 0) {ca.fillStyle = `rgba(0,0,0,${n})`; ca.fillRect(0, 0, W, H);}
  ca.save(); ca.globalCompositeOperation = 'overlay'; ca.globalAlpha = .06; ca.drawImage(grano(f % 5), 0, 0, W, H); ca.restore();
  return ac;
};
module.exports = {cuadro, FPS, DUR, W, H};
