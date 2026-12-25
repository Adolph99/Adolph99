# Eres solo mi mamá

Vídeo vertical 1080×1920, 30 fps, 38,6 s. Versión propia, en español, de la idea del reel DhXEpKpApO6. Sin voces: solo globos de texto y la música del reel. Todo dibujado por código (canvas 2D).

- `src/nucleo.js`: figura articulada (con `edad` 0..1: canas), ciclo de carrera (14 claves, una zancada por pulso) y coletas (onda que viaja de la raíz a la punta).
- `src/escenas.js`: las escenas y sus tiempos (`ESC`). Pulso: 132 ppm; explosión en 14,60 s; los tres golpes en 13,24 (zapatos), 13,47 (niño) y 13,69 (coletas).
- `src/luz.js`: focos de cada escena, filo de luz, volumen y sombras proyectadas (la tabla `LUCES` está en `src/escenas.js`).
- `src/cuadro.js`: cabeza de ella clavada en un punto fijo mientras corre (`FIJO`), desenfoque de movimiento, destellos, resplandor, viñeta y grano.
- `tools/musica.py`: alarga la música y la apaga poco a poco. El audio no está en el repositorio porque es de terceros: hay que sacarlo del reel.

```
npm install
python3 tools/musica.py original.wav audio/musica.wav
sh tools/render.sh out/prueba.mp4 540 .6 24     # versión ligera
sh tools/render.sh out/final.mp4 1080 1 16      # versión final
node tools/hoja.js hoja.jpg 6 330 1 5.6 13.3    # fotogramas en esos segundos
```
