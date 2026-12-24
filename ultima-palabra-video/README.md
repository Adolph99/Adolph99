# La última palabra
Corto vertical 1080×1920, 30 fps, 63 s. Animación 3D con acabado anime (three.js + three-vrm), dibujada fotograma a fotograma en Chromium.

- `src/tiempos.js`: tiempos de la voz (con las pausas reajustadas) y de los planos. `src/textos.js`: título y subtítulos.
- `src/planos.js`, `src/planos2.js`: actuación, luz y cámara de cada plano (A–Z). `src/actor.js`, `src/personaje.js`: poses, manos, mirada, bufanda.
- `src/mundo.js`, `src/mundo2.js`: terminal, cuarto, ventana del bus, teléfono. `src/motor.js`: reflejos, profundidad de campo, resplandor y color.
- `tools/mezcla.py`: voz, música y efectos → `public/mezcla.wav`. Créditos en `public/CREDITOS.md`.

```
npm install
python3 tools/mezcla.py
node tools/muestra.mjs out/hoja.png 8 31 42     # hoja de fotogramas en esos segundos
node tools/render.mjs 0/1                       # todos los planos → out/tramos (0/4, 1/4… para repartir; SIGUE=1 continúa)
sh tools/unir.sh out/tramos out/final.mp4       # une y añade el sonido
```
