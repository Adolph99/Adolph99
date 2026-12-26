# «¿Algún día seré tan fuerte como tú?» — hijo y papá

Vídeo vertical (9:16, ≈52 s) en 3D con aspecto de dibujo: mismos monigotes de los vídeos anteriores, en volumen.
Un niño cuelga del brazo de su papá y quiere ser igual de fuerte. El papá lo entrena mientras envejece; cuando el hijo lo logra,
el papá ya es muy mayor. El hijo se deja ganar el pulso, y en la sombra vuelven a ser el papá joven y el niño colgado de su brazo.

- `src/motor.js` mallas, luz por tonos, tinta y revelado (three.js) · `src/gente.js` personajes por edad (`PAPA(0…1)`, `HIJO(años)`), manos, pelo y cinta
- `src/poses.js` posturas y ciclos · `src/escenario.js` patio, estaciones, objetos, partículas y aura · `src/escenas.js` la historia por compases · `src/video.js` página y globos
- `tools/musica.py` banda sonora: canción phonk de principio a fin, del reel DhYVYM-AE-w (la eligió el usuario; no está en el repositorio, va en `audio/cancion.wav`)
- `tools/golpes.py` mide a cuántos ms del golpe cae cada corte · `tools/repaso.js` busca cuadros negros
- `tools/hoja.js` hoja de cuadros · `tools/saltos.mjs` busca tirones y manos que no llegan · `tools/render.sh nombre ancho fps submuestras crf`

122,45 ppm, compás 1,96 s. El beat rompe en 15,3 s, la barra sube en 32,5 s y el último golpe es 50,6 s (tabla `plan` al final de `escenas.js`). Ligera: `tools/render.sh prueba 540 30 3 23`. Final: `tools/render.sh final 1080 60 2 17`.
