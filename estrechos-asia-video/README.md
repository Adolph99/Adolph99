# Los estrechos que mueven Asia
Vídeo vertical 9:16 de 2:59: un solo mapa real visto desde arriba; la cámara va de Ormuz a Bab el-Mandeb y a Malaca. El texto está en `guion.md`.

```
python3 tools/pausas.py                                                   # voz_original.wav -> voz.wav (pausas más cortas)
python3 tools/subtitulos.py                                               # publicar/subtitulos.ass
python3 tools/mezcla.py                                                   # voz + música + golpes suaves
python3 tools/revisa.py                                                   # rótulos: solapes y zona segura
P=4 ESC=.5 FPS=30 tools/render_todo.sh out/estrechos_ligera.mp4           # revisión
P=4 CRF=20 ESC=1 FPS=60 tools/render_todo.sh out/estrechos.mp4            # final (LISTO=1 si el mapa ya está descargado)
tools/peso_menor.sh out/estrechos_hevc.mp4   # copia H.265: igual resolución y fps, menos peso
```
- `src/escenas.py`: cámara, colores y rótulos segundo a segundo. `src/rutas.py`: rutas de barcos y oleoductos (`python3 src/rutas.py` comprueba que no pisan tierra). `src/nave.py`: petrolero y portacontenedores.
- `src/engine.py`: motor. `src/geo.py`: imágenes y fronteras. `publicar/palabras.json`: segundo exacto de cada palabra.

## Licencias que se toma el dibujo
- Las rutas y los oleoductos son trazados aproximados; los barcos no están a escala y su número no es el real.
- En Ormuz se mide la distancia de Irán a las islas omaníes; de costa a costa continental es mayor.
- La línea del bloqueo de EE. UU., la de los misiles y la barrera de Malaca son esquemáticas.
- Los 2,7 km de Malaca son el ancho navegable del canal Phillips; los bordes del canal son un esquema, no la carta náutica.
- Las bases de Yibuti van en su posición aproximada.
