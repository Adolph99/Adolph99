# Somalilandia: el país que solo reconoce Israel
Vídeo vertical 9:16 de 94 s para @ge0mad_: mapa real visto desde arriba. El texto está en `guion_tts.txt` y los datos contrastados en `fuentes.md`.

```
python3 tools/subtitulos.py                                       # publicar/subtitulos.ass
python3 tools/mezcla.py                                           # voz + música + golpes suaves -> public/mezcla.wav
python3 tools/revisa.py                                           # rótulos (solapes, zona segura) y saltos bruscos
P=4 ESC=.5 FPS=30 CRF=24 tools/render_todo.sh out/somalilandia_ligera.mp4   # revisión
P=4 CRF=20 ESC=1 FPS=60 tools/render_todo.sh out/somalilandia.mp4           # final
```
- `src/escenas.py`: cámara, colores y rótulos segundo a segundo. `src/capas.py`: forma de Somalilandia y del resto de Somalia.
- `src/caida.py`: polvo y temblor cuando un país levantado cae.
- `src/engine.py`, `src/geo.py`: el motor de `estrechos-asia-video`, sin cambios.
- `publicar/palabras.json`: segundo exacto de cada palabra (`tools/reconocer.py` + `tools/sincronizar.py`).
- Hace falta: `moderngl opencv-python-headless shapely scipy scikit-image rasterio sherpa-onnx` y los paquetes `libegl1 libgl1-mesa-dri`.

## Licencias que se toma el dibujo
- Somalilandia se dibuja con el territorio que reclama (el antiguo protectorado británico), no con el que controla.
- La mancha del este es orientativa y de bordes difuminados: el frente cambia y no hay una línea oficial.
- La Somalia italiana de 1960 usa las fronteras actuales del resto de Somalia.
- «193» son los miembros de la ONU; «195» suma el Vaticano y Palestina; «196» sería con Somalilandia.
- Las fronteras de los demás países, Israel incluido, son las de OpenStreetMap.
- La línea que sale de EE. UU. y no llega es un símbolo: no lo ha reconocido.
- Las explosiones de Hargeisa son un símbolo, no lugares exactos.

## Versión con el otro gancho
«Este país cometió un error a los cinco días de nacer…» (`guion_tts_gancho_error.txt`, `public/voz_gancho.wav`). Con `GANCHO=1` cambian solo los primeros 5,8 s y el resto va 1,333 s más tarde. `tools/gancho.sh` genera ese principio y lo une a los tramos ya hechos del vídeo completo:
```
GANCHO=1 python3 tools/mezcla.py; GANCHO=1 python3 tools/subtitulos.py
ESC=1 FPS=60 CRF=20 tools/gancho.sh out/somalilandia_gancho.mp4
```
