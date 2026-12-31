# El Caribe de noche · Parte 4

Vídeo vertical 1080×1920, 2:20, para @geomad.mapas. Continúa `centroamerica-noche-3-video/`. La primera versión ligera (con Cuba al final) se entregó con la voz del autor. El guion ya tiene el orden nuevo, con Cuba al principio: falta la voz nueva y reordenar `src/escenas.py`, que sigue la voz anterior (`public/voz.wav`, `publicar/palabras.json`). Con la voz nueva, borrar antes `datos/montaje.json`.

- `guion.md`, `guion_tts.txt`: guion, fuentes y texto de la voz.
- `src/capas.py`, `geo.py`, `foto.py`, `motor.py`: el mapa de la parte 3, con la zona cambiada al Caribe. La cámara admite giro (sexta clave), para poner derecho el corazón de luz.
- `src/escenas.py`: cámara y contenido; todos los tiempos salen de las palabras de la voz. `src/apagon.py`: pestañazo y apagón de un país.
- `tools/palabras.py`: segundo de cada palabra. `tools/monta_voz.py`: abre el silencio del apagón (una sola vez, después de `palabras.py`). `tools/mezcla.py`: voz, música 18 dB por debajo y sonido del apagón.
- `tools/luz_islas.py`: luz de cada isla. `src/prueba_cuba.py`, `tools/prueba.sh`: la primera prueba del apagón.

```
pip install numpy scipy opencv-python-headless==4.14.0.94 pillow shapely rasterio sherpa-onnx
export CACHE=…                      # carpeta de descargas
python3 src/capas.py base && python3 src/capas.py piramide
for k in frontera prico trinidad jamaica nasau; do python3 src/capas.py parche $k; done
python3 tools/palabras.py MODELO && python3 tools/monta_voz.py && python3 tools/mezcla.py public/interruptor.wav      # MODELO: sherpa-onnx-nemo-fast-conformer-ctc-es-1424
ESC=.5 FPS=30 CRF=25 tools/render_todo.sh out/ligera.mp4
ESC=1 FPS=60 CRF=21 PRE=veryslow tools/render_todo.sh out/final.mp4
```
