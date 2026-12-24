# ¿Qué podemos aprender de Sudamérica de noche? · Parte 2

Vídeo vertical 1080×1920, 2:50, para @ge0mad_. Continúa el reel DhK_-hjNLyI. Un solo mapa nocturno real; la cámara va de un lugar a otro.

Decisión del autor del canal: en este vídeo el país **no se ilumina** al nombrarlo; solo se dibuja su límite geográfico. La cámara no se acerca a las ciudades: el país entero queda siempre a la vista. El terreno va oscurecido (`OSC` en `src/motor.py`; 1 = sin oscurecer).

- `guion.md` y `guion_tts.txt`: guion y texto para la voz. La voz recibida empieza en «Mira, justo aquí…».
- `src/capas.py`: capas del mapa (noche, día y luces) y parches de detalle. `src/geo.py`: descargas, relieve y fronteras.
- `src/motor.py`: cámara, luces, trazos y rótulos. `src/escenas.py`: cámara, tiempos y contenido.
- `tools/palabras.py`: segundo de cada palabra → `publicar/palabras.json` (subtítulos).
- `tools/rimac.py`: cauce del Rímac trazado sobre el relieve. `tools/mezcla.py`: voz + música, sin efectos.

```
pip install numpy opencv-python-headless==4.14.0.94 pillow shapely rasterio
export CACHE=…                                   # carpeta de descargas (≈5 GB, no se guarda en git)
python3 src/capas.py base && python3 src/capas.py piramide
for k in uyuni lapaz lima medellin cafe rivera kourou escondida montevideo; do python3 src/capas.py parche $k; done
python3 src/render.py hoja hoja.jpg 12 48 109     # fotogramas sueltos (segundo de la voz)
ESC=.5 FPS=30 CRF=25 tools/render_todo.sh out/ligera.mp4
ESC=1 FPS=60 CRF=18 tools/render_todo.sh out/final.mp4
```

Copia para publicar con menos peso (67 MB en vez de 157, sin diferencia visible), desde los tramos ya renderizados:

```
ffmpeg -f concat -safe 0 -i out/tramos_1_60/concat -i out/final.mp4 -map 0:v -map 1:a -c:v libx264 -preset veryslow -crf 22 -pix_fmt yuv420p -c:a copy -movflags +faststart out/final_ligero.mp4
```
