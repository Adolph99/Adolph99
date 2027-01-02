// Tiempos del guion. Cuando llegue la voz, basta con cambiar aquí el segundo en que empieza y acaba cada frase:
// las escenas se cortan según estas marcas. K estira o encoge todo por igual.
export const K = .92;
export const F = [ // [empieza, acaba, texto]   *palabra* = resaltada   | = salto de línea
  [.6, 4.0, 'Cuando ella murió,|su hermana me dio su teléfono.'],
  [4.3, 6.5, 'Había una carpeta|con *mi nombre*.'],
  [6.8, 9.8, 'Dentro, *ciento doce*|capturas de pantalla.'],
  [10.1, 13.0, 'Y en ninguna|yo le decía *nada*.'],
  [13.6, 16.5, 'Nos conocíamos|desde hacía ocho años.'],
  [17.0, 18.75, 'Cada noche, a las once,'],
  [18.85, 20.25, 'yo abría su chat'],
  [20.35, 22.2, 'y escribía: *«Te amo»*.'],
  [22.6, 24.2, 'Lo miraba un rato.'],
  [24.6, 25.9, 'Lo borraba.'],
  [26.3, 28.3, 'Y le mandaba: *«Descansa»*.'],
  [28.7, 31.6, 'Ella siempre contestaba:|*«Tú también»*.'],
  [32.2, 35.0, 'Un día le ofrecieron|trabajo en otro país.'],
  [35.5, 37.6, 'La acompañé|a la estación.'],
  [38.0, 39.8, 'Antes de subir,|me preguntó:'],
  [40.0, 42.5, '*«¿No tienes nada|que decirme?»*'],
  [43.0, 44.9, 'Lo tenía *todo*.'],
  [45.4, 47.8, 'Le dije: *«Buen viaje»*.'],
  [48.3, 49.5, 'Ella sonrió,'],
  [49.6, 51.0, 'como sonríe la gente'],
  [51.05, 53.3, 'que ya no va|a esperar más.'],
  [54.2, 56.4, 'No volví a verla.'],
  [57.6, 60.2, 'Esa noche, con su|teléfono en la mano,'],
  [60.3, 62.5, 'abrí las capturas|una por una.'],
  [62.9, 64.75, 'Todas eran de|nuestro chat.'],
  [64.9, 66.7, 'Todas, *a las once*.'],
  [67.1, 69.3, 'Y en todas, debajo|de mi nombre,'],
  [69.4, 70.75, 'ponía lo mismo:'],
  [71.0, 73.5, '*«Escribiendo…»*'],
  [74.2, 75.9, 'Ella estaba ahí.'],
  [76.2, 78.3, 'Cada noche,|del otro lado,'],
  [78.4, 82.0, 'esperando a que yo|*no lo borrara*.'],
  [82.8, 84.9, 'Entonces abrí|nuestro chat.'],
  [85.2, 87.0, 'Había un mensaje|sin enviar,'],
  [87.1, 88.9, 'del día de la estación:'],
  [89.4, 93.2, '*«Si me lo pides,|me quedo»*.'],
  [94.4, 95.9, 'He olvidado casi todo'],
  [96.0, 98.2, 'lo que le dije|en ocho años.'],
  [98.9, 101.9, 'Pero las palabras|que nunca dije…'],
  [102.9, 106.6, 'son las que más|*recuerdo*.'],
].map(([a, b, s]) => [a * K, b * K, s]);
/** Planos: id y segundo en que entra, en los mismos segundos que las frases (antes de aplicar K). */
export const FPS = 30, FIN = 109;
export const PLANOS = [['puerta', 0], ['carpeta', 4.15], ['rejilla', 6.65], ['nada', 10.0], ['azotea', 13.3], ['cuarto', 16.8], ['teclea', 18.8], ['cara', 22.45], ['borra', 24.45], ['espera', 28.6], ['responde', 29.9], ['carta', 31.9], ['anden', 35.25], ['tren', 37.8], ['pregunta', 39.9], ['todo', 42.75], ['viaje', 45.25], ['sonrie', 48.0], ['seva', 53.7], ['vuelve', 57.1], ['una', 60.25], ['capturas', 62.7], ['nombre', 66.9], ['entiende', 72.7], ['ella', 73.95], ['pared', 76.1], ['chat', 82.55], ['oculto', 91.3], ['final1', 94.05], ['final2', 98.6], ['manda', 100.35], ['final3', 102.55]].map(([i, a]) => [i, Math.round(a * K * FPS) / FPS]);
export const DUR = Math.round(FIN * K * FPS) / FPS;
