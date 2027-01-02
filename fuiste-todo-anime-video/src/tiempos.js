// Tiempos de la historia: un pulso cada 4,8 s. La música se encaja a ellos en tools/mezcla.py.
export const FPS = 30, DUR = 58;
/** Lo que se dice: [empieza, acaba, texto, lo piensa]   *…* = resaltado   | = salto de línea */
export const F = [
  [.12, 1.86, '*«No me esperes.»*'],
  [27.15, 28.9, '«Me voy.»'],
  [33.85, 36.85, '«Fuiste una experiencia|*maravillosa*.»'],
  [37.15, 38.52, 'Para ti, sí…', true],
  [38.95, 42.5, 'y tú fuiste *todo*|para mí.', true],
];
/** Planos: id y segundo en que entra. */
export const PLANOS = [['muelle', 0], ['anillo', 1.93], ['ella1', 4.97], ['campo', 6.7], ['noria', 9.77], ['lluvia', 14.57], ['arbol', 19.37], ['ensayo', 24.17], ['mevoy', 26.2], ['posa', 28.97], ['cerca', 30.37], ['exper', 33.57], ['parati', 37.0], ['todo', 38.93], ['seva', 41.0], ['album', 43.37], ['banco1', 48.17], ['banco2', 50.57], ['banco3', 52.97], ['final', 55.2]].map(([i, a]) => [i, Math.round(a * FPS) / FPS]);
/** Segundo en que salta la cámara de fotos en cada recuerdo. */
export const CLIC = {campo: 8.24, noria: 13.03, lluvia: 17.83, arbol: 22.63};
