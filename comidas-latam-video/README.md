# Comidas típicas de cada país de Latinoamérica
Vídeo vertical 9:16 de 57,6 s: versión latinoamericana del reel de Instagram Deeau8LJbmF, con comida en vez de ropa. 20 países y 30 platos sobre un mapa real.

```
python3 tools/recortar.py foto.jpg public/platos/NOMBRE.png isnet.onnx [caja|-] [elipse|-]   # recorta un plato
python3 tools/voz_provisional.py CARPETA_MODELO .92               # solo si no hay voz definitiva en public/voz.wav
python3 tools/reconocer.py CARPETA_PARAKEET public/voz.wav rec.json && python3 tools/alinear.py rec.json   # segundo de cada palabra
python3 tools/subtitulos.py && python3 tools/mezcla.py
P=4 ESC=.5 FPS=30 CRF=25 tools/render_todo.sh out/comidas_ligera.mp4   # revisión
P=3 ESC=1 FPS=60 CRF=20 tools/render_todo.sh out/comidas.mp4           # final
```
- `src/escenas.py`: países, colores, posición de cada plato y cámara. Todo sale de `datos/palabras.json`: con otra voz basta con volver a alinear (y ajustar `DUR` y la duración en `tools/`).
- Cada plato entra grande y se encoge (`talla`, `CHICO`, `CHICO_CORO`); `python3 tools/choques.py` comprueba que no se encimen.
- `src/engine.py`, `src/geo.py`, `src/caida.py`: el motor de `marcas-latam-video`; `cache/` es un enlace a la suya.
- `guion_tts.txt`: texto para la voz. `fuentes.md`: datos. `public/CREDITOS.md`: autor y licencia de cada foto (hay que citarlos al publicar).
- Hace falta: `moderngl opencv-python-headless shapely scipy scikit-image rasterio onnxruntime sherpa-onnx==1.12.28 soundfile` y los paquetes `libegl1 libgl1-mesa-dri libegl-dev`.
