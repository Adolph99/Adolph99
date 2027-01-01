# ¿Cuál es más grande: Groenlandia o Argentina?

Vídeo vertical para @geomad.mapas, 61 s. Groenlandia baja por el mapa de Mercator hasta Argentina y se encoge hasta su tamaño real; después, por qué pasa (la Tierra se enrolla y se vuelve a aplastar), África ×14 y Rusia.

- `guion.txt`: texto de la voz, listo para TTS. `public/voz.wav` es una voz **provisional** (Piper, `tools/voz_prov.py`); con la definitiva hay que cambiar `public/voz.wav` y `public/palabras.json` (palabra, frase `f`, inicio `a` y fin `b`). De ahí salen cámara, vuelos, golpes y subtítulos.
- `src/motor.py`: el mapa es una malla que se enrolla en globo; cada país gira sobre la esfera y se vuelve a proyectar, así que el tamaño que se ve en cada latitud es el exacto. `src/geometria.py`: países y los 14 trozos de África. `src/escenas.py`: tiempos, cámara y rótulos. `src/render.py`: barco, subtítulos y salida.

```
apt-get update && apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install moderngl shapely scipy pillow opencv-python-headless soundfile
sh src/descarga.sh && python3 src/texturas.py && python3 src/geometria.py && python3 tools/mezcla.py
GUIA=1 python3 src/render.py hoja out/hoja.jpg 0 10 20 30        # fotogramas sueltos con la zona segura
ESC=.5 FPS=30 CRF=23 SS=2 sh tools/render_todo.sh out/ligera.mp4 # unos 3 min
ESC=1 FPS=60 CRF=18 SS=1.5 sh tools/render_todo.sh out/final.mp4
```

Las cifras y su comprobación están en `fuentes.md`.
