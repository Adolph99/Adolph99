// Tiempos de la historia: un pulso cada 4,8 s hasta la despedida; luego él mira cómo se va ella hasta que cae la noche, y solo entonces lo piensa. La música se encaja a ellos en tools/mezcla.py.
export const FPS = 30, DUR = 2198 / 30;
/** Lo que se dice: [empieza, acaba, texto, lo piensa]   *…* = resaltado   | = salto de línea */
export const F = [
  [.2, 1.86, '*«No me esperes.»*'],
  [27.15, 28.9, '«Me voy.»'],
  [34.0, 36.85, '«Fuiste una experiencia|*maravillosa*.»'],
  [52.27, 54.02, 'Para ti, sí…', true],
  [54.32, 58.37, 'y tú fuiste *todo*|para mí.', true],
];
/** Planos: id y segundo en que entra. */
export const PLANOS = [['muelle', 0.000], ['anillo', 1.933], ['ella1', 4.967], ['campo', 6.700], ['noria', 9.767], ['lluvia', 14.567], ['arbol', 19.367], ['ensayo', 24.167], ['mevoy', 26.200], ['posa', 28.967],
  ['cerca', 30.367], ['exper', 33.567], ['sube', 37.000], ['mira', 39.467], ['zarpa', 41.767], ['perfil', 45.067], ['noche', 47.767], ['piensa', 51.967], ['todo', 54.167], ['abre', 56.833], ['album', 58.633], ['banco1', 63.433], ['banco2', 65.833], ['banco3', 68.233], ['final', 70.467]].map(([i, a]) => [i, Math.round(a * FPS) / FPS]);
/** Segundo en que salta la cámara de fotos en cada recuerdo. */
export const CLIC = {campo: 8.24, noria: 13.03, lluvia: 17.83, arbol: 22.63};
/** Letrero a mano que sitúa la escena. */
export const ROTULO = {piensa: 'Horas después'};
