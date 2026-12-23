# La línea que dio origen a Brasil

Vídeo vertical 1080×1920, 1:53, para @ge0mad_. Todo sobre el mapa realista visto desde arriba (motor de `mapa-realista/` y `desiertos-video/`, rama `claude/sleepy-archimedes-l5lifq`).

- `guion.txt`: texto de la voz. `public/voz.wav`: voz del autor.
- `src/escenas.py`: cámara, tiempos y contenido de cada momento, en segundos de la voz.
- `src/engine.py`: motor; aquí añade meridianos sobre el relieve (`mer`), color a cada lado de la línea (`lado`), América que se borra (`amer`) y países que crecen (`crec`).
- `src/capas.py`: máscara de América, orden del avance de Brasil y mitades de Brasil. `src/nave.py`: nao en 3D.
- `tools/mapa_antiguo.py`: recreación propia de un mapa europeo de hacia 1490. `tools/reconocer.py` + `tools/sincronizar.py` + `tools/subtitulos.py`: subtítulos palabra a palabra. `tools/mezcla.py`: sonido.

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install moderngl shapely scipy pillow opencv-python-headless==4.14.0.94 rasterio
tools/hojas.sh /tmp/hoja 1 30 60                                          # fotogramas sueltos
ESC=.667 FPS=30 CRF=24 tools/render_todo.sh out/linea_brasil_ligera.mp4   # ligera, 720×1280
ESC=1 FPS=60 CRF=18 tools/render_todo.sh out/linea_brasil.mp4             # versión final
```

## Datos
- Las dos líneas se miden desde Cabo Verde: 100 leguas (1493) ≈ 31° O y 370 leguas (1494) ≈ 46,6° O. Diferencia: 270 leguas ≈ 1.500 km. Nunca se fijaron con exactitud.
- Con 46,6° O, el 25 % del Brasil actual queda al este (entre 11 % y 36 % según la posición que se tome).
- El avance hacia el oeste es una animación aproximada, no una frontera documentada año a año.
- China y Japón aparecen donde Colón los esperaba, de forma aproximada.
