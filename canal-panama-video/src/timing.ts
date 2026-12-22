// Guion y tiempos. Cada escena se engancha a FRASES y PALABRAS (T, word), nunca a segundos fijos:
// Manda la explicación visual: la voz se corta por frases y cada frase se coloca donde la necesita la imagen.
export const FPS = 30;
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
export const VOZ: Record<string, [number, number]> = {h1: [0.000, 2.750], h2: [2.750, 3.760], h3: [3.897, 5.505], h4: [5.505, 7.480], h5: [7.480, 8.391], h6: [8.670, 9.859], l1: [10.434, 14.250], l2: [14.250, 15.057], l3: [15.205, 16.858], l4: [17.035, 18.451], e1: [19.060, 20.583], e2: [20.812, 22.925], e3: [22.925, 24.121], e4: [24.357, 25.868], e5: [26.212, 27.310], e6: [27.310, 28.265], e7: [28.265, 29.549], e8: [29.808, 31.017], e9: [31.178, 32.918], e10: [33.175, 35.056], b1: [35.782, 36.867], b2: [37.179, 38.956], b3: [39.113, 40.605], b4: [40.605, 41.561], n1: [42.166, 43.654], n2: [43.866, 46.283], n3: [46.444, 48.511], o1: [49.268, 51.593], o2: [51.833, 54.357], o3: [54.589, 55.776], o4: [56.051, 58.861], o5: [59.148, 61.004], c1: [61.624, 64.409], c2: [64.650, 65.370], c3: [65.755, 67.981], c4: [68.125, 70.113], c5: [70.485, 71.110], c6: [71.292, 72.680]};
const RITMO = 15.6; // letras por segundo del estimado
const plain = (s: string) => s.replace(/\*/g, '');
/** Peso hablado de cada palabra: las cifras se leen enteras. */
const DICHO: Record<string, number> = {'26': 10, '8': 4, '10': 4, '20': 6, '13': 5};
export const peso = (w: string) => (DICHO[w.replace(/[^\d]/g, '')] ?? w.length) + 1;
let clock = 0.3;
const FRASES = GUION.map(([id, scene, text, gap]) => {const v = VOZ[id], a = clock, b = a + (v ? v[1] - v[0] : 0.12 + plain(text).length / RITMO); clock = b + gap; return {id, scene, text, a, b};});
/** Final en tiempo de guion. */
export const FIN = Math.ceil(clock * 10) / 10;
/** Inicio y fin de una frase. */
export const T = (id: string) => {const c = FRASES.find((x) => x.id === id); if (!c) throw new Error('frase ' + id); return c;};
/** Instante en que empieza una palabra dentro de su frase. */
export const word = (id: string, w: string) => {const c = T(id), ws = plain(c.text).split(' '), i = ws.findIndex((x) => x.replace(/[^\p{L}\d]/gu, '').startsWith(w)); if (i < 0) throw new Error(`«${w}» no está en ${id}`); const q = ws.map(peso), n = q.reduce((a, b) => a + b, 0); return c.a + ((c.b - c.a) * q.slice(0, i).reduce((a, b) => a + b, 0)) / n;};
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
