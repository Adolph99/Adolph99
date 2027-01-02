import {VOZ} from './tiempos.js';
const s = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const CLAVE = /^(quiero|sabes|harías|oírte|pasaje|segundo|atrás|miraría|callé|adiós|mañana|última)$/i;
const SUB = VOZ.flatMap(([a, b, c, x]) => { const p = x.split(' | '); if (p.length < 2) return [[a, b, c, x]]; const n = p[0].length / (p[0].length + p[1].length), m = a + (b - a) * n; return [[a, m, c, p[0]], [m, b, c + m - a, p[1]]]; });
const SIN = [0]; // el título lleva su propio rótulo
function lineas(g, ws, max) { const L = [[]]; let w = 0; const e = g.measureText(' ').width; for (const p of ws) { const a = p.w + e; if (w + a > max && L.at(-1).length) { L.push([]); w = 0; } L.at(-1).push(p); w += a; } if (L.length > 1) { const u = L.at(-1), v = L.at(-2); const an = (l) => l.reduce((q, p) => q + p.w + e, 0); while (v.length > 1 && an(u) + v.at(-1).w + e < an(v) - v.at(-1).w * .5) u.unshift(v.pop()); } return L; }
export function textos(g, W, H, t) {
  const k = W / 1080; g.save(); g.scale(k, k); g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  // título
  const a = s(.7, 1.6, t) * (1 - s(3.0, 3.75, t)); if (a > 0) { g.globalAlpha = a; g.textAlign = 'center'; g.fillStyle = '#fff4e2'; g.shadowColor = 'rgba(5,8,24,.75)'; g.shadowBlur = 34 * k; g.font = '400 58px Fraunces'; g.fillText('la última', 540, 1470); g.font = 'italic 500 138px Fraunces'; g.fillText('palabra', 540, 1590 - 6 * s(.7, 3.8, t)); g.textAlign = 'left'; }
  SUB.forEach(([o0, o1, v0, txt], i) => { if (SIN.includes(i)) return; const d = o1 - o0 - .12, sig = SUB[i + 1]?.[2] ?? 1e9, fin = Math.min(v0 + d + .55, sig - .04), al = 1 - s(fin - .22, fin, t); if (t < v0 - .05 || al <= 0 || t > fin) return;
    const F = (c) => `${c ? 'italic 600' : '500'} 62px Fraunces`, ws = txt.split(' ').map((x) => { const c = CLAVE.test(x.replace(/[«».,]/g, '')); g.font = F(c); return {x, c, w: g.measureText(x).width}; }); g.font = F(false); const e = g.measureText(' ').width, L = lineas(g, ws, 800);
    const tot = ws.reduce((q, p) => q + p.x.length + 1, 0); let n = 0, y = 1452 - (L.length - 1) * 39; for (const l of L) { let x = 540 - (l.reduce((q, p) => q + p.w + e, 0) - e) / 2; for (const p of l) { const t0 = v0 + .04 + n / tot * d; n += p.x.length + 1; const q = s(t0 - .08, t0 + .20, t); g.globalAlpha = q * al; g.font = F(p.c); g.fillStyle = p.c ? '#ffc98a' : '#fff8ee'; g.shadowColor = 'rgba(4,6,18,.85)'; g.shadowBlur = 26 * k; g.lineJoin = 'round'; g.lineWidth = 7; g.strokeStyle = 'rgba(12,12,34,.62)'; g.strokeText(p.x, x, y + (1 - q) * 8); g.shadowBlur = 5 * k; g.fillText(p.x, x, y + (1 - q) * 8); x += p.w + e; } y += 78; }
  });
  g.restore();
}
