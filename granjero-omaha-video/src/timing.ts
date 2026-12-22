// Tiempos en segundos GLOBALES (la voz empieza en 0).
export const FPS = 30;
export const DURATION = 123.4;
export const FADE = 0.2;
export const SCENES = [
  {id: 'S01', from: 0, to: 3.45}, {id: 'S02', from: 3.45, to: 7.4}, {id: 'S03', from: 7.4, to: 14.25}, {id: 'S04', from: 14.25, to: 15.95},
  {id: 'S05', from: 15.95, to: 20.7}, {id: 'S06', from: 20.7, to: 25.25}, {id: 'S07', from: 25.25, to: 31.5}, {id: 'S08', from: 31.5, to: 34.05},
  {id: 'S09', from: 34.05, to: 40.95}, {id: 'S10', from: 40.95, to: 48.4}, {id: 'S11', from: 48.4, to: 53.95}, {id: 'S12', from: 53.95, to: 58.9},
  {id: 'S13', from: 58.9, to: 60.15}, {id: 'S14', from: 60.15, to: 62.95}, {id: 'S15', from: 62.95, to: 69.4}, {id: 'S16', from: 69.4, to: 74.65},
  {id: 'S17', from: 74.65, to: 80.1}, {id: 'S18', from: 80.1, to: 86.0}, {id: 'S19', from: 86.0, to: 91.2}, {id: 'S20', from: 91.2, to: 95.7},
  {id: 'S21', from: 95.7, to: 100.0}, {id: 'S22', from: 100.0, to: 104.9}, {id: 'S23', from: 104.9, to: 112.4}, {id: 'S24', from: 112.4, to: 117.5}, {id: 'S25', from: 117.5, to: DURATION},
] as const;
// [inicio, fin, texto]. *palabra* = resaltada.
export const CAPTIONS: [number, number, string][] = [
  [0.05, 3.31, 'Un granjero pasó *nueve horas* disparando contra los soldados de una playa.'],
  [3.58, 5.3, 'Años después, le escribió una *carta*'], [5.3, 6.95, 'a uno de los que *sobrevivió.*'],
  [7.92, 9.38, 'Se llamaba *Heinrich Severloh.*'],
  [9.77, 12.5, 'Tenía veinte años y venía de una familia de *granjeros* alemanes.'], [12.6, 14.04, 'Lo suyo era el *campo.*'], [14.46, 15.58, 'Pero la *guerra* se lo llevó.'],
  [21.0, 22.71, 'Heinrich mira al mar desde su *búnker.*'], [23.1, 24.98, 'Y el mar está lleno de *barcos.*'],
  [25.54, 27.31, 'A las seis y media bajan las *rampas.*'], [27.58, 29.3, 'Cientos de *jóvenes* saltan al agua,'], [29.4, 31.26, 'cargados, sin dónde *esconderse.*'],
  [31.78, 33.65, 'Y Heinrich aprieta el *gatillo.*'],
  [38.07, 40.55, 'Según contó él, más de *trece mil balas.*'],
  [41.39, 43.51, 'Pero hubo un soldado al que *nunca* pudo olvidar.'], [43.99, 45.06, 'Estaba cargando su fusil.'], [45.71, 46.95, 'Heinrich le apuntó al *pecho.*'], [47.43, 48.34, 'El tiro salió *alto.*'],
  [48.86, 51.03, '«El *casco* cayó y rodó por la arena», contó.'], [51.7, 52.89, '«Cada vez que cierro los ojos,'], [53.2, 53.42, '*lo veo*».'],
  [54.31, 55.72, 'Esa tarde escapó, *herido.*'], [56.18, 58.61, 'Su teniente y la mayoría de sus compañeros *murieron* allí.'],
  [59.21, 59.94, 'A él lo *capturaron,*'], [60.3, 62.49, 'y no volvió a casa hasta *1947.*'],
  [63.41, 64.65, 'Lo llamaron la *Bestia de Omaha.*'], [65.19, 67.54, 'Él *creía* haber alcanzado a más de mil hombres.'], [67.78, 69.12, 'Muchos historiadores lo *dudan.*'],
  [69.72, 71.94, 'Pero lo que volvía en sus *pesadillas* no era un número.'], [72.43, 74.23, 'Era un *muchacho* corriendo por la playa.'],
  [75.09, 77.41, 'Hasta que un día, en un *libro* sobre el desembarco,'], [77.64, 78.46, 'encontró un *nombre:*'], [79.02, 79.8, '*David Silva.*'],
  [80.51, 81.5, 'Diecinueve años.'], [81.84, 82.77, '*Tres* heridas de bala.'], [83.28, 84.31, 'En esa misma playa.'], [85.01, 85.61, 'Y seguía *vivo.*'],
  [86.44, 87.31, '¿Le había disparado *él?*'], [87.84, 89.03, 'Nadie puede asegurarlo.'], [89.62, 90.85, 'Pero Heinrich le *escribió.*'],
  [91.54, 92.36, 'Las cartas *volvían.*'], [92.94, 93.85, 'Y siguió buscando,'], [94.46, 95.27, 'hasta que lo *encontró.*'],
  [96.17, 97.92, '¿Sabes en qué se había convertido aquel soldado?'], [98.73, 99.62, 'En *sacerdote.*'],
  [100.47, 102.0, 'Y el hombre de la *ametralladora*'], [102.0, 103.3, 'y el hombre de las *tres balas*'], [103.35, 104.48, 'se hicieron *amigos.*'],
  [105.28, 107.25, 'En 2005 se *reencontraron* en Normandía.'], [107.69, 109.88, 'Dos ancianos, donde una vez fueron *enemigos.*'], [110.31, 111.95, 'Meses después, Heinrich *murió.*'],
  [112.81, 114.85, 'La guerra los hizo enemigos en una *mañana.*'], [115.36, 117.08, 'Dejar de serlo les costó *años.*'],
  [117.85, 118.35, 'Ahora dime:'], [118.97, 120.12, 'si esa *carta* te llegara a ti,'], [120.7, 121.5, '¿la *responderías?*'],
];
