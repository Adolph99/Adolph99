# Los desiertos están en la misma línea

Vídeo vertical 1080×1920, 30 fps, 2:49, para @ge0mad_. Todo sobre un mapa real visto desde arriba, hecho con three.js.

- `src/mapa.js`: mapa con relieve, estelas de aire y nubes. `src/main.js`: cámara, tiempos, capas y rótulos.
- `tools/texturas.py`: hornea `public/tex`. `tools/mezcla.py`: sonido. `tools/render.mjs`: exporta.

```
npm install
python3 tools/mezcla.py                                  # crea public/mezcla.wav
node tools/render.mjs hoja hoja.jpg 1 30 60              # fotogramas sueltos
node tools/render.mjs video out/mudo.mp4 1080 30         # vídeo sin sonido
ffmpeg -i out/mudo.mp4 -i public/mezcla.wav -c:v copy -c:a aac -b:a 192k -shortest out/desiertos.mp4
```
