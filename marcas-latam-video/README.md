# Marcas que no sabías que eran latinas
Vídeo vertical 9:16 de 51 s: versión latinoamericana del reel de Instagram Deeau8LJbmF (`world_talkk`, marcas de ropa por país). 37 marcas de 13 países sobre un mapa real.

```
python3 tools/logos.py                                            # datos/perfiles -> public/logos
python3 tools/voz_provisional.py CARPETA_MODELO .92               # solo si no hay voz definitiva en public/voz.wav
python3 tools/reconocer.py CARPETA_PARAKEET public/voz.wav rec.json && python3 tools/alinear.py rec.json   # segundo de cada palabra
python3 tools/subtitulos.py && python3 tools/mezcla.py
P=4 ESC=.5 FPS=30 CRF=24 tools/render_todo.sh out/marcas_ligera.mp4   # revisión
P=3 ESC=1 FPS=60 CRF=20 tools/render_todo.sh out/marcas.mp4           # final
```
- `src/escenas.py`: países, colores, posición de cada logo y cámara. Todo sale de `datos/palabras.json`: con otra voz basta con volver a alinear (y ajustar `DUR` y la duración en `tools/`).
- `src/engine.py`, `src/geo.py`, `src/caida.py`: el motor de `somalilandia-video`.
- `guion_tts.txt`: texto para la voz. `fuentes.md`: de dónde sale el país de cada marca.
- Hace falta: `moderngl opencv-python-headless shapely scipy scikit-image rasterio sherpa-onnx==1.12.28 soundfile` y los paquetes `libegl1 libgl1-mesa-dri libegl-dev`.

Los logos salen de la foto de perfil oficial de Instagram (150 px) y se redibujan en grande; son marcas registradas de sus dueños y se usan solo para nombrarlas.
