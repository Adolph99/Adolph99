// Tiempos de la historia: primero la casa, luego el muelle (con los recuerdos de las fotos en medio), la partida, la noche y los años de después. La música se encaja a ellos en tools/mezcla.py.
export const FPS = 30, DUR = 74.2;
/** Lo que se dice: [empieza, acaba, texto, lo piensa]   *…* = resaltado   | = salto de línea */
export const F = [
  [2.95, 4.7, '«Me voy.»'],
  [9.2, 11.0, '«No me esperes.»'],
  [34.95, 37.8, '«Fuiste una experiencia|*maravillosa*.»'],
  [53.2, 54.95, 'Para ti, sí…', true],
  [55.25, 59.3, 'y tú fuiste *todo*|para mí.', true],
];
/** Planos: id y segundo en que entra. */
export const PLANOS = [
  ['ensayo', 0], ['mevoy', 2.0], ['guarda', 4.77], // en casa: ensaya la pedida, ella entra con la maleta, él esconde el anillo
  ['llegada', 6.7], ['muelle', 8.9], ['posa', 11.1], // el muelle: «no me esperes» y la última foto
  ['ella1', 13.9], ['campo', 15.6], ['noria', 18.7], ['lluvia', 22.9], ['arbol', 27.1], // antes: las otras fotos
  ['cerca', 31.3], ['exper', 34.5], // la despedida
  ['sube', 37.93], ['mira', 40.4], ['zarpa', 42.7], ['perfil', 46.0], ['noche', 48.7], // él mirando cómo se va, hasta que cae la noche
  ['piensa', 52.9], ['todo', 55.1], ['abre', 57.77], // horas después
  ['album', 59.57], ['banco1', 64.37], ['banco2', 66.77], ['banco3', 69.17], ['final', 71.4]].map(([i, a]) => [i, Math.round(a * FPS) / FPS]);
/** Segundo en que salta la cámara de fotos en cada recuerdo, y en el muelle. */
export const CLIC = {campo: 17.14, noria: 21.96, lluvia: 26.16, arbol: 30.36}, CLICPOSA = 12.4;
/** Letrero a mano que sitúa la escena. */
export const ROTULO = {llegada: 'Al día siguiente', ella1: 'Antes…', piensa: 'Horas después', album: 'Ella, esa misma noche', banco1: 'Un año después', banco2: 'Diez años después', banco3: 'Toda una vida después'};
