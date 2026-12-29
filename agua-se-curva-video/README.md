# El agua sí busca su nivel
Respuesta a los comentarios del reel DhfriEwNEFj (@ge0mad_). Vertical 1080×1920, un solo globo en una sola toma. Motor de `mar-no-es-plano-video`.

Estado: escenas montadas y revisadas en fotogramas sueltos con una voz provisional (Piper). Falta montar la escena S08b (barco, olas y «sí se mide»), añadida al guion después. Falta la voz del usuario, adaptar `tools/mezcla.py` (aún es la del reel anterior) y el render.

Al llegar la voz:
1. `python3 tools/reconocer.py CARPETA_PARAKEET voz.wav rec.json` (necesita `sherpa-onnx==1.12.28`)
2. `PALABRAS=rec.json python3 tools/sincronizar.py voz.wav` → `public/voz.wav` y `src/tiempos.json`. Si cambia alguna frase, corregir antes `guion.json`.
3. `BOR=1 node tools/hoja.mjs out/hoja.png 0.25 S00 S05` para revisar; después mezcla y `node tools/render.mjs borrador`.

Todo se engancha a palabras (`cue('S03', 'pecera')`), sin segundos fijos. Escenas en `src/scenes/toma.ts`; puente, pecera y satélite en `src/scenes/_curvo.ts`; subtítulos y lupas en `src/Overlay.tsx`. Datos en `fuentes.md`.
