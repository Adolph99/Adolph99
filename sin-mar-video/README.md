# Los países sin mar (@ge0mad_)

Vídeo vertical 1080×1920, 60 fps, 2:00. Todo son mapas vistos desde arriba, en 2D y 2.5D, con satélite y relieve reales.

- `src/scenes.py`: las 20 tomas (cámara, países, rutas, rótulos), sincronizadas con `public/voz.wav`.
- `src/engine.py`: motor OpenGL (relieve, países que se levantan, líneas, texto, color).
- `src/geo.py`: descarga y prepara las texturas (NASA, Sentinel-2), el relieve y las fronteras.
- `tools/mezcla.py`: voz, música y efectos. `public/CREDITOS.md`: procedencia y licencias.
- `publicar/`: vídeo final, portada y subtítulos opcionales (.srt).

```
pip install numpy opencv-python-headless pillow moderngl shapely rasterio
python3 src/render.py foto hoja.jpg 3.5 16 47     # fotogramas sueltos
tools/render_todo.sh                              # todas las tomas (o: render_todo.sh 3 7)
python3 tools/mezcla.py && tools/montar.sh h265   # publicar/sin_mar_h265.mp4
```
