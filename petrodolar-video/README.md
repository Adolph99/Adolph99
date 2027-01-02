# La promesa rota del dólar (petrodólar)
Vídeo vertical 9:16 de 2:24 para @geomad.mapas, versión en español y contrastada del reel de Oga Atlas «The Real Reason US Troops Are in the Middle East». Texto de la voz: `guion_tts.txt`. Datos: `fuentes.md`.

**Estado:** con la voz definitiva del usuario (`public/voz.wav`, 1 de enero de 2027). Cuarta versión ligera aprobada el 2 de enero de 2027; final (1080p, 60 fps) entregada ese día. Los vídeos quedan en `out/`, fuera del repositorio; la final se repite con la última orden de abajo.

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
- Aspecto: los mismos países que colorea el vídeo de referencia llevan aquí su bandera todo el tiempo (`ELENCO` en `src/escenas.py`; `public/banderas/ISO3.png`; la URSS hasta 1991 y después Rusia), con filo y halo blancos; el resto es marrón (`f.marron`). Paleta medida en la referencia: tierra 140,114,78; mar 21,26,20; tabla 136,91,0; placa 199,138,2; disco azul marino con cerco cian. La cámara copia el ritmo del original, medido fotograma a fotograma: acercamientos que arrancan rápido y frenan largo, giro lento y zoom que nunca se detiene. El resplandor (bloom) está en `engine.py`, textura `s.bt`.
- Fuera del mapa (`src/tablas.py`, montaje en `TB_()` de `src/escenas.py`): balanza de 35 $ y 1 onza, 14.000 contra 3.200 millones, lingotes que se van con línea de tiempo, televisión con la persiana, billete que cae, tabla del trato, tabla del petrodólar, cascos y balanza final. Encima del mapa: discos, anillos de barriles, barrera y moneda de Ormuz. Mientras la tabla tapa todo no se dibuja el mapa.
- Qué representa cada gráfico: cada fajo y cada lingote de 20,3-23,9 s son 1.000 millones de dólares (1966, bancos centrales); cada lingote de 38-43 s son unas 1.000 t (21.800 t en 1949, 9.100 t en 1971; los años intermedios son un conteo, no un dato anual); la línea roja es el valor del dólar medido en oro según el precio medio anual de la onza (36,02 · 40,62 · 58,42 · 97,39 · unos 154-159 $ de 1970 a 1974: −77 %); cada casco son 1.000 soldados, y los que quedan al final no son una cifra; 8 de cada 10 barriles es la parte del petróleo facturada en dólares según Responsible Statecraft (2025), coherente con JP Morgan para 2023 (cerca de una quinta parte en otras monedas). La fila de barcos de 1971 es un esquema: los barcos son portacontenedores porque así los pinta la referencia, no por fidelidad de época.
- Rótulos: aparte de los subtítulos solo quedan los datos que la voz no dice (dólares y oro de 1966, en millones de dólares y en manos de bancos centrales; toneladas de oro y año; 129 toneladas) y «PETRODÓLAR».
