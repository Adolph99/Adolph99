# El Tapón del Darién: la carretera que frenó una enfermedad de las vacas
Vídeo vertical 9:16 de 90 s, versión en español y contrastada del reel de mapticatv (`Dft__VpNyMq`), con mapas reales. Texto en `guion_tts.txt`; datos y matices en `fuentes.md`.

```
python3 tools/subtitulos.py                                       # publicar/subtitulos.ass
python3 tools/mezcla.py                                           # voz + música + golpes suaves -> public/mezcla.wav
python3 tools/revisa.py                                           # rótulos (solapes, zona segura) y saltos bruscos
P=4 ESC=.5 FPS=30 CRF=24 tools/render_todo.sh out/darien_ligera.mp4   # revisión
P=4 ESC=1 FPS=60 CRF=20 tools/render_todo.sh out/darien.mp4           # final
```
Con `CACHE=…` se elige la carpeta de descargas (fuera de git).

- **Cambiar la voz:** `public/voz.wav` es la voz enviada por el usuario el 27-12-2026 (84,9 s de vídeo). Poner la nueva, y luego `tools/reconocer.py MODELO public/voz.wav rec.json`, `tools/sincronizar.py rec.json` y la duración en `publicar/dur.json`. Las escenas se recolocan solas: todas se anclan a palabras.
- `src/escenas.py`: cámara, colores y rótulos. `src/capas.py`: el Darién y las comarcas. `src/caida.py`: polvo y temblor. `src/engine.py`, `src/geo.py`: motor de `somalilandia-video`, con la selva más viva de cerca.
- `datos/limites.json`, `datos/carretera.json`: salen de `tools/descarga_osm.py` + `tools/geometria.py`; `tools/ruta_continental.py` hace el resto de la Panamericana.

## Qué se dibuja
- **El Tapón** no tiene un límite oficial único. Se dibuja la suma de la provincia de Darién, las comarcas Emberá-Wounaan y Guna de Wargandí (Panamá) y la subregión Darién del Chocó (Colombia), recortadas por la costa. No se repasan con línea los esteros de menos de unos 900 m.
- **La carretera** sigue vías reales: OpenStreetMap entre Ciudad de Panamá y Yaviza, entre Turbo y Medellín, y en la Alaska Highway; Natural Earth 1:10m en el resto. La Panamericana tiene variantes: es una de ellas.
- **La línea de 106 km** es la recta entre Yaviza y Turbo, no el trazado que se proyectó.
- **La senda a pie y la ruta por mar** son esquemáticas. Cada punto son mil personas de 2023; en 2026 se ve uno solo, que ya es de más (773).
- **Aftosa:** en rojo, los países sudamericanos continentales salvo Guyana, Surinam y la Guayana Francesa. Es un resumen de los años setenta, no un mapa de brotes.
