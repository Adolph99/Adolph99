# La promesa rota del dólar (petrodólar)
Vídeo vertical 9:16 de 2:24 para @geomad.mapas, versión en español y contrastada del reel de Oga Atlas «The Real Reason US Troops Are in the Middle East». Texto de la voz: `guion_tts.txt`. Datos: `fuentes.md`.

**Estado:** con la voz definitiva del usuario (`public/voz.wav`, 1 de enero de 2027). Falta el visto bueno para la versión final.

```
python3 tools/voz_provisional.py CARPETA_PIPER 1.18                      # solo para el borrador
python3 tools/reconocer.py CARPETA_PARAKEET public/voz.wav rec.json && python3 tools/sincronizar.py rec.json     # segundo de cada palabra
python3 tools/subtitulos.py && python3 tools/mezcla.py && ESC=.5 python3 tools/revisa.py
P=4 ESC=.5 FPS=30 CRF=25 K=32 tools/render_todo.sh out/petrodolar_ligera.mp4     # revisión
P=4 ESC=1 FPS=60 CRF=20 tools/render_todo.sh out/petrodolar.mp4                  # final
```
- Con otra voz, cámara, golpes, rótulos y duración se recolocan solos: todo se ancla a palabras (`src/tiempos.py`). Antes de la final, borrar `out/tramos_*` si cambió algo.
- `src/escenas.py`: cámara y escenas. `src/pila.py`: lingotes y barriles. `src/nave.py`: barcos y avión. `src/rutas.py`: rutas de mar (`python3 src/rutas.py` comprueba que no pisan tierra). Motor de `estrechos-peor-video`.
- Hace falta: `moderngl opencv-python-headless shapely scipy rasterio soundfile sherpa-onnx==1.12.28` y los paquetes `libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev`.
- Modelos (GitHub, k2-fsa/sherpa-onnx): `vits-piper-es_MX-claude-high` (tts-models) y `sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8` (asr-models).
- Aspecto: solo llevan color los países que intervienen, con su bandera (`ELENCO` y `pon()` en `src/escenas.py`; `public/banderas/ISO3.png`); el resto es marrón mate (`f.marron`). La cámara copia el ritmo del original, medido fotograma a fotograma: acercamientos que arrancan rápido y frenan largo, giro lento y zoom que nunca se detiene. El resplandor (bloom) está en `engine.py`, textura `s.bt`.
- Rótulos: aparte de los subtítulos solo quedan los datos que la voz no dice (dólares y oro de 1966, en millones de dólares y en manos de bancos centrales; toneladas de oro y año; 129 toneladas) y «PETRODÓLAR».
