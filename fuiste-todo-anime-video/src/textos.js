// Diálogos en pantalla, palabra a palabra, y las fotos instantáneas de los recuerdos. Todo dentro de x 86–918, y 346–1344.
import {F} from './tiempos.js'; import {PALABRAS} from './voz.js';
const s = (a, b, x) => {x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x);};
/** El resaltado (*…*) puede seguir en la línea siguiente. */
const lineas = q => {let on = false; return q.split('|').map(l => {const r = []; let esp = true; l.split('*').forEach((p, i) => {if (i) on = !on; if (!p) return; p.trim().split(' ').forEach((w, j) => {if (w) r.push({x: w, c: on, pega: !j && !esp && !p.startsWith(' ')});}); esp = p.endsWith(' ');}); return r;});};
const SUB = F.map(([a, b, x, p]) => [a, b, lineas(x), p]), CX = 502, CY = 1255, TAM = 72, ALTO = 90;
export function textos(g, W, H, t) {
  const k = W / 1080; g.save(); g.scale(k, k); g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  for (const [i, [a, b, L, piensa]] of SUB.entries()) {
    const fin = Math.min(b + .2, (SUB[i + 1]?.[0] ?? 1e9) - .05); if (t < a - .1 || t > fin) continue; const al = s(a - .1, a + .15, t) * (1 - s(fin - .2, fin, t));
    const som = g.createLinearGradient(0, 860, 0, 1920); for (let j = 0; j <= 12; j++) som.addColorStop(j / 12, `rgba(8,5,18,${(.55 * al * s(0, .55, j / 12)).toFixed(3)})`); g.fillStyle = som; g.fillRect(0, 860, 1080, 1060);
    const F0 = c => `${c ? 'italic 600' : piensa ? 'italic 500' : '500'} ${TAM}px Fraunces`; for (const l of L) for (const p of l) {g.font = F0(p.c); p.w = g.measureText(p.x).width;}
    g.font = F0(false); const e = g.measureText(' ').width, ancho = l => l.reduce((q, p, j) => q + p.w + (j && !p.pega ? e : 0), 0), z = Math.min(1, 800 / Math.max(...L.map(ancho))); let n = 0, y = CY - (L.length - 1) * ALTO / 2;
    for (const l of L) {let x = -ancho(l) / 2; g.save(); g.translate(CX, y); g.scale(z, z); l.forEach((p, j) => {if (j && !p.pega) x += e; const t0 = PALABRAS[i][n++]; const q = s(t0 - .08, t0 + .2, t); g.globalAlpha = q * al; g.font = F0(p.c); g.fillStyle = p.c ? '#ffc98a' : '#fff8ee'; g.shadowColor = 'rgba(8,5,18,.9)'; g.shadowBlur = 28 * k; g.lineJoin = 'round'; g.lineWidth = 8; g.strokeStyle = 'rgba(16,10,30,.72)'; g.strokeText(p.x, x, (1 - q) * 8); g.shadowBlur = 5 * k; g.fillText(p.x, x, (1 - q) * 8); x += p.w;}); g.restore(); y += ALTO;}
  }
  g.restore();
}
/** Dónde y cuándo: letra a mano, arriba de la zona segura. */
export const rotulo = (g, W, x, t, d, y = 412, cx = 502) => {d = Math.min(d, 2.7); const k = W / 1080, q = s(.12, .5, t) * (1 - s(d - .35, d - .05, t)); if (q <= 0) return; g.save(); g.scale(k, k); g.globalAlpha = q; g.font = '700 74px Caveat'; g.textAlign = 'center'; g.fillStyle = '#fff3dc'; g.shadowColor = 'rgba(8,5,18,.85)'; g.shadowBlur = 22 * k; for (let i = 0; i < 2; i++) g.fillText(x, cx, y - 8 * s(0, d, t)); g.restore();};
/** Fogonazo y foto que cae en pantalla; a = segundos desde el clic. */
export function instantanea(g, W, a, hoja, giro) {const k = W / 1080, e = 1 - Math.pow(1 - Math.min(1, a / .75), 3), w = 1120 + (700 - 1120) * e + 14 * a; g.save(); g.scale(k, k); g.translate(502, 850); g.rotate(giro * e); g.shadowColor = 'rgba(6,2,16,.6)'; g.shadowBlur = 50 * k; g.shadowOffsetY = 20 * k; g.imageSmoothingQuality = 'high'; g.drawImage(hoja, -w / 2, -w * .6, w, w * 1.2); g.restore();}
export const fogonazo = (g, W, H, q) => {if (q > .004) {g.fillStyle = `rgba(255,252,242,${q.toFixed(3)})`; g.fillRect(0, 0, W, H);}};
/** Visor de la cámara de ella. */
export const visor = (g, W) => {const k = W / 1080; g.save(); g.scale(k, k); g.strokeStyle = 'rgba(255,250,240,.9)'; g.lineWidth = 7; g.lineCap = 'round'; const [x0, y0, x1, y1] = [132, 480, 872, 1220]; for (const [x, y, a, b] of [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]]) {g.beginPath(); g.moveTo(x + 80 * a, y); g.lineTo(x, y); g.lineTo(x, y + 80 * b); g.stroke();} g.lineWidth = 4; g.beginPath(); g.moveTo(502, 826); g.lineTo(502, 874); g.moveTo(478, 850); g.lineTo(526, 850); g.stroke(); g.restore();};
