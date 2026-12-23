import datos from './palabras.json';
export const FPS = 60;
export type Pal = {w: string; t: number; e: number; fin: boolean; punto: boolean};
export const PAL = datos.palabras as Pal[];
export const DUR_VOZ = datos.dur;
export const TOTAL = Math.round((DUR_VOZ + 3.1) * FPS);
const n = (s: string) => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
const N = PAL.map((p) => n(p.w));
/** Segundo en que se dice la palabra `k` de esa frase del guion (la frase debe ser única). */
export const A = (frase: string, k = 0) => {
  const f = frase.split(/\s+/).map(n).filter(Boolean);
  const i = N.findIndex((_, j) => f.every((w, q) => N[j + q] === w));
  if (i < 0) throw new Error('No está en el guion: ' + frase);
  return PAL[i + k].t;
};
export const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const sua = (x: number) => { const v = cl(x); return v * v * v * (v * (v * 6 - 15) + 10); };
/** Rampa suave 0→1 que empieza en t0 y dura d. */
export const R = (t: number, t0: number, d: number) => sua((t - t0) / d);
export const mz = (a: number, b: number, k: number) => a + (b - a) * k;
export const azar = (s: number) => { let a = (s * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
/** Rebote elástico corto para apariciones. */
export const pop = (t: number, t0: number, d = 0.45) => { const x = cl((t - t0) / d); return x <= 0 ? 0 : x >= 1 ? 1 : 1 + Math.pow(2, -9 * x) * Math.sin((x * 8 - 0.75) * 2.0944) * -1 * -1; };
