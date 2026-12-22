# El granjero de Omaha (Heinrich Severloh)

Vídeo vertical 1080×1920, 30 fps, 2:03. Monigote 2D sobre escenarios 3D, hecho con Remotion y three.js.

- `src/scenes/S01…S25.tsx`: las 25 escenas. `src/timing.ts`: tiempos y subtítulos.
- `src/engine.tsx`: luz, oclusión ambiental, profundidad de campo y color. `src/stick.ts`: personajes. `src/kit.ts`: mar, humo, explosiones y utilería.
- `tools/efectos.py` y `tools/mezcla.py`: sonido. `public/CREDITOS.md`: procedencia de la música y los efectos (CC0).

```
npm install
python3 tools/mezcla.py          # crea public/mezcla.wav
npx remotion render src/index.tsx Granjero out/granjero.mp4 --gl=swangle
node tools/stills.mjs hoja.png 5 30 60   # hoja de contactos en esos segundos
```
