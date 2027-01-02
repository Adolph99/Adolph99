// Subtítulos palabra a palabra (al ritmo de la frase) y los mensajes que Leo no llega a decir.
import {F, K} from './tiempos.js'; import {rr, txt} from './pantallas.js';
const s = (a, b, x) => {x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x);};
/** El resaltado (*…*) puede seguir en la línea siguiente. */
const lineas = q => {let on = false; return q.split('|').map(l => {const r = []; let esp = true; l.split('*').forEach((p, i) => {if (i) on = !on; if (!p) return; p.trim().split(' ').forEach((w, j) => {if (w) r.push({x: w, c: on, pega: !j && !esp && !p.startsWith(' ')});}); esp = p.endsWith(' ');}); return r;});};
const SUB = F.map(([a, b, x]) => [a, b, lineas(x)]);
const CX = 510, CY = 1272, TAM = 64, ALTO = 80;
const CALLADO = [[43.1, 262, 440, '«Te amo»'], [43.5, 775, 560, '«Quédate»'], [43.85, 265, 1010, '«No te vayas»'], [44.15, 712, 1110, '«Me voy contigo»']];
export function textos(g, W, H, t) {
  const k = W / 1080; g.save(); g.scale(k, k); g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  const som = g.createLinearGradient(0, 820, 0, 1920); for (let i = 0; i <= 12; i++) som.addColorStop(i / 12, `rgba(6,7,20,${(.50 * s(0, .62, i / 12)).toFixed(3)})`); g.fillStyle = som; g.fillRect(0, 820, 1080, 1100);
  // todo lo que no dice
  for (const [a, x, y, tx] of CALLADO) {const o = s(a * K, a * K + .35, t) * (1 - s(44.85 * K, 45.2 * K, t)); if (o <= 0) continue; const cae = 46 * s(44.8 * K, 45.25 * K, t); g.globalAlpha = .92 * o; g.font = 'italic 600 56px Fraunces'; g.textAlign = 'center'; g.shadowColor = 'rgba(4,6,18,.8)'; g.shadowBlur = 26 * k; g.lineJoin = 'round'; g.lineWidth = 8; g.strokeStyle = 'rgba(12,12,34,.75)'; g.strokeText(tx, x, y + cae + 5 * Math.sin(t * 1.6 + x)); g.fillStyle = '#ffe3bd'; g.fillText(tx, x, y + cae + 5 * Math.sin(t * 1.6 + x)); g.textAlign = 'left'; g.shadowBlur = 0;}
  for (const [i, [a, b, L]] of SUB.entries()) {
    const fin = Math.min(b + .22, (SUB[i + 1]?.[0] ?? 1e9) - .07); if (t < a - .1 || t > fin) continue; const al = 1 - s(fin - .22, fin, t), d = (b - a) * .72, F0 = c => `${c ? 'italic 600' : '500'} ${TAM}px Fraunces`; let tot = 0; for (const l of L) for (const p of l) {g.font = F0(p.c); p.w = g.measureText(p.x).width; tot += p.x.length + 1;}
    g.font = F0(false); const e = g.measureText(' ').width, ancho = l => l.reduce((q, p, i) => q + p.w + (i && !p.pega ? e : 0), 0); const z = Math.min(1, 800 / Math.max(...L.map(ancho))); let n = 0, y = CY - (L.length - 1) * ALTO / 2;
    for (const l of L) {let x = -ancho(l) / 2; g.save(); g.translate(CX, y); g.scale(z, z); l.forEach((p, i) => {if (i && !p.pega) x += e; const t0 = a + n / tot * d; n += p.x.length + 1; const q = s(t0 - .08, t0 + .2, t); g.globalAlpha = q * al; g.font = F0(p.c); g.fillStyle = p.c ? '#ffc98a' : '#fff8ee'; g.shadowColor = 'rgba(4,6,18,.9)'; g.shadowBlur = 28 * k; g.lineJoin = 'round'; g.lineWidth = 8; g.strokeStyle = 'rgba(12,12,34,.72)'; g.strokeText(p.x, x, (1 - q) * 8); g.shadowBlur = 5 * k; g.fillText(p.x, x, (1 - q) * 8); x += p.w;}); g.restore(); y += ALTO;}
  }
  g.restore();
}
