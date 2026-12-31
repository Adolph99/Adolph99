# El Caribe de noche, empezando por Cuba

Vídeo vertical 1080×1920, 2:10, para @geomad.mapas. Otra versión de `caribe-noche-4-video/`, pedida por el autor como vídeo aparte: abre con Cuba y el apagón, y luego responde la pregunta de la parte 3. Voz del autor en `public/voz.wav`.

- `src/` y `tools/`: los de `caribe-noche-4-video/`; cambia `src/escenas.py` (orden, cámara y rótulos). Fuentes de los datos en `guion.md`.
- Con una voz nueva: borrar `datos/montaje.json`, pasar `tools/palabras.py MODELO`, `tools/monta_voz.py` y `tools/mezcla.py public/interruptor.wav`.

```
export CACHE=…      # la misma carpeta de descargas de la parte 4
ESC=.5 FPS=30 CRF=25 tools/render_todo.sh out/ligera.mp4
ESC=1 FPS=60 CRF=18 PRE=medium K=64 tools/render_todo.sh out/final.mp4
```
