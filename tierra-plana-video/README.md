# Si la Tierra fuera plana
Vertical 1080×1920, 93 s, un solo planeta que cambia de forma (globo ↔ disco ↔ colapso ↔ bola). A partir de la idea del reel DfSUctquziQ; guion y cálculos propios (`fuentes.md`). Motor de `agua-se-curva-video`.

1. Tiempos: `W=voz16.wav O=audio/palabras.json python3 tools/reconocer.py` (faster-whisper) → `python3 tools/tiempos.py` → `src/tiempos.json`.
2. Texturas ya hechas en `public/datos/` (`tools/baja_nasa.py`, `tools/texturas.py`, `tools/mimas.py`). Inclinación de la gravedad: `tools/inclinacion.py` → `src/inclinacion.json`.
3. `python3 tools/mezcla.py` → `public/mezcla.wav` (−14 LUFS, música 17 dB por debajo de la voz; el golpe del tema cae en el hundimiento).
4. `NAT=1 node tools/hoja.mjs out/hoja.png 0.4 30 53.4` para fotogramas sueltos; `node tools/render.mjs borrador|final` (4 min / unos 25 min; si se corta, al relanzarlo sigue).

La forma está en `src/glsl.ts`; cámara, escenas y rótulos en `src/scenes/toma.ts`; subtítulos en `src/Overlay.tsx`. Disco con proporciones reales (radio 20 015 km, grosor 860 km); el monte de agua va exagerado unas 18 veces y los once Everest a su misma escala.
