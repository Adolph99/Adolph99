# El latido de la Tierra
Vídeo vertical sobre el «latido» del planeta (el diario del CO₂ y el anual de las plantas), a partir de un post de @desde_la_ciencia sobre la instalación YOU:MATTER (Marshmallow Laser Feast). No usa imágenes de la obra: el rojo es CO₂ de un modelo de la NASA y el verde, fotosíntesis estimada por satélite. Una sola toma sobre el globo.

```
apt-get update && apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install moderngl scipy pillow opencv-python-headless requests
python3 src/baja.py && python3 src/hornea.py && python3 src/gas.py && python3 src/alturas.py   # datos en cache/ (no va en git)
python3 src/video.py plan                             # tiempos y subtítulos
python3 src/video.py hoja out/h.jpg 0 12 25 50        # fotogramas; avisa de textos fuera de la zona segura
python3 tools/mezcla.py && tools/render.sh publicar/latido_tierra_ligera.mp4
ESC=1 FPS=60 CRF=17 tools/render.sh publicar/latido_tierra.mp4      # final
```
- `guion.json` / `guion_tts.txt`: texto. Los tiempos se estiman por sílabas hasta que haya voz: entonces, `public/voz.wav` y `datos/palabras.json` (`[escena, palabra, inicio, fin]`).
- Voz: `python3 tools/palabras.py carpeta` con el modelo `sherpa-onnx-nemo-fast-conformer-ctc-es-1424` (GitHub, k2-fsa/sherpa-onnx, asr-models) saca el segundo de cada palabra.
- Luz: un solo sol (arriba a la derecha; en la escena de día y noche, el de la hora real), pendientes y sombras del relieve calculadas con alturas reales exageradas, atmósfera que se apaga en el lado nocturno, gas con volumen que se da sombra, y brillo que alumbra las laderas vecinas. La altura del gas es ilustrativa.
- `src/globo.py`: motor. `src/video.py`: cámara, semana del año, satélite, CO₂ y textos, todo enganchado a palabras.

## Datos
- Rojo del principio: CO₂ hora a hora de la simulación GEOS/DYAMOND de la NASA (14 ene – 3 mar 2020), leído del color de dos vídeos del SVS 5196 y llevado a longitud/latitud (`src/gas.py`). Es un **modelo**, no una medición directa de satélite; la intensidad es relativa, no ppm.
- El pulso diario (`datos/amazonia.json`) sube de noche y cae al salir el sol. La hora que se ve es la solar aproximada de la Amazonía.
- La NASA da dos causas principales del pulso diario: las plantas y los incendios (más activos de día); también influye que la capa baja de la atmósfera sube de día y baja de noche. El guion solo cuenta la de las plantas. https://science.nasa.gov/earth/watch-carbon-dioxide-move-through-earths-atmosphere/
- «El doble que en enero»: cálculo propio, suma mundial de GPP de julio entre la de enero de 2023 = 2,0 (`datos/pulso.json`).
- El 40 % del maíz frente a la Amazonía es de fluorescencia en julio: Guanter et al., PNAS 2014. Leído en la nota de NASA/JPL del 31-3-2014: «fluorescence from the U.S. Corn Belt peaks in July at levels 40 percent greater than those observed in the Amazon» (https://www.jpl.nasa.gov/news/satellite-shows-high-productivity-from-us-corn-belt/). Es brillo en julio, no oxígeno ni producción anual.
- El mapa muestra fotosíntesis estimada desde satélite, no la fluorescencia misma. El brillo se correlaciona con ella.
- CO₂ del hemisferio norte: máximo en mayo y mínimo hacia finales de septiembre (Scripps, NASA AIRS). Los puntos son ilustrativos.
- El satélite, su altura y el ancho de la franja que mide están muy exagerados.
