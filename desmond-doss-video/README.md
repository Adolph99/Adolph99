# Uno más (Desmond Doss)

Vídeo vertical 1080×1920, 30 fps, 1:58. Monigote 2D sobre escenarios 3D, hecho con Remotion y three.js.

- `src/scenes/D01…D27.tsx`: las 27 escenas. `src/timing.ts`: tiempos y subtítulos. `src/Overlay.tsx`: rótulos.
- `src/engine.tsx`: luz, oclusión ambiental, profundidad de campo y color. `src/stick.ts`: personajes y poses. `src/kit.ts`: humo, explosiones, utilería y el risco.
- `tools/armas.py` (sonidos de guerra desde grabaciones reales), `tools/voz.py`, `tools/mezcla.py`, `tools/efectos.py`: voz (con la frase regrabada en su sitio), música y efectos. `public/CREDITOS.md`: procedencia (todo CC0).

```
npm install
python3 tools/mezcla.py          # crea public/mezcla.wav
node tools/render.mjs D01 D02 D02h …      # cada escena y su arranque → out/tramos
sh tools/unir.sh                 # une todo con el sonido → out/doss.mp4
node tools/stills.mjs hoja.png 5 30 60   # hoja de contactos en esos segundos
```
