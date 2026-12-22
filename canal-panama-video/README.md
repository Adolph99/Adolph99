# Canal de Panamá

Vídeo vertical 1080×1920, 30 fps, en preparación (falta la voz y ajustar el estilo gráfico al del canal).

- `src/timing.ts`: guion, pausas y `VOZ` (dónde está cada frase en el audio). Las escenas se enganchan a frases y palabras, no a segundos.
- `src/scenes/_canal.ts`: barco, esclusas, compuertas, agua y selva. `S01…S22.ts`: escenas. `src/geo.json`: costas de Natural Earth.
- `node tools/tiempos.mjs`: lista de tiempos. `node tools/stills.mjs hoja.png 5 30 60`: hoja de fotogramas.
