# Toby vuelve

Vídeo vertical 2D (46 s). Toby se cae de la camioneta en plena mudanza y vuelve a casa siguiendo el olor de su niño.
Usa el motor y el personaje de `../perrito-video`; todo lo demás (historia, lugares, animales, camioneta, ropa) es de aquí.

- `src/escenas.js`: guion, tiempos sobre la música, luces y desgaste de Toby (`CL`: pulso, mugre, flaco, bufanda).
- `src/lugares.js`, `src/fauna.js`, `src/camioneta.js`: decorados, animales y mudanza.
- `src/cuadro.js`: composición del fotograma (cabeza fija al correr, desenfoque, color).
- `tools/musica.py original.wav audio/musica.wav`: alarga la canción y la termina apagándose.
- `sh tools/render.sh out/x.mp4 540 .5 24` (prueba) · `1080 1 16` (final). `node tools/hoja.js x.jpg 4 300 t1 t2…` (fotogramas).

Antes: `npm i` en `../perrito-video`. El audio y los vídeos no se guardan en el repositorio.
