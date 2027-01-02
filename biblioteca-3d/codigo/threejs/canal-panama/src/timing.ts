// Guion y tiempos. Cada escena se engancha a FRASES y PALABRAS (T, word), nunca a segundos fijos:
// Manda la explicación visual: la voz se corta por frases y cada frase se coloca donde la necesita la imagen.
export const FPS = 60;
export const FADE = 0.45; // fundido entre escenas: ocurre en la pausa, con la acción anterior ya terminada
/** [id, escena, texto (*resaltado*), pausa después]. La pausa es el aire que necesita la animación: súbela para explicar con más calma. 0 = van pegadas en la grabación: no se separan (sonarían cortadas). */
const GUION: [string, string, string, number][] = [
  ['h1', 'S01', 'Un barco que cruza Panamá *no navega,*', 0], ['h2', 'S01', '*sube escaleras.*', 3.7],
  ['h3', 'S02', 'Tiene que subir *26 metros,*', 0], ['h4', 'S02', 'como un edificio de *8 pisos,*', 0], ['h5', 'S02', 'pero *flotando.*', 1.7],
  ['h6', 'S03', 'Así es como lo *hacen.*', 1.2],
  ['l1', 'S04', 'Resulta que en medio del canal hay un *lago artificial,*', 0], ['l2', 'S04', 'el *Gatún,*', 2.2],
  ['l3', 'S05', 'y está *allá arriba,* a esos 26 metros.', 1.8], ['l4', 'S05', 'O subes, o *no pasas.*', 2.1],
  ['e1', 'S06', 'Imagínate que *tú* vas en el barco.', 2.7],
  ['e2', 'S07', 'Entras a una *caja gigante* de concreto,', 0], ['e3', 'S07', 'que se llama *esclusa.*', 2.2],
  ['e4', 'S08', 'Se cierra la *compuerta* detrás de ti,', 2.8],
  ['e5', 'S09', 'empieza a *entrar agua*', 0], ['e6', 'S09', 'y tú vas *subiendo,*', 0], ['e7', 'S09', 'como *patito* en la bañera.', 2.9],
  ['e8', 'S11', 'Se *abre* la de adelante,', 2.0], ['e9', 'S11', 'pasas a la siguiente, y *otra vez.*', 5.2],
  ['e10', 'S12', '*Tres escalones* y ya estás arriba.', 3.2],
  ['b1', 'S13', '¿Y sabes qué es lo más *loco?*', 1.5], ['b2', 'S13', 'Que *no usan bombas* para llenarlas.', 2.4],
  ['b3', 'S14', 'El agua baja *sola* del lago,', 0], ['b4', 'S14', 'por pura *gravedad.*', 3.6],
  ['n1', 'S15', 'Ahora sí, *navegas* por el lago,', 4.2],
  ['n2', 'S16', 'y del otro lado te toca lo mismo, pero *al revés:*', 2.2], ['n3', 'S16', 'se *vacía* el agua y vas bajando hasta el mar.', 6.8],
  ['o1', 'S17', 'Y ojo, que los dos *océanos* tampoco son iguales.', 1.8], ['o2', 'S17', 'El Pacífico está unos *20 centímetros* más alto,', 2.5],
  ['o3', 'S18', 'pero fíjate en las *mareas:*', 1.0], ['o4', 'S18', 'en el Atlántico el agua se mueve *menos de medio metro.*', 2.5],
  ['o5', 'S19', 'En el Pacífico, *¡hasta seis!*', 3.0],
  ['c1', 'S20', 'Todo esto te toma entre *8 y 10 horas.*', 1.6], ['c2', 'S20', '¿Te parece *mucho?*', 1.7],
  ['c3', 'S21', 'La otra opción es rodear *toda Sudamérica:*', 1.4], ['c4', 'S21', 'hasta *13 mil kilómetros* más.', 2.7],
  ['c5', 'S22', 'Así que dime,', 0.35], ['c6', 'S22', '¿tú creías que pasaban *directo?*', 3.0],
];
/** Dónde está cada frase DENTRO del archivo de voz: id → [inicio, fin]. Solo cuenta su duración; su sitio en el vídeo lo decide el guion. Vacío = duración estimada. */
export const VOZ: Record<string, [number, number]> = {h1: [0.000, 2.199], h2: [2.199, 3.567], h3: [3.888, 5.961], h4: [5.961, 7.513], h5: [7.513, 8.276], h6: [8.697, 9.859], l1: [10.420, 13.087], l2: [13.087, 13.703], l3: [13.983, 16.725], l4: [17.045, 18.446], e1: [19.067, 20.588], e2: [20.868, 22.942], e3: [22.942, 23.971], e4: [24.331, 25.872], e5: [26.193, 27.274], e6: [27.274, 28.276], e7: [28.276, 29.435], e8: [29.836, 30.916], e9: [31.137, 32.778], e10: [33.138, 35.060], b1: [35.760, 36.862], b2: [37.122, 38.805], b3: [39.125, 40.620], b4: [40.620, 41.509], n1: [42.170, 43.672], n2: [43.872, 46.136], n3: [46.436, 48.559], o1: [49.260, 51.502], o2: [51.802, 54.344], o3: [54.524, 55.645], o4: [56.026, 58.808], o5: [59.128, 60.970], c1: [61.690, 64.292], c2: [64.593, 65.333], c3: [65.734, 67.956], c4: [68.096, 69.938], c5: [70.498, 71.099], c6: [71.319, 72.680]};
const RITMO = 15.6; // letras por segundo del estimado
const plain = (s: string) => s.replace(/\*/g, '');
/** Peso hablado de cada palabra: las cifras se leen enteras. */
const DICHO: Record<string, number> = {'26': 10, '8': 4, '10': 4, '20': 6, '13': 5};
export const peso = (w: string) => (DICHO[w.replace(/[^\d]/g, '')] ?? w.length) + 1;
/** Segundo del archivo de voz en que empieza cada palabra (alineación forzada con un modelo CTC, paso de 20 ms). Manda sobre `peso`. */
const PAL: Record<string, number[]> = {h1: [0.06, 0.18, 0.48, 0.60, 0.90, 1.44, 1.64], h2: [2.37, 2.83], h3: [3.93, 4.15, 4.27, 4.59, 5.37], h4: [5.97, 6.15, 6.25, 6.69, 6.89, 7.11], h5: [7.51, 7.74], h6: [8.74, 9.10, 9.24, 9.44, 9.56], l1: [10.46, 10.80, 10.90, 11.00, 11.26, 11.42, 11.82, 12.02, 12.16, 12.42], l2: [13.14, 13.32], l3: [14.02, 14.14, 14.52, 14.74, 15.24, 15.32, 15.60, 16.34], l4: [17.09, 17.21, 17.83, 17.95, 18.09], e1: [19.11, 19.59, 19.75, 19.89, 20.07, 20.17, 20.29], e2: [20.91, 21.23, 21.29, 21.49, 21.77, 22.31, 22.43], e3: [22.93, 23.03, 23.15, 23.45], e4: [24.37, 24.51, 24.83, 24.91, 25.35, 25.61, 25.73], e5: [26.23, 26.63, 26.67, 26.97], e6: [27.37, 27.45, 27.57, 27.71], e7: [28.29, 28.53, 28.91, 29.00, 29.07], e8: [29.88, 30.06, 30.28, 30.38, 30.48], e9: [31.18, 31.48, 31.56, 31.66, 32.18, 32.36, 32.58], e10: [33.18, 33.44, 34.14, 34.28, 34.44, 34.72], b1: [35.80, 35.90, 36.14, 36.22, 36.32, 36.44, 36.60], b2: [37.16, 37.36, 37.54, 37.84, 38.16, 38.34], b3: [39.16, 39.31, 39.53, 39.87, 40.17, 40.31], b4: [40.63, 40.81, 41.07], n1: [42.21, 42.43, 42.79, 43.19, 43.31, 43.43], n2: [43.91, 44.01, 44.19, 44.37, 44.59, 44.71, 44.97, 45.09, 45.48, 45.66, 45.81], n3: [46.48, 46.62, 46.98, 47.10, 47.48, 47.54, 47.72, 48.14, 48.30, 48.40], o1: [49.30, 49.44, 49.68, 49.80, 49.94, 50.12, 50.52, 50.94, 51.12], o2: [51.84, 51.98, 52.42, 52.64, 52.96, 53.32, 53.92, 54.12], o3: [54.56, 54.77, 55.05, 55.12, 55.27], o4: [56.07, 56.17, 56.33, 56.91, 57.05, 57.23, 57.37, 57.71, 58.01, 58.17, 58.51], o5: [59.17, 59.27, 59.39, 60.07, 60.61], c1: [61.73, 62.01, 62.25, 62.37, 62.61, 63.07, 63.57, 63.73, 63.99], c2: [64.63, 64.75, 65.05], c3: [65.77, 65.95, 66.13, 66.41, 66.61, 67.09, 67.36], c4: [68.14, 68.46, 68.84, 69.12, 69.74], c5: [70.54, 70.74, 70.86], c6: [71.36, 71.48, 71.80, 71.92, 72.26]};
let clock = 0.3;
const FRASES = GUION.map(([id, scene, text, gap]) => {const v = VOZ[id], a = clock, b = a + (v ? v[1] - v[0] : 0.12 + plain(text).length / RITMO); clock = b + gap; return {id, scene, text, a, b};});
/** Final en tiempo de guion. */
export const FIN = Math.ceil(clock * 10) / 10;
/** Inicio y fin de una frase. */
export const T = (id: string) => {const c = FRASES.find((x) => x.id === id); if (!c) throw new Error('frase ' + id); return c;};
/** Segundos desde el inicio de la frase en que empieza cada palabra: medidos en la voz o, si no hay, según su peso. */
export const palabras = (id: string) => {const c = T(id), ws = plain(c.text).split(' '), v = VOZ[id], p = PAL[id]; if (v && p) {if (p.length !== ws.length) throw new Error('PAL ' + id); return p.map((x) => Math.max(0, x - v[0]));} const q = ws.map(peso), n = q.reduce((a, b) => a + b, 0); return q.map((_, i) => ((c.b - c.a) * q.slice(0, i).reduce((a, b) => a + b, 0)) / n);};
/** Instante en que empieza una palabra dentro de su frase. */
export const word = (id: string, w: string) => {const c = T(id), i = plain(c.text).split(' ').findIndex((x) => x.replace(/[^\p{L}\d]/gu, '').startsWith(w)); if (i < 0) throw new Error(`«${w}» no está en ${id}`); return c.a + palabras(id)[i];};
const ids = [...new Set(GUION.map((g) => g[1]))];
const start = (s: string) => {const i = FRASES.findIndex((c) => c.scene === s); return i === 0 ? 0 : Math.max(FRASES[i - 1].b + 0.05, FRASES[i].a - 0.5);};
const GUIONES = ids.map((id, i) => ({id, from: start(id), to: i + 1 < ids.length ? start(ids[i + 1]) : FIN}));
export const S = (id: string) => GUIONES.find((s) => s.id === id)!;

