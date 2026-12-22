# Canal de Panamá

Vídeo vertical 1080×1920, 60 fps, 114 s, en el estilo del canal Geomad: mapas de satélite reales con acercamientos, y escenas 3D de las esclusas como apoyo.

- `src/timing.ts`: guion, pausas y `VOZ` (dónde está cada frase en `public/voz.wav`). **Manda la imagen**: cada frase se coloca donde la necesita la explicación; para dar más aire, se sube su pausa.
- `src/tierra.ts`: globo y parches de foto satelital (región, istmo, canal, Gatún, Miraflores) con relieve y atmósfera. `src/mapa.ts`: ruta, perfil de alturas y barco sobre el mapa.
- **Color Geomad** (medido en la portada del reel): mar ≈ rgb(21,45,84), selva ≈ (31,50,41), tierra seca ≈ (98,85,66), espacio negro con halo azul. Está en el sombreador de `src/tierra.ts` y en `LOOK_E`.
- `src/esclusas.ts`, `src/barco.ts`: esclusas, agua con reflejos, selva y portacontenedores (alturas exageradas ×2). `src/scenes/S01…S22.ts`: escenas.
- `src/hud.ts`: rótulos anclados al mundo 3D. `src/Overlay.tsx`: subtítulos palabra a palabra.

## Uso

- `npm install`, y `node tools/tiempos.mjs` para ver los tiempos.
- `node tools/stills.mjs hoja.png 5 30 60`: hoja de fotogramas.
- `python3 tools/musica.py` (FluidSynth), `python3 tools/efectos.py` (efectos tonales, sin ruido) y `python3 tools/mezcla.py`: sonido.
- `node tools/render.mjs [S05 …]`: rinde escenas en paralelo y monta `out/canal.mp4`.
- Texturas: `tools/sat.py` (mosaico anual), `tools/sat2.py` (tomas nítidas de un solo día), `tools/ele.py` (relieve), `tools/texturas.py` (quita nubes, color, agua, relieve), `tools/materiales.py` (hormigón, roca, hierba, hojas) y `tools/ruta.py` (ruta por el agua).

Créditos en `public/CREDITOS.md`.
