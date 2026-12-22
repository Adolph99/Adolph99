// Todos los tiempos en segundos GLOBALES del video (la voz empieza en 0).
export const FPS = 30;
export const DURATION = 88.5;
export const FADE = 0.3; // fundido entre escenas

export const SCENES = [
  {id: 'S01', from: 0, to: 3.75},
  {id: 'S02', from: 3.75, to: 9.9},
  {id: 'S03', from: 9.9, to: 14.75},
  {id: 'S04', from: 14.75, to: 19.9},
  {id: 'S05', from: 19.9, to: 27.85},
  {id: 'S06', from: 27.85, to: 34.4},
  {id: 'S07', from: 34.4, to: 43.35},
  {id: 'S08', from: 43.35, to: 49.35},
  {id: 'S09', from: 49.35, to: 56.7},
  {id: 'S10', from: 56.7, to: 65.0},
  {id: 'S11', from: 65.0, to: 72.5},
  {id: 'S12', from: 72.5, to: 76.6},
  {id: 'S13', from: 76.6, to: DURATION},
] as const;

// [inicio, fin, texto]. *palabra* = resaltada.
export const CAPTIONS: [number, number, string][] = [
  [0.15, 1.62, 'Hay amores que no se *rompen,*'],
  [2.41, 3.11, 'se *guardan.*'],
  [4.1, 5.88, 'No porque no fueran *reales,*'],
  [6.47, 8.37, 'sino porque llegaron en el *momento…*'],
  [10.15, 12.54, 'La psicología tiene un *nombre* para esto.'],
  // 13.18 "Amor prohibido." lo pinta la escena S03 como título
  [15.12, 17.84, 'Y dicen que duele *más* que una ruptura normal.'],
  [18.83, 19.41, '¿Sabes por qué?'],
  [20.18, 22.35, 'Porque en una ruptura lloras lo que *tuviste.*'],
  [23.14, 23.76, 'En este,'],
  [24.6, 26.7, 'lloras todo lo que *nunca* va a pasar.'],
  [28.31, 30.83, 'Dos personas pueden amarse *de verdad,*'],
  [31.41, 33.87, 'y aún así, no poder estar *juntas.*'],
  [34.73, 35.92, 'No porque no se quieran,'],
  [36.43, 38.57, 'sino porque hay *promesas,* hay *fe,*'],
  [39.18, 41.1, 'hay *otras vidas* que no se pueden romper'],
  [41.1, 42.66, 'sin romper a *alguien más.*'],
  [43.79, 44.88, 'Y entonces eligen'],
  [45.25, 46.33, '*no* elegirse…'],
  [47.22, 48.85, 'aunque se *mueran* por hacerlo.'],
  [49.71, 51.7, 'Lo más *cruel* es esto:'],
  [52.32, 54.24, 'cuando no puedes tener a alguien,'],
  [54.58, 56.15, 'tu cerebro lo *idealiza.*'],
  [57.04, 58.93, 'No extrañas a la persona *real,*'],
  [59.46, 62.16, 'extrañas la versión *perfecta* que creaste en tu cabeza.'],
  [63.13, 64.4, 'Por eso *nunca* se olvida.'],
  [65.43, 66.89, 'Porque nunca se *gastó.*'],
  [67.49, 69.2, 'Nunca discutieron por cosas tontas.'],
  [69.45, 70.55, 'Nunca se aburrieron.'],
  [70.93, 71.97, 'Nunca se fallaron.'],
  [72.94, 74.11, 'Quedó *perfecto*'],
  [74.93, 76.0, 'porque quedó *incompleto.*'],
  [76.99, 80.06, 'Estás viviendo el amor más *difícil* de todos.'],
  [80.76, 82.22, 'El que se siente *completo,*'],
  [83.13, 84.23, 'pero que tienes que vivir'],
  [84.99, 85.62, '*a medias.*'],
];
