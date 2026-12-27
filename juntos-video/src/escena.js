// Herramientas de puesta en escena: actores iluminados, globos, cámara y destellos.
const n = require('./nucleo'); const {W, H, TAU, INK, cl, out, hash, box, rr, line, txt, rg, rad} = n;
const {LUZ, iluminar} = require('./luz');
const GY = 1290; // altura del suelo en pantalla
/** Pinta un actor en su propia capa, iluminado por los focos de la escena, y lo coloca con sombra y, si toca, reflejo. */
const actor = (c, x, gy, S, dibuja, o = {}) => {
  iluminar(c, {x, gy, S, caja: o.caja && [x + o.caja[0] * S, gy + o.caja[1] * S, o.caja[2] * S, o.caja[3] * S], tinte: o.luz, sombra: o.sombra ?? .5, reflejo: o.reflejo, proyecta: o.sombra === 0 ? 0 : o.proyecta, pared: o.pared}, q => {q.translate(x, gy); q.scale(S * (o.flip ? -1 : 1), S); if (o.rot) q.rotate(o.rot); dibuja(q);});
};
const globo = (c, s, x, y, tipX, tipY, k, ver) => {if (k <= 0) return; const ls = s.split('\n'); c.save(); c.translate(tipX, tipY); c.scale(k, k); c.translate(-tipX, -tipY); c.font = '600 43px "Inter Display"'; const w = Math.max(...ls.map(l => c.measureText(l).width)) + 66, h = ls.length * 54 + 42; c.globalAlpha = cl(k * 1.5); c.shadowColor = 'rgba(0,0,0,.45)'; c.shadowBlur = 26; c.shadowOffsetY = 8; rr(c, x - w / 2, y - h / 2, w, h, 22); c.fillStyle = '#0c0c13'; c.fill(); c.shadowColor = 'transparent'; c.lineWidth = 2.6; c.strokeStyle = 'rgba(255,250,240,.75)'; c.stroke(); const bx = Math.min(x + w / 2 - 46, Math.max(x - w / 2 + 46, tipX)); for (const q of [2.5, 0]) {c.beginPath(); c.moveTo(bx - 17, y + h / 2 - q); c.lineTo(tipX, tipY); c.lineTo(bx + 17, y + h / 2 - q); if (q) {c.fillStyle = '#0c0c13'; c.fill();} else c.stroke();} if (ver !== undefined) {c.font = '600 43px "Inter Display"'; txt(c, s.slice(0, ver), x - c.measureText(s).width / 2, y + 1, 43, '#fdfaf3', {al: 'left'});} else ls.forEach((l, i) => txt(c, l, x, y + (i - (ls.length - 1) / 2) * 54 + 1, 43, '#fdfaf3')); c.restore();};
const cam = (c, z, fx, fy, tx = W / 2, ty = 960) => {c.translate(tx, ty); c.scale(z, z); c.translate(-fx, -fy);};
const golpe = (c, x, y, t, r0, r1) => {const a = cl(t / .2); if (a >= 1) return; for (let i = 0; i < 14; i++) {const g = i * TAU / 14 + .2, k = out(0, 1, a), q = r0 + (r1 - r0) * k, l = (r1 - r0) * .4 * (1 - a) * (.6 + .6 * hash(i, 2)); line(c, [[x + Math.cos(g) * q, y + Math.sin(g) * q], [x + Math.cos(g) * (q + l), y + Math.sin(g) * (q + l)]], 11 * (1 - a) + 2, `rgba(255,248,228,${.95 * (1 - a)})`);}};
const cartel = (c, x, y, w, h, s, bg, fg, size, lw = 5) => {box(c, x, y, w, h, 9, bg, lw); txt(c, s, x + w / 2, y + h / 2 + 1, size, fg, {w: 800, ls: 1.5});};
const foco = (x, y, rgb, i, o = {}) => ({p: [x, y], rgb, i, ...o});
module.exports = {GY, LUZ, iluminar, actor, globo, cam, golpe, cartel, foco};
