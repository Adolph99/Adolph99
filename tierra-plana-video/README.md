# La Tierra es plana (pero no)

Vídeo vertical 1080×1920, 1:32, en bucle, para @ge0mad_. Una sola toma: un mapa plano en 3D (disco con grosor, relieve y muro de hielo) que se dobla en globo cada vez que lo desmienten.

- `src/motor.py`: mapa que se dobla (k = 0 disco, 1 esfera), cámara, luz, líneas, barcos, rótulos. `src/geo.py`: datos de la NASA (de `mapa-realista/`).
- `src/toma.py`: cámara y contenido, colocados por palabra (`cue`/`c`). `guion.json`: texto de los subtítulos.
- `tools/simbolos.py`: símbolo de quien habla (mapa plano a la derecha, globo a la izquierda), desde el segundo turno.
- `audio/`: voces originales y palabras con tiempos. `tools/repartir.py` monta el diálogo (`public/voz.wav`, `src/tiempos.json`).

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install moderngl shapely scipy pillow opencv-python-headless rasterio
FINO=1 python3 tools/mundo.py losetas && python3 tools/mundo.py juntar && python3 tools/detalle.py   # una vez, a cache/
python3 tools/subtitulos.py; python3 tools/mezcla.py
python3 src/render.py hoja out/hoja.jpg 1 20 40                       # fotogramas sueltos
ESC=.6667 FPS=30 CRF=23 tools/render_todo.sh out/ligera.mp4           # ligera
ESC=1 FPS=60 CRF=17 tools/render_todo.sh out/final.mp4                # final (si se corta, repetir: sigue donde iba)
```

Datos: Santiago–Sídney, 11.340 km en el globo y 25.679 km en el mapa polar plano (calculado). Vuelo directo: 14–15 h. Horizonte a 1,70 m de altura: 4,65 km. Un avión a 900 km/h recorre 1° cada 7,4 min. Barcos, avión y relieve van exagerados de tamaño.
