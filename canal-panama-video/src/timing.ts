// Guion y tiempos. Cada escena se engancha a FRASES y PALABRAS (T, word), nunca a segundos fijos:
// Manda la explicación visual: la voz se corta por frases y cada frase se coloca donde la necesita la imagen.
export const FPS = 30;
export const FADE = 0.16;
/** [id, escena, texto (*resaltado*), pausa después]. La pausa es el aire que necesita la animación: súbela para explicar con más calma. */
const GUION: [string, string, string, number][] = [
  ['h1', 'S01', 'Un barco que cruza Panamá *no navega,*', 0.12], ['h2', 'S01', '*sube escaleras.*', 0.4],
  ['h3', 'S02', 'Tiene que subir *26 metros,*', 0.15], ['h4', 'S02', 'como un edificio de *8 pisos,*', 0.15], ['h5', 'S02', 'pero *flotando.*', 0.35],
  ['h6', 'S03', 'Así es como lo *hacen.*', 0.55],
  ['l1', 'S04', 'Resulta que en medio del canal hay un *lago artificial,*', 0.15], ['l2', 'S04', 'el *Gatún,*', 0.2],
  ['l3', 'S05', 'y está *allá arriba,* a esos 26 metros.', 0.35], ['l4', 'S05', 'O subes, o *no pasas.*', 0.55],
  ['e1', 'S06', 'Imagínate que *tú* vas en el barco.', 0.35],
  ['e2', 'S07', 'Entras a una *caja gigante* de concreto,', 0.12], ['e3', 'S07', 'que se llama *esclusa.*', 0.35],
  ['e4', 'S08', 'Se cierra la *compuerta* detrás de ti,', 0.2],
  ['e5', 'S09', 'empieza a *entrar agua*', 0.05], ['e6', 'S09', 'y tú vas *subiendo,*', 0.15],
  ['e7', 'S10', 'como *patito* en la bañera.', 0.4],
  ['e8', 'S11', 'Se *abre* la de adelante,', 0.12], ['e9', 'S11', 'pasas a la siguiente, y *otra vez.*', 0.35],
  ['e10', 'S12', '*Tres escalones* y ya estás arriba.', 0.55],
  ['b1', 'S13', '¿Y sabes qué es lo más *loco?*', 0.35], ['b2', 'S13', 'Que *no usan bombas* para llenarlas.', 0.35],
  ['b3', 'S14', 'El agua baja *sola* del lago,', 0.15], ['b4', 'S14', 'por pura *gravedad.*', 0.5],
  ['n1', 'S15', 'Ahora sí, *navegas* por el lago,', 0.25],
  ['n2', 'S16', 'y del otro lado te toca lo mismo, pero *al revés:*', 0.2], ['n3', 'S16', 'se *vacía* el agua y vas bajando hasta el mar.', 0.5],
  ['o1', 'S17', 'Y ojo, que los dos *océanos* tampoco son iguales.', 0.3], ['o2', 'S17', 'El Pacífico está unos *20 centímetros* más alto,', 0.2],
  ['o3', 'S18', 'pero fíjate en las *mareas:*', 0.2], ['o4', 'S18', 'en el Atlántico el agua se mueve *menos de medio metro.*', 0.35],
  ['o5', 'S19', 'En el Pacífico, *¡hasta seis!*', 0.6],
  ['c1', 'S20', 'Todo esto te toma entre *8 y 10 horas.*', 0.3], ['c2', 'S20', '¿Te parece *mucho?*', 0.4],
  ['c3', 'S21', 'La otra opción es rodear *toda Sudamérica:*', 0.2], ['c4', 'S21', 'hasta *13 mil kilómetros* más.', 0.45],
  ['c5', 'S22', 'Así que dime,', 0.2], ['c6', 'S22', '¿tú creías que pasaban *directo?*', 1.6],
];
/** Dónde está cada frase DENTRO del archivo de voz: id → [inicio, fin]. Solo cuenta su duración; su sitio en el vídeo lo decide el guion. Vacío = duración estimada. */
export const VOZ: Record<string, [number, number]> = {};
const RITMO = 15.6; // letras por segundo del estimado
const plain = (s: string) => s.replace(/\*/g, '');
let clock = 0.05;
export const CAPTIONS = GUION.map(([id, scene, text, gap]) => {const v = VOZ[id], a = clock, b = a + (v ? v[1] - v[0] : 0.12 + plain(text).length / RITMO); clock = b + gap; return {id, scene, text, a, b};});
export const DURATION = Math.ceil(clock * 10) / 10;
/** Inicio y fin de una frase. */
export const T = (id: string) => {const c = CAPTIONS.find((x) => x.id === id); if (!c) throw new Error('frase ' + id); return c;};
/** Instante en que empieza una palabra dentro de su frase. */
export const word = (id: string, w: string) => {const c = T(id), p = plain(c.text), i = p.indexOf(w); if (i < 0) throw new Error(`«${w}» no está en ${id}`); return c.a + ((c.b - c.a) * i) / p.length;};
const ids = [...new Set(GUION.map((g) => g[1]))];
const start = (s: string) => {const i = CAPTIONS.findIndex((c) => c.scene === s); return i === 0 ? 0 : Math.max(CAPTIONS[i - 1].b, CAPTIONS[i].a - 0.12);};
export const SCENES = ids.map((id, i) => ({id, from: start(id), to: i + 1 < ids.length ? start(ids[i + 1]) : DURATION}));
export const S = (id: string) => SCENES.find((s) => s.id === id)!;
