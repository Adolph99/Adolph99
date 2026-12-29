# El agua sí busca su nivel
Respuesta a los comentarios del reel DhfriEwNEFj (@ge0mad_). Vertical 1080×1920, un solo globo en una sola toma, 1:49. Motor de `mar-no-es-plano-video`.

Estado: voz del usuario sincronizada, versión ligera entregada, mejoras 3D hechas a petición suya y final (1080×1920 a 60 fps) entregada el 2026-12-29. El render final tarda unas 2 h; si se corta, relanzarlo sigue donde quedó.

1. Voz: `ffmpeg` recorta el silencio inicial de `audio/voz_original.wav` → `public/voz.wav`. Reconocer con `tools/reconocer.py CARPETA_PARAKEET public/voz.wav rec.json` (`sherpa-onnx==1.12.28`); el resultado ya corregido está en `audio/palabras.json`.
2. `PALABRAS=audio/palabras.json python3 tools/sincronizar.py public/voz.wav --solo-tiempos` → `src/tiempos.json`.
3. `python3 tools/mezcla.py` → `public/mezcla.wav` (−14 LUFS, música unos 18 dB por debajo de la voz, sin olas ni aire).
4. `BOR=1 node tools/hoja.mjs out/hoja.png 0.25 S00 S05 84.4` para revisar fotogramas; `node tools/render.mjs borrador|final`.

Todo se engancha a palabras (`cue('S03', 'pecera')`), sin segundos fijos. `guion.json` es lo que dice la voz de verdad («gripa», «se encuentran»). Escenas en `src/scenes/toma.ts`; puente, pecera y satélite en `src/scenes/_curvo.ts`; subtítulos y lupas en `src/Overlay.tsx`. Datos en `fuentes.md`.

Acabado 3D (nueve técnicas pedidas): biselado y subdivisión, modelado por código, materiales PBR y bombillas/LED emisivos en `src/scenes/_curvo.ts`; vidrio y agua con refracción también ahí (capas `CAPA` del motor); sombras suaves en `src/sombra.ts`; partículas (burbujas, polvo, espuma) en `src/particulas.ts`; profundidad de campo, bloom y color en `src/engine.tsx`. `haciaSol()` y `LS()` de `_curvo.ts` deben usar la misma dirección de luz. `NAT=1` y `FPS=60` en `tools/hoja.mjs` dan los fotogramas de prueba como en la final (sirve para buscar parpadeos entre fotogramas seguidos).
