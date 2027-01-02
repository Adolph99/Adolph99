# Los países con el mar más inútil
Vídeo vertical para @geomad.mapas, 79 s, a partir del tema de un vídeo de Facebook. Casos: Moynaq (Uzbekistán), Finlandia, Namibia, R. D. del Congo, Bosnia y Bolivia. Texto en `guion_tts.txt`; datos y matices en `fuentes.md`.

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install moderngl shapely scipy pillow opencv-python-headless rasterio soundfile piper-tts faster-whisper
python3 tools/subtitulos.py && python3 tools/mezcla.py && python3 tools/revisa.py
P=4 ESC=.5 FPS=30 CRF=24 tools/render_todo.sh out/costas_ligera.mp4      # revisión: unos 12 min, más 8 de descarga la primera vez
P=4 ESC=1 FPS=60 CRF=20 tools/render_todo.sh out/costas.mp4              # final
```
Si se corta, al repetir la orden sigue por donde iba.

- **Cambiar la voz** (la de ahora es la que mandó el usuario, entera y sin cortar): poner `public/voz.wav`, y luego `tools/reconocer.py public/voz.wav rec.json`, `tools/sincronizar.py rec.json`, `python3 -c "import sys,json;sys.path.insert(0,'src');import tiempos;json.dump(tiempos.DUR,open('publicar/dur.json','w'))"`, y borrar `public/mezcla.wav` y `out/tramos_*`. Las escenas se recolocan solas.
- `src/escenas.py`: cámara, colores y rótulos. `src/capas.py`: Aral de 1960, hielo, costas, México a escala, puente y playa. Motor: el de `caspio-video`, con el Aral actual (MODIS, 5-9-2026) en lugar del de 2004.
- **Hielo del Báltico** (`placas()` en `src/capas.py`): textura de placas partidas, canales y borde roto que se cuaja placa a placa (`seca`); el paso del rompehielos (`canal`) se dibuja en el sombreador como hielo roto.
- **Relieve** (`relv` en `src/engine.py`): además del sombreado de las losetas, luz rasante por píxel a tres escalas, valles más oscuros, filtro anisótropo en los planos inclinados y grano de terreno cuando un píxel mide pocos metros.
- **Un solo mar, quieto** (el usuario pidió quitar olas, brillos y reflejos): el color sale de una única textura mundial (`tono()` en `src/engine.py`), atada al mapa, y el halo de la orilla ocupa siempre la misma parte de la pantalla. No depende del nivel de detalle, así que no cambia al acercarse.
- **Barcos** (`src/nave.py`): 3D, apoyados en el mapa; giran y se inclinan con él.
- **Marcas**: el relleno naranja y el contorno desaparecen al acercarse (`lj` en `src/escenas.py`); de cerca solo queda una frontera blanca muy fina donde hace falta.
- **Costa de cerca** (`src/costafina.py`): en Neum y Boliviamar sale a 10 m de Sentinel-2. El perímetro se afina al acercarse (`fino` en `src/escenas.py`).
- **Fotos** (`public/fotos/`, función `foto`): tarjetas dentro de la zona segura. Si falta un archivo, la escena sale sin foto.
- **Música**: la principal es «Ancient Mysteries». `publicar/musica-opcion-b.m4a` es la misma mezcla con «Sirens in Darkness» (cynicmusic, CC0, https://opengameart.org/content/sirens-in-darkness); para usarla: `MUSICA=/ruta/al.mp3 INI=19 python3 tools/mezcla.py`. `MUS` ajusta el nivel respecto a la voz.
