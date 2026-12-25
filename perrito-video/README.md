# Toby (el perro y su dueño)

Vídeo vertical 1080×1920, 30 fps, 38,6 s, hermano de `solo-una-mama-video`: misma música y mismo motor (canvas 2D), con un perro (Toby) y su dueño. Sin voces.

- `src/perro.js`: perro articulado (galope de una zancada por pulso, orejas, cola y pañuelo que ondean; `edad` = canas, `cria` = cachorro).
- `src/escenas.js`: la historia, sus tiempos (`ESC`) y luces (`LUCES`).
- `src/decorados.js`, `src/lucesbase.js`: decorados y luces adaptados del otro vídeo.
- `src/nucleo.js`, `src/luz.js`, `src/cuadro.js`: figura humana, iluminación y composición. `FIJO` = punto donde queda clavada la cabeza de Toby al correr.
- El audio no está en el repositorio (es de terceros): `tools/musica.py`.

```
npm install
sh tools/render.sh out/prueba.mp4 540 .5 24     # versión ligera
sh tools/render.sh out/final.mp4 1080 1 16      # versión final
```
