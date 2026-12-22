# Los desiertos están en la misma línea

Vídeo vertical 1080×1920, 2:49, para @ge0mad_. Todo sobre un mapa real visto desde arriba. Motor en Python (moderngl), el mismo de «Los países sin mar».

- `src/engine.py`: mapa con relieve, territorios que se levantan, rótulos y corrientes de aire (`corriente`, `estelas`, nubes). `src/geo.py`: imagen, relieve y fronteras.
- `src/volumen.py`: nubes, niebla y polvo con volumen (densidad 3D, luz y sombra).
- `src/zonas.py`: contornos de los desiertos y las selvas. `src/escenas.py`: cámara, tiempos y contenido de cada momento.
- `src/precarga.py`: calcula una vez las losetas del mapa (color, sombreado fino y fondo marino).
- `tools/subtitulos.py`: `publicar/palabras.json` (segundo de cada palabra) → subtítulos incrustados y .srt.
- `tools/mezcla.py`: voz + música + golpes suaves (sin sonidos de cámara). `cache/` (descargas) no se guarda en git; `CACHE` permite reutilizar otra.

```
python3 src/render.py hoja hoja.jpg 1 30 60                 # fotogramas sueltos
ESC=.667 FPS=30 CRF=24 tools/render_todo.sh out/desiertos_ligera.mp4 # ligera, 720×1280
ESC=1 FPS=60 CRF=18 tools/render_todo.sh out/desiertos.mp4  # versión final
```
