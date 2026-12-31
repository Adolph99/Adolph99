# El Caribe de noche · Parte 4

Para @geomad.mapas. En curso: guion escrito y prueba del apagón de Cuba; falta la voz para montar el vídeo completo.

- `guion.md`, `guion_tts.txt`: guion, fuentes y texto de la voz.
- `src/capas.py`, `geo.py`, `foto.py`, `motor.py`: el mapa de la parte 3, con la zona cambiada al Caribe.
- `src/apagon.py`: parpadeo y apagón de un país. `src/prueba_cuba.py`: la prueba, con tiempos de voz estimados.
- `tools/sonido_apagon.py`: zumbido con la misma curva que las luces, interruptor (earshot, `switch/industrial`) y silencio.
- `tools/prueba.sh`: genera la prueba. Los montajes de la voz y del vídeo completo (`escenas.py`, `mezcla.py`, `render_todo.sh`) se copian de la parte 3 cuando llegue la voz.

```
pip install numpy opencv-python-headless==4.14.0.94 pillow shapely rasterio
export CACHE=…                      # carpeta de descargas
python3 src/capas.py base && python3 src/capas.py piramide
tools/prueba.sh interruptor.wav out/prueba_cuba.mp4
```
