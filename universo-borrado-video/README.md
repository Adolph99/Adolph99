# El universo borra sus pruebas

Vídeo vertical (~87 s). Guion: `guion_tts.txt`. Datos comprobados: `FUENTES.md`.

1. `src/recursos.py carpeta` recorta las galaxias reales (necesita `xdf.jpg` y `m83.jpg` de science.nasa.gov) en `recursos/`.
2. `src/paisajes.py observatorio|cupula|colina` hace las capas en Blender (usa `../la-nada-video/src/comun.py`).
3. `tools/musica.py musica.wav [voz.wav]`.
4. `src/video.py salida.mp4 --ancho 540 --fps 30 [--parte i/n]`. Con `--cuadros 1,2,3` saca fotos sueltas y con `--zona` marca la zona segura.

Los tiempos salen de `datos/palabras.json`, sacados de la voz real con `tools/alinea.py public/voz.wav`. Con otra grabación se repite ese paso y todo se recoloca solo.