/* ---------- Ritmo ----------
   Las escenas viven en «tiempo de guion» (T, S, word). El vídeo va a RITMO_PAUSA× en las pausas y a 1× mientras se habla: toda acción acaba igual, solo antes. */
export const RITMO_PAUSA = 1.45;
type Tramo = {g: number; v: number; dg: number; dv: number}; const tramos: Tramo[] = []; let gv = 0;
const mete = (g: number, dg: number, dv: number) => {tramos.push({g, v: gv, dg, dv}); gv += dv;};
mete(0, FRASES[0].a, FRASES[0].a);
FRASES.forEach((c, i) => {mete(c.a, c.b - c.a, c.b - c.a); const f = i + 1 < FRASES.length ? FRASES[i + 1].a : FIN, d = f - c.b; if (d > 0) mete(c.b, d, d < 0.6 ? d : d / RITMO_PAUSA);});
/** Segundo de vídeo → segundo de guion. Acelera y frena con suavidad dentro de cada pausa. */
export const guion = (v: number) => {let q = tramos[0]; for (const x of tramos) if (v >= x.v) q = x; const x = v - q.v; if (x >= q.dv) return q.g + q.dg + (x - q.dv); const r = Math.min(0.25, q.dv / 3), c = (q.dg - q.dv) / (q.dv - r || 1), I = (u: number) => (u < r ? (u * u) / (2 * r) : u < q.dv - r ? u - r / 2 : q.dv - r - (q.dv - u) ** 2 / (2 * r)); return q.g + x + c * (r ? I(x) : 0);};
/** Segundo de guion → segundo de vídeo. */
export const video = (g: number) => {if (g <= 0) return 0; let a = 0, b = gv + 10; for (let i = 0; i < 50; i++) {const m = (a + b) / 2; if (guion(m) < g) a = m; else b = m;} return (a + b) / 2;};
export const DURATION = Math.ceil(gv * FPS) / FPS;
export const CAPTIONS = FRASES.map((c) => {const a = video(c.a); return {...c, a, b: a + c.b - c.a};});
export const SCENES = GUIONES.map((s, i) => ({id: s.id, from: video(s.from), to: i + 1 < GUIONES.length ? video(s.to) : DURATION}));
/** Lo mismo en tiempo de guion, para colocar los efectos. */
export const EN_GUION = {CAPTIONS: FRASES, SCENES: GUIONES, TRAMOS: Array.from({length: Math.ceil(gv * 50) + 1}, (_, i) => guion(i / 50))};
