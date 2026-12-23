# Cuatro mil votos · Parte 3 — «La cerradura del otro lado»

Reel vertical (1080×1920, 60 fps, ~2:10) en Remotion + SVG, con el estilo de las partes 1 y 2 y luz 2.5D: volumen y contorno en las figuras, sombras proyectadas, piedras en relieve, fondos desenfocados y rayos de sol.

- `plan/guion_parte3.txt`: texto que lee la voz. `plan/guion_parte4_borrador.txt` y `src/escenas4.tsx`: material apartado para la Parte 4 (no se monta aquí).
- `src/volumen.tsx`: sistema de luz. `src/arte.tsx` y `src/adentro.tsx`: personajes y decorados. `src/escenas.tsx`: los planos, anclados a palabras del guion. `src/index.tsx`: subtítulos, títulos y acabado.

Cambiar la voz:

    python3 tools/pausas.py voz_original.wav public/voz.wav
    python3 tools/reconocer.py MODELO_PARAKEET public/voz.wav r.json && python3 tools/alinear.py r.json public/voz.wav
    python3 tools/mezcla.py

Vídeo:

    npm install
    node tools/stills.mjs hoja.jpg 2 10 20      # fotogramas de control
    node tools/render.mjs 0.5 out/video.mp4     # versión ligera, sin audio
    npx remotion bundle src/index.tsx --out-dir out/bundle && tools/final.sh out/final.mp4   # final 1080p60 con audio
