# Los estrechos que mueven Asia
Vídeo vertical 9:16 de 2:59,8 (segunda versión: solo cambia el inicio, hasta «Fue aquí: Ormuz»; el resto conserva imagen, voz y tiempos): un solo mapa real visto desde arriba; la cámara va de Ormuz a Bab el-Mandeb y a Malaca. El texto está en `guion.md`.

```
python3 tools/pausas.py                                                   # voz_gancho_original.wav -> voz_gancho.wav (pausas más cortas)
python3 tools/reconocer.py CARPETA_PARAKEET public/voz_gancho.wav rec.json # segundo de cada palabra del inicio
python3 tools/une.py rec.json                                             # inicio nuevo + voz_cuerpo.wav -> voz.wav y palabras.json
python3 tools/subtitulos.py                                               # publicar/subtitulos.ass
python3 tools/mezcla.py                                                   # voz + música + golpes suaves
python3 tools/revisa.py                                                   # rótulos: solapes y zona segura
P=4 ESC=.5 FPS=30 tools/render_todo.sh out/estrechos_ligera.mp4           # revisión
P=4 CRF=20 ESC=1 FPS=60 tools/render_todo.sh out/estrechos.mp4            # final (LISTO=1 si el mapa ya está descargado)
tools/peso_menor.sh out/estrechos_hevc.mp4   # copia H.265: igual resolución y fps, menos peso
```
- `src/escenas.py`: cámara, colores y rótulos segundo a segundo. `src/rutas.py`: rutas de barcos y oleoductos (`python3 src/rutas.py` comprueba que no pisan tierra). `src/nave.py`: petrolero y portacontenedores.
- `src/engine.py`: motor. `src/geo.py`: imágenes y fronteras. `publicar/palabras.json`: segundo exacto de cada palabra.

## El inicio nuevo
`guion_gancho.txt` es su texto y `public/voz_gancho_original.wav` la voz del autor. `tools/pausas.py` acorta sus pausas (el total no debe pasar de 3:00, límite de los Reels).
- 20.000 marineros: cifra de la ONU al principio de la guerra (en agosto, unos 6.000). País en emergencia: Filipinas, marzo de 2026. Mayor corte: Agencia Internacional de la Energía. 21 y 23 millones de barriles al día: EIA, antes de la guerra. Fuentes en `../estrechos-peor-video/fuentes.md`.
- «La peor» es valoración propia: Malaca mueve más petróleo y es más angosta.

## Licencias que se toma el dibujo
- Los barcos parados del golfo no indican posiciones reales.
- Las rutas y los oleoductos son trazados aproximados; los barcos no están a escala y su número no es el real.
- En Ormuz se mide la distancia de Irán a las islas omaníes; de costa a costa continental es mayor.
- La línea del bloqueo de EE. UU., la de los misiles y la barrera de Malaca son esquemáticas.
- Los 2,7 km de Malaca son el ancho navegable del canal Phillips; los bordes del canal son un esquema, no la carta náutica.
- Las bases de Yibuti van en su posición aproximada.
