# ¿Por qué tantos países terminan en «-stán»?
Vídeo vertical 9:16 de 109 s para @ge0mad_: mapa real visto desde arriba. El texto y las fuentes están en `guion.md`.

```
python3 tools/subtitulos.py                                       # publicar/subtitulos.ass
python3 tools/mezcla.py                                           # voz + música + golpes suaves -> public/mezcla.wav
P=4 ESC=.5 FPS=30 CRF=24 tools/render_todo.sh out/paises_stan_ligera.mp4   # revisión
P=3 ESC=1 FPS=60 tools/render_todo.sh out/paises_stan.mp4                  # final
```
- `src/escenas.py`: cámara, colores y rótulos segundo a segundo. `src/capas.py`: regiones de Pakistán y Cachemira.
- `src/caida.py`: polvo y temblor cuando un país levantado cae.
- Letra única: Barlow Condensed SemiBold, sin cajas ni iconos y con pocos rótulos en pantalla.
- `src/engine.py`, `src/geo.py`: el motor de `donde-termina-asia-video`, sin cambios.
- `publicar/palabras.json`: segundo exacto de cada palabra (`tools/reconocer.py` + `tools/sincronizar.py`).
- `tools/revisa.sh nombre t t …`: hojas de control con la zona segura encima.
- Hace falta: `moderngl opencv-python-headless shapely scipy scikit-image rasterio sherpa-onnx` y los paquetes `libegl1 libgl1-mesa-dri`.

## Licencias que se toma el dibujo
- Punyab, Sind y Baluchistán son las provincias actuales de Pakistán, no las de 1933. «Afgania» es la actual Jaiber Pastunjuá.
- Cachemira se dibuja entera, a trazos y con el rótulo «en disputa». Al nombrar Pakistán se usa la frontera de OpenStreetMap.
- La mancha del persa es orientativa: no es una frontera histórica.
- El arco entre «-stán» y «estar» indica parentesco, no el lugar de origen de la raíz.
- El rojo de la Unión Soviética usa fronteras actuales y deja fuera los países bálticos y Moldavia, que en 1924 no estaban dentro.
