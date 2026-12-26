# El latido de la Tierra
Vídeo vertical sobre el «latido» anual del planeta, a partir de un post de @desde_la_ciencia sobre la instalación YOU:MATTER (Marshmallow Laser Feast). No usa imágenes de la obra: el brillo son datos de la NASA. Una sola toma sobre el globo.

```
apt-get update && apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install moderngl scipy pillow opencv-python-headless requests
python3 src/baja.py && python3 src/hornea.py          # datos en cache/ (no va en git)
python3 src/video.py plan                             # tiempos y subtítulos
python3 src/video.py hoja out/h.jpg 0 12 25 50        # fotogramas; avisa de textos fuera de la zona segura
python3 tools/mezcla.py && tools/render.sh publicar/latido_tierra_ligera.mp4
ESC=1 FPS=60 CRF=17 tools/render.sh publicar/latido_tierra.mp4      # final
```
- `guion.json` / `guion_tts.txt`: texto. Los tiempos se estiman por sílabas hasta que haya voz: entonces, `public/voz.wav` y `datos/palabras.json` (`[escena, palabra, inicio, fin]`).
- `src/globo.py`: motor. `src/video.py`: cámara, semana del año, satélite, CO₂ y textos, todo enganchado a palabras.

## Datos
- «El doble que en enero»: cálculo propio, suma mundial de GPP de julio entre la de enero de 2023 = 2,0 (`datos/pulso.json`).
- El 40 % del maíz frente a la Amazonía es de fluorescencia en julio: Guanter et al., PNAS 2014 (nota de NASA/JPL).
- El mapa muestra fotosíntesis estimada desde satélite, no la fluorescencia misma. El brillo se correlaciona con ella.
- CO₂ del hemisferio norte: máximo en mayo y mínimo hacia finales de septiembre (Scripps, NASA AIRS). Los puntos son ilustrativos.
- El satélite, su altura y el ancho de la franja que mide están muy exagerados.
