# El mar subiendo y bajando en la historia
Vídeo vertical (1080×1920, 60 fps, 91 s), sin locutor: una sola toma sobre un globo terráqueo 3D. El mar baja 120 m (puente de Bering, Inglaterra unida a Europa, Florida gigante) y después sube hasta +70 m.

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri fluidsynth fluid-soundfont-gm
pip install moderngl scipy pillow opencv-python-headless rasterio numba pretty_midi
bash tools/datos.sh          # descarga los datos y calcula las capas en cache/ (unos 5 min)
python3 tools/musica.py      # public/musica.wav
bash tools/render.sh         # publicar/nivel_del_mar.mp4 (continúa donde se quedó si se corta)
python3 src/video.py foto 27,43,58,71 hoja.jpg     # fotogramas sueltos
```

- `src/baja.py`: descarga. `src/capas.py`: para cada punto, a qué nivel exacto se inunda (solo cuenta el agua conectada con el océano; las cuencas cerradas quedan como lagos), ríos del fondo descubierto, hielo, color y luz.
- `src/globo.py`: motor del globo (relieve, mar a cualquier nivel, hielo, atmósfera, desenfoque de movimiento).
- `src/video.py`: cámara (`CAM`), nivel del mar (`NIVEL`), textos (`FRASES`, `FECHAS`, `LUGARES`, `CIUDADES`).
- `tools/saltos.py`: busca saltos o parpadeos en la toma.

## Qué es real y qué es interpretación
- Reales: relieve, costas a cada nivel, contorno del hielo hace ~21.000 años y ciudades que quedan bajo el agua.
- Aproximado: se usa el relieve de hoy (no se corrige el hundimiento del terreno por el peso del hielo); el avance y retroceso del hielo entre los dos extremos es una animación; el color y los ríos del fondo descubierto son una reconstrucción a partir del terreno vecino y de la pendiente.
- Europa se muestra hace ~17.000 años, con el hielo ya en retirada: en el máximo, el hielo tapaba buena parte de Gran Bretaña.
- El relieve está exagerado en vertical para que se aprecie desde esta altura.
