# Esto no son montañas, son personas

Vídeo vertical 1080×1920, ~1:23, para @ge0mad_. Un solo mapa 3D de densidad de población (el de `mapa-densidad/`); la cámara viaja sin cortes.

- `guion_tts.txt`: texto para la voz (sale de `src/guion.py`). Sin voz, los tiempos son estimados; al recibirla: `public/voz.wav` + `publicar/palabras.json` (`[[palabra, segundo], …]`, mismas palabras que en `guion.py`, con «95 %» como una sola) y todo se reajusta solo.
- `src/prep.py` (celdas) → `src/capas.py` (luz y costas) → `src/grupos.py` (zonas resaltadas). `src/motor.py`: motor OpenGL. `src/escenas.py`: cámara, resaltados, rótulos.

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install numpy h3 shapely moderngl pillow opencv-python-headless
export TRABAJO=…      # con data/r6.gpkg y data/countries.geojson (ver mapa-densidad/README.md) y data/land10.geojson (ne_10m_land)
mkdir -p $TRABAJO/cache; for p in prep capas grupos; do python3 src/$p.py $TRABAJO; done
python3 src/render.py $TRABAJO hoja hoja.jpg 1 20 60
ESC=.5 FPS=30 CRF=23 tools/render_todo.sh ligera.mp4
ESC=1 FPS=60 CRF=18 tools/render_todo.sh final.mp4
```

## Cifras (calculadas con Kontur Population, noviembre de 2023)
- Europa, Asia y África: 6.948 M de 8.032 M (86,5 %).
- Egipto: el 95,8 % de la población en el 4 % del territorio más denso.
- Franja costera de Abiyán a Lagos (4,4° O–4,3° E, al sur de 7,2° N): 65 M.
- Rusia: 144 M (sin Crimea; con ella, 146 M). Java con Madura: 153,6 M.
- Llanura del Ganges, con Bengala y Bangladés (contorno aproximado propio): 787 M; en el vídeo, «más de 700».
- Círculo de 3.500 km de radio con centro en 21,7° N, 99,4° E: 4.054 M (50,5 % del mundo).
