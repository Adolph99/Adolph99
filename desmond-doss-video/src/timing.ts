// Tiempos en segundos GLOBALES (la voz empieza en 0).
export const FPS = 30;
export const DURATION = 118.6;
export const FADE = 0.2;
export const SCENES = [
  {id: 'D01', from: 0, to: 2.4}, {id: 'D02', from: 2.4, to: 5.0}, {id: 'D03', from: 5.0, to: 8.0}, {id: 'D04', from: 8.0, to: 14.7},
  {id: 'D05', from: 14.7, to: 17.95}, {id: 'D06', from: 17.95, to: 21.75}, {id: 'D07', from: 21.75, to: 26.2}, {id: 'D08', from: 26.2, to: 29.45},
  {id: 'D09', from: 29.45, to: 32.6}, {id: 'D10', from: 32.6, to: 35.6}, {id: 'D11', from: 35.6, to: 39.6}, {id: 'D12', from: 39.6, to: 43.9},
  {id: 'D13', from: 43.9, to: 46.4}, {id: 'D14', from: 46.4, to: 50.65}, {id: 'D15', from: 50.65, to: 53.4}, {id: 'D16', from: 53.4, to: 57.3},
  {id: 'D17', from: 57.3, to: 60.8}, {id: 'D18', from: 60.8, to: 69.1}, {id: 'D19', from: 69.1, to: 75.6}, {id: 'D20', from: 75.6, to: 80.05},
  {id: 'D21', from: 80.05, to: 86.0}, {id: 'D22', from: 86.0, to: 92.75}, {id: 'D23', from: 92.75, to: 99.65}, {id: 'D24', from: 99.65, to: 103.8},
  {id: 'D25', from: 103.8, to: 107.55}, {id: 'D26', from: 107.55, to: 112.45}, {id: 'D27', from: 112.45, to: DURATION},
] as const;
// [inicio, fin, texto]. *palabra* = resaltada.
export const CAPTIONS: [number, number, string][] = [
  [0.02, 2.15, 'Un muchacho fue a la guerra *sin un arma.*'], [2.61, 4.63, 'Uno de los suyos le juró que *no volvería vivo.*'], [5.23, 7.47, 'No sabía que ese muchacho iba a *salvarlos.*'],
  [8.2, 10.43, 'Había entrado al ejército con una sola *condición:*'], [10.66, 11.93, '*jamás* tocaría un fusil.'], [12.43, 14.24, 'Su fe le decía: *no matarás.*'],
  [14.96, 15.76, 'Y se *rieron* de él.'], [16.24, 17.81, 'Le lanzaban *zapatos* mientras rezaba.'], [18.1, 18.91, 'Intentaron *echarlo.*'], [19.39, 21.36, 'Hasta su propio *capitán* pidió que se lo llevaran.'],
  [22.03, 22.9, 'Pero el muchacho se *quedó.*'], [23.6, 24.26, 'No para matar.'], [24.84, 25.5, 'Para *curar.*'],
  [29.66, 30.96, 'Frente a ellos, un *acantilado.*'], [31.41, 32.29, 'Arriba, el *enemigo.*'], [32.84, 33.6, 'Los hombres *trepan.*'], [34.06, 34.96, 'Y la cima *estalla.*'],
  [35.83, 37.45, 'Llega la orden: *¡retirada!*'], [38.16, 39.21, 'Bajan todos los que *pueden.*'], [39.89, 41.32, 'Arriba quedan decenas de *heridos.*'], [41.9, 43.23, 'Y *nadie* va a volver por ellos.'],
  [44.36, 44.71, 'Nadie...'], [45.28, 45.77, '*menos uno.*'],
  [46.68, 47.88, 'El muchacho corre hacia el *humo.*'], [48.37, 49.11, 'Encuentra a un *herido.*'], [49.33, 50.53, 'Lo arrastra hasta el *borde.*'], [50.83, 51.87, 'Lo ata a una *cuerda.*'], [52.28, 52.74, 'Y lo *baja.*'],
  [53.74, 54.57, 'Ya podía *salvarse.*'], [55.3, 55.98, 'Pero mira *atrás.*'], [56.6, 56.98, 'Y *reza:*'], [57.62, 60.07, '«Señor, ayúdame a salvar a *uno más*».'],
  [61.06, 61.42, 'Y *vuelve.*'], [62.21, 62.8, '*Uno más.*'], [63.56, 64.32, 'Las balas silban.'], [65.06, 65.67, '*Uno más.*'], [66.39, 67.09, 'Cae el sol.'], [67.92, 68.5, '*Uno más.*'],
  [69.39, 71.1, 'Así, durante unas *doce horas.*'], [71.82, 72.69, '¿Sabes a *cuántos* bajó?'], [73.4, 74.94, 'Se calcula que a *setenta y cinco.*'],
  [75.97, 77.19, 'Y entre ellos estaba su *capitán.*'], [77.98, 79.38, 'El mismo que había querido *echarlo.*'],
  [80.41, 82.45, 'Días después, una *granada* cae a sus pies.'], [83.05, 84.34, 'Intenta apartarla de una *patada.*'], [84.99, 85.41, 'Y *estalla.*'],
  [86.39, 87.54, 'Herido, lo llevan en *camilla.*'], [88.34, 89.5, 'Entonces ve a otro *soldado,*'], [90.08, 90.55, '*peor* que él.'], [91.28, 92.1, 'Y le cede su *lugar.*'],
  [93.15, 94.39, 'Después le destrozan un *brazo.*'], [94.91, 97.01, 'Y el muchacho que *jamás* quiso un fusil'], [97.54, 99.19, 'se lo entablilla con la *culata* de uno.'],
  [100.02, 101.94, 'Y se arrastra casi *trescientos metros,*'], [102.24, 103.08, 'hasta ponerse a *salvo.*'],
  [107.85, 109.65, 'El presidente le entrega la *Medalla de Honor.*'], [110.42, 111.94, 'A un soldado que *nunca* disparó una bala.'],
  [112.96, 113.95, 'Aquel muchacho se llamaba'],
];
