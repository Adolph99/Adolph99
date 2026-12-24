# ¿El Everest sigue creciendo?

Vídeo vertical (1080 × 1920, 3 min 28 s) para @ge0mad_. Un globo 3D con relieve real, atmósfera y nubes; la cámara viaja sin cortes del Himalaya al espacio, a Marte, y vuelve.

- `guion_tts.txt`: texto de la voz. `guion.md`: plan de escenas y verificación de cada dato con su fuente.
- `src/escenas.py`: todo el vídeo en función del segundo de la voz (cámara, rótulos, animaciones).
- `src/engine.py`, `geo.py`: el globo. El mapa real (color y relieve) se curva sobre una esfera de tamaño correcto en cada encuadre, con horizonte, atmósfera, nubes y sombra del día.
- `apertura/titulo.py`: el título de vidrio de los primeros 5,4 s, hecho con Blender sobre los cuadros del globo (`tools/apertura.sh`).
- `capas.py`: la India suelta y Asia antes del choque. `corte.py`: corte de la corteza. `marte.py`: Marte real.
- `tools/arun.py`: traza el Arun y sus vecinos sobre el relieve → `datos/`.
- `tools/sincronizar.py`, `subtitulos.py`, `mezcla.py`: subtítulos palabra a palabra y sonido.

```
pip install moderngl shapely scipy pillow opencv-python-headless rasterio     # y libegl1, libgl1-mesa-dri, ffmpeg
pip install bpy numpy opencv-python-headless     # en un entorno aparte, solo para el título; su python va en BPY=…
ESC=.5 FPS=30 CRF=24 K=96 tools/render_todo.sh out/everest_ligera.mp4         # versión ligera
ESC=1 FPS=60 P=2 K=200 tools/render_todo.sh out/everest.mp4                   # calidad final
```

## Qué es dato y qué es ilustración

- **Reales:** color y relieve de la Tierra, fronteras, cauces (calculados sobre el relieve), color y altura de Marte.
- **Escala vertical exagerada** en todo el mapa. En la comparación de Marte, las barras y el volcán comparten escala.
- **La India de hace 80 millones de años:** la distancia (unos 6.400 km) es la del guion; la longitud y el giro son aproximados, y se usa el contorno de hoy. El resto de continentes no se mueve. El suelo de Asia antes del choque es una textura real de África, solo para rellenar.
- **Terremoto de 2015 y levantamiento por el Arun:** centímetros y metros exagerados para que se vean; las zonas son aproximadas.
- **Nubes:** una imagen fija de nubes, sin fecha; se apartan del Himalaya para no taparlo.
- **Corte de la corteza:** esquema. Unos 35 km de grosor en la llanura y unos 70 bajo el Tíbet; el relieve se exagera más que la profundidad.
- **El monte Olimpo «creciendo»:** ilustración.
