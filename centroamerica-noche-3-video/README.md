# Centroamérica de noche · Parte 3

Vídeo vertical 1080×1920, 2:59, para @ge0mad_. Continúa `sudamerica-noche-2-video/`: un solo mapa nocturno real y la cámara va de un lugar a otro.

Decisiones: el país **no se ilumina** al nombrarlo, solo se dibuja su límite; con acercamientos; terreno muy oscuro (`OSC=.3 RAMPA=1.6`); letra Barlow Condensed sin cajas; todo lo importante dentro de la zona segura (`tools/hoja_zona.py`).

- `guion.md`, `guion_tts.txt`: guion, fuentes y texto de la voz.
- `src/capas.py`: capas del mapa y parches de detalle. `src/foto.py`: acabado de foto aérea del mapa de día, el mismo de `mapa-realista/` (rama `claude/sleepy-archimedes-l5lifq`). `src/geo.py`: descargas, relieve y fronteras. `src/motor.py`: cámara, luces, trazos, rótulos. `src/escenas.py`: cámara, tiempos y contenido.
- `datos/tiempos_guia.json`: palabras de la primera toma de voz, sobre la que se marcaron las escenas; `escenas.py` las lleva al ritmo de la voz actual.
- `datos/palabras_cuerpo.json`: palabras de la voz sin el gancho nuevo; `escenas.py` calcula con ella cuánto se corre el cuerpo del vídeo.
- `datos/trazos.json`: Panamericana, canal, río San Juan, orilla del lago, ciudades mayas y volcanes.
- `tools/palabras.py`: segundo de cada palabra. `tools/lago.py`: orilla del lago desde Sentinel-2. `tools/mezcla.py`: voz + música, sin efectos. `tools/reparto.py`: reparto de la luz entre las dos costas.

```
export CACHE=…                                   # carpeta de descargas (no se guarda en git)
python3 src/capas.py base && python3 src/capas.py piramide
for k in escondida panama costarica ometepe guatemala peten belice sanpedro tegucigalpa; do python3 src/capas.py parche $k; done
ESC=.33 python3 src/render.py hoja hoja.jpg 12 48 109
ESC=.5 FPS=30 CRF=25 tools/render_todo.sh out/ligera.mp4
ESC=1 FPS=60 CRF=21 PRE=veryslow tools/render_todo.sh out/final.mp4
tools/render_gancho.sh      # si solo cambió el gancho: reutiliza los tramos finales ya hechos
```
