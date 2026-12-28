# Ormuz no es el peor
Versión nueva, más corta y con otro gancho, de «Los estrechos que mueven Asia» (reel `DheMsFjtoew`). Vertical 9:16, un solo mapa real. Texto de la voz en `guion_tts.txt`; datos en `fuentes.md`.

```
python3 tools/voz_provisional.py CARPETA_PIPER 1.25                        # solo si no hay voz definitiva en public/voz.wav
python3 tools/reconocer.py CARPETA_PARAKEET public/voz.wav rec.json && python3 tools/sincronizar.py rec.json     # segundo de cada palabra
python3 tools/subtitulos.py && python3 tools/mezcla.py && python3 tools/revisa.py
P=4 ESC=.5 FPS=30 CRF=25 tools/render_todo.sh out/peor_ligera.mp4          # revisión
P=4 ESC=1 FPS=60 CRF=20 tools/render_todo.sh out/peor.mp4                  # final
tools/peso_menor.sh out/peor_hevc.mp4                                      # misma calidad, menos peso
```
- Todo se coloca solo con la voz: `src/tiempos.py` busca cada frase en `publicar/palabras.json` y de ahí salen cámara, golpes, rótulos y duración.
- `src/escenas.py`: cámara y escenas. `src/caida.py`: polvo y temblor. El motor es el de `estrechos-asia-video`.
- Hace falta: `moderngl opencv-python-headless shapely scipy rasterio soundfile sherpa-onnx==1.12.28` y los paquetes `libegl1 libgl1-mesa-dri libegl-dev`.
- Modelos (GitHub, k2-fsa/sherpa-onnx): `vits-piper-es_MX-claude-high` (tts-models) y `sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8` (asr-models).
