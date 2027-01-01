# En este país todavía es 2019
Vídeo vertical 9:16 para @geomad.mapas sobre los calendarios del mundo, a partir del mapa Dhnkdk1D4UD (con sus errores corregidos: `fuentes.md`). Texto para la voz: `guion_tts.txt`.

**Estado:** versión ligera con voz provisional (Piper). Voz del autor recibida y sincronizada (1:45). El autor eligió «países de colores» con la paleta del post original (`ESTILO=5`, por defecto, en `src/dibujo.py`; 0 = realista, 1–4 = los otros bocetos). Final pedida y entregada el 2027-01-01 (1080p, 60 fps, 52 MB) junto con una de menos peso (720p, 60 fps, 13 MB): `ffmpeg -i out/calendarios.mp4 -vf scale=720:-2 -c:v libx264 -crf 27 -maxrate 1400k -bufsize 2800k -c:a aac -b:a 112k -movflags +faststart out/calendarios_menos_peso.mp4`.

```
pip install moderngl opencv-python-headless shapely scikit-image rasterio pyproj piper-tts; apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri
python3 tools/voz_provisional.py es_MX-claude-high.onnx .88      # solo para el borrador
python3 tools/subtitulos.py; python3 tools/mezcla.py; python3 tools/revisa.py
ESC=.5 FPS=30 CRF=24 tools/render_todo.sh out/calendarios_ligera.mp4      # revisión
ESC=1 FPS=60 CRF=20 K=96 tools/render_todo.sh out/calendarios.mp4         # final
```
- Con la voz definitiva: dejarla en `public/voz.wav`, pasar `tools/reconocer.py` y `tools/sincronizar.py` (usa `tools/cifras.py`), poner la duración en `publicar/dur.json` (`python3 src/tiempos.py`) y repetir desde los subtítulos. Cámara, contador y rótulos se recolocan solos: todos los momentos salen de las palabras (`src/tiempos.py`).
- Cambiar siempre `ESC` también al lanzar `precarga.py`: sin él prepara los mapas a tamaño final y tarda mucho más.
- `src/escenas.py`: cámara, contador de años y rótulos. `src/engine.py` y `src/geo.py`: motor de `paises-segun-quien-video`, sin cambios.
