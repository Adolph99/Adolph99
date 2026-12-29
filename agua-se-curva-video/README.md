# El agua sí busca su nivel
Respuesta a los comentarios del reel DhfriEwNEFj (@ge0mad_). Vertical 1080×1920, un solo globo en una sola toma, 1:49. Motor de `mar-no-es-plano-video`.

Estado: voz del usuario sincronizada y versión ligera generada. La final (1080p60) se hace cuando la apruebe.

1. Voz: `ffmpeg` recorta el silencio inicial de `audio/voz_original.wav` → `public/voz.wav`. Reconocer con `tools/reconocer.py CARPETA_PARAKEET public/voz.wav rec.json` (`sherpa-onnx==1.12.28`); el resultado ya corregido está en `audio/palabras.json`.
2. `PALABRAS=audio/palabras.json python3 tools/sincronizar.py public/voz.wav --solo-tiempos` → `src/tiempos.json`.
3. `python3 tools/mezcla.py` → `public/mezcla.wav` (−14 LUFS, música unos 18 dB por debajo de la voz, sin olas ni aire).
4. `BOR=1 node tools/hoja.mjs out/hoja.png 0.25 S00 S05 84.4` para revisar fotogramas; `node tools/render.mjs borrador|final`.

Todo se engancha a palabras (`cue('S03', 'pecera')`), sin segundos fijos. `guion.json` es lo que dice la voz de verdad («gripa», «se encuentran»). Escenas en `src/scenes/toma.ts`; puente, pecera y satélite en `src/scenes/_curvo.ts`; subtítulos y lupas en `src/Overlay.tsx`. Datos en `fuentes.md`.
