# La libreta del abuelo
Vídeo vertical (59 s) con personajes anime 3D. Historia, subtítulos y tiempos en `src/tiempos.js`; planos en `src/planos.js`.

```sh
npm install
python3 voz/corta.py && python3 tools/mezcla.py                                  # audio → public/mezcla.wav (numpy, scipy, ffmpeg)
npx esbuild src/app.js --bundle --format=iife --outfile=out/app.js
for i in 0 1 2 3; do ANCHO=540 DIR=out/lig SIN=1 node tools/render.mjs $i/4 & done; wait   # ANCHO=1080 para la final
sh tools/unir.sh out/lig out/ligera.mp4 23
```
Revisar fotogramas: `tools/muestra.mjs` (`GUIA=1` dibuja la zona segura).
Cambiar la voz: tomas en `voz/`, tiempos de palabras en `voz/palabras.json`, trozos en `voz/corta.py` (genera `public/voz.wav` y `src/palabras.js`); los inicios de frase y los planos van en `src/tiempos.js`.
Procedencia del material: `public/CREDITOS.md`.
