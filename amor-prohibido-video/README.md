# Amor prohibido — reel 9:16

Remotion (1080×1920, 30 fps, 1:28,5). `npm install && npm run build` → `out/amor-prohibido.mp4`.

- `src/timing.ts`: tiempos de escenas y subtítulos (segundos globales de la voz).
- `src/components/`: personajes, hilo, fondos, subtítulos. `src/scenes/S01–S13`: una escena por archivo.
- `tools/stills.mjs`: hoja de fotogramas de prueba (`node tools/stills.mjs out/x.png 1.4 9.3 …`).
- `public/mezcla.wav`: voz + piano a −14 LUFS. Piano: "Emotional Piano" (versión solo), de Centurion_of_war, CC0, https://opengameart.org/content/emotional-piano-0
- `remotion.config.ts` fija la ruta del navegador del contenedor en la nube; en otro PC, borra la línea `setBrowserExecutable`.
