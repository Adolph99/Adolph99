# «¿Algún día seré tan fuerte como tú?» — hijo y papá

Vídeo vertical (9:16, ≈52 s) en 2D plano, con los muñecos de los vídeos de la mamá y el papá (Node + `@napi-rs/canvas`, instalado en `../papa-video`): solo de perfil, de frente o de espaldas, sin perspectiva.
Un niño cuelga del brazo de su papá y quiere ser igual de fuerte. El papá lo entrena mientras envejece; cuando el hijo lo logra,
el papá ya es muy mayor. El hijo se deja ganar el pulso, y en la sombra vuelven a ser el papá joven y el niño colgado de su brazo.

**Versión buena, 2D: `plano/`** (motor de figuras: `../papa-video/src/nucleo.js`)
- `gente.js` personajes por edad (`HIJO(años)`, `PAPA(0…1)`), perfil, frente, flexión y sentado · `cosas.js` objetos, aura, polvo y golpes · `lugares.js` cielos, árboles, valla y tiempo
- `escenas.js` la historia por compases y la tabla `plan` · `cuadro.js` capas, luz, globos y cámara
- `hoja.js` hoja de cuadros · `zona.js` cuadros seguidos de un plano · `saltos.js` busca tirones de codos, manos y rodillas · `render.sh nombre ancho fps submuestras crf`

**Versión 3D anterior:** `src/` en el navegador (three.js), con `tools/hoja.js`, `tools/tramo.js`, `tools/saltos.mjs`, `tools/repaso.js` y `tools/render3d.sh`

**Música:** `tools/musica.py`, canción phonk de principio a fin, del reel DhYVYM-AE-w (la eligió el usuario; no está en el repositorio, va en `audio/cancion.wav`) · `tools/golpes.py` mide a cuántos ms del golpe cae cada corte

122,45 ppm, compás 1,96 s. El beat rompe en 15,3 s, la barra sube en 32,5 s y el último golpe es 50,6 s (tabla `plan` al final de `escenas.js`). Ligera: `plano/render.sh prueba 540 30 3 25`. Final: `plano/render.sh final 1080 60 3 16`.
