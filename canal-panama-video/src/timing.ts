// Guion y tiempos. Cada escena se engancha a FRASES y PALABRAS (T, word), nunca a segundos fijos:
// Manda la explicación visual: la voz se corta por frases y cada frase se coloca donde la necesita la imagen.
export const FPS = 30;
export const FADE = 0.16;
/** [id, escena, texto (*resaltado*), pausa después]. La pausa es el aire que necesita la animación: súbela para explicar con más calma. */
const GUION: [string, string, string, number][] = [
  ['h1', 'S01', 'Un barco que cruza Panamá *no navega,*', 0], ['h2', 'S01', '*sube escaleras.*', 0.55],
  ['h3', 'S02', 'Tiene que subir *26 metros,*', 0], ['h4', 'S02', 'como un edificio de *8 pisos,*', 0], ['h5', 'S02', 'pero *flotando.*', 0.55],
  ['h6', 'S03', 'Así es como lo *hacen.*', 0.35],
  ['l1', 'S04', 'Resulta que en medio del canal hay un *lago artificial,*', 0], ['l2', 'S04', 'el *Gatún,*', 0.6],
  ['l3', 'S05', 'y está *allá arriba,* a esos 26 metros.', 0.25], ['l4', 'S05', 'O subes, o *no pasas.*', 0.8],
  ['e1', 'S06', 'Imagínate que *tú* vas en el barco.', 0.5],
  ['e2', 'S07', 'Entras a una *caja gigante* de concreto,', 0], ['e3', 'S07', 'que se llama *esclusa.*', 0.75],
  ['e4', 'S08', 'Se cierra la *compuerta* detrás de ti,', 0.9],
  ['e5', 'S09', 'empieza a *entrar agua*', 0], ['e6', 'S09', 'y tú vas *subiendo,*', 1.1],
  ['e7', 'S10', 'como *patito* en la bañera.', 0.5],
  ['e8', 'S11', 'Se *abre* la de adelante,', 0.5], ['e9', 'S11', 'pasas a la siguiente, y *otra vez.*', 0.9],
  ['e10', 'S12', '*Tres escalones* y ya estás arriba.', 1.0],
  ['b1', 'S13', '¿Y sabes qué es lo más *loco?*', 0.3], ['b2', 'S13', 'Que *no usan bombas* para llenarlas.', 0.75],
  ['b3', 'S14', 'El agua baja *sola* del lago,', 0], ['b4', 'S14', 'por pura *gravedad.*', 1.5],
  ['n1', 'S15', 'Ahora sí, *navegas* por el lago,', 0.6],
  ['n2', 'S16', 'y del otro lado te toca lo mismo, pero *al revés:*', 0.2], ['n3', 'S16', 'se *vacía* el agua y vas bajando hasta el mar.', 1.5],
  ['o1', 'S17', 'Y ojo, que los dos *océanos* tampoco son iguales.', 0.35], ['o2', 'S17', 'El Pacífico está unos *20 centímetros* más alto,', 1.0],
  ['o3', 'S18', 'pero fíjate en las *mareas:*', 0.15], ['o4', 'S18', 'en el Atlántico el agua se mueve *menos de medio metro.*', 0.85],
  ['o5', 'S19', 'En el Pacífico, *¡hasta seis!*', 1.0],
  ['c1', 'S20', 'Todo esto te toma entre *8 y 10 horas.*', 0.5], ['c2', 'S20', '¿Te parece *mucho?*', 0.35],
  ['c3', 'S21', 'La otra opción es rodear *toda Sudamérica:*', 0.2], ['c4', 'S21', 'hasta *13 mil kilómetros* más.', 1.0],
  ['c5', 'S22', 'Así que dime,', 0.18], ['c6', 'S22', '¿tú creías que pasaban *directo?*', 1.9],
];
/** Dónde está cada frase DENTRO del archivo de voz: id → [inicio, fin]. Solo cuenta su duración; su sitio en el vídeo lo decide el guion. Vacío = duración estimada. */
export const VOZ: Record<string, [number, number]> = {h1: [0.000, 2.750], h2: [2.750, 3.760], h3: [3.897, 5.505], h4: [5.505, 7.480], h5: [7.480, 8.391], h6: [8.670, 9.859], l1: [10.434, 14.250], l2: [14.250, 15.057], l3: [15.205, 16.858], l4: [17.035, 18.451], e1: [19.060, 20.583], e2: [20.812, 22.925], e3: [22.925, 24.121], e4: [24.357, 25.868], e5: [26.212, 27.310], e6: [27.310, 28.265], e7: [28.265, 29.549], e8: [29.808, 31.017], e9: [31.178, 32.918], e10: [33.175, 35.056], b1: [35.782, 36.867], b2: [37.179, 38.956], b3: [39.113, 40.605], b4: [40.605, 41.561], n1: [42.166, 43.654], n2: [43.866, 46.283], n3: [46.444, 48.511], o1: [49.268, 51.593], o2: [51.833, 54.357], o3: [54.589, 55.776], o4: [56.051, 58.861], o5: [59.148, 61.004], c1: [61.624, 64.409], c2: [64.650, 65.370], c3: [65.755, 67.981], c4: [68.125, 70.113], c5: [70.485, 71.110], c6: [71.292, 72.680]};
const RITMO = 15.6; // letras por segundo del estimado
const plain = (s: string) => s.replace(/\*/g, '');
/** Peso hablado de cada palabra: las cifras se leen enteras. */
const DICHO: Record<string, number> = {'26': 10, '8': 4, '10': 4, '20': 6, '13': 5};
export const peso = (w: string) => (DICHO[w.replace(/[^\d]/g, '')] ?? w.length) + 1;
let clock = 0.05;
export const CAPTIONS = GUION.map(([id, scene, text, gap]) => {const v = VOZ[id], a = clock, b = a + (v ? v[1] - v[0] : 0.12 + plain(text).length / RITMO); clock = b + gap; return {id, scene, text, a, b};});
export const DURATION = Math.ceil(clock * 10) / 10;
/** Inicio y fin de una frase. */
export const T = (id: string) => {const c = CAPTIONS.find((x) => x.id === id); if (!c) throw new Error('frase ' + id); return c;};
/** Instante en que empieza una palabra dentro de su frase. */
export const word = (id: string, w: string) => {const c = T(id), ws = plain(c.text).split(' '), i = ws.findIndex((x) => x.replace(/[^\p{L}\d]/gu, '').startsWith(w)); if (i < 0) throw new Error(`«${w}» no está en ${id}`); const q = ws.map(peso), n = q.reduce((a, b) => a + b, 0); return c.a + ((c.b - c.a) * q.slice(0, i).reduce((a, b) => a + b, 0)) / n;};
const ids = [...new Set(GUION.map((g) => g[1]))];
const start = (s: string) => {const i = CAPTIONS.findIndex((c) => c.scene === s); return i === 0 ? 0 : Math.max(CAPTIONS[i - 1].b, CAPTIONS[i].a - 0.12);};
export const SCENES = ids.map((id, i) => ({id, from: start(id), to: i + 1 < ids.length ? start(ids[i + 1]) : DURATION}));
export const S = (id: string) => SCENES.find((s) => s.id === id)!;
