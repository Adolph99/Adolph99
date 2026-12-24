# Sin conexión

Vídeo vertical 1080×1920, 30 fps, 30,9 s. Dibujo 2D a línea hecho con Remotion (SVG, sin imágenes). Versión propia, redibujada desde cero, del reel Dbr9fKrTl9I (@whoopspay_), con sus mismos tiempos: chatea en la cama, lo llaman, el móvil se le deshace en las manos y se despierta con la alarma de las 5:30.

- `src/Lado.tsx`, `src/Manos.tsx`, `src/Despertar.tsx`: los planos. `src/index.tsx`: tiempos y transiciones. `src/ink.tsx`: el trazo.
- `tools/mezcla.py`: canción (desde 2:20,11), avisos de mensaje y vibración, estos dos sintetizados.

La canción no está en el repositorio: «Love Me Not (feat. Rex Orange County)», Ravyn Lenae.

```
npm install
python3 tools/mezcla.py <canción>     # crea public/mezcla.wav
npx remotion render src/index.tsx SinConexion out/ligera.mp4 --scale=0.5 --crf=23
npx remotion render src/index.tsx SinConexion out/final.mp4 --crf=16
node tools/stills.mjs hoja.png 5 13 25   # hoja de fotogramas
```
