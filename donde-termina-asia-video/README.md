# ¿Dónde termina Asia?
Vídeo vertical 9:16 de 1:54: mapa real visto desde arriba, línea Europa–Asia dibujada según se cuenta. El texto está en `guion.md`.

```
python3 tools/subtitulos.py                                       # publicar/subtitulos.ass
python3 tools/mezcla.py                                           # voz + música + golpes suaves -> public/mezcla.wav
P=3 ESC=.5 FPS=30 tools/render_todo.sh out/donde_termina_asia_ligera.mp4   # revisión
P=3 ESC=1 FPS=60 tools/render_todo.sh out/donde_termina_asia.mp4           # final
```
- `src/linea.py`: traza la línea. Urales y Cáucaso siguen la cresta real del relieve; Ural y Don, el río.
- `src/capas.py`: parte los países por la línea, suma superficies y calcula cuándo cruza el frente cada punto.
- `src/ritmo.py`: ajusta las escenas (escritas sobre la primera voz) al ritmo de la voz definitiva.
- `src/caida.py`: cuando un país levantado baja, cae rápido, suelta polvo por su borde y la cámara tiembla (menos de 1 s en total).
- `src/escenas.py`: cámara, colores y rótulos segundo a segundo. `src/engine.py`: motor. `src/geo.py`: imágenes y fronteras.
- `publicar/palabras.json`: segundo exacto de cada palabra (`tools/reconocer.py` + `tools/sincronizar.py`).

## Comprobado con la geometría del propio mapa
Bósforo en su punto más angosto 693 m · Kazajistán europeo 148.683 km² · Grecia 131.990 km² (131.471 en la silueta que se compara, a la misma escala) · Rusia 77 % en Asia · Turquía 3 % en Europa.

## Licencias que se toma el dibujo
- El límite antiguo solo es firme en el Don. Desde sus fuentes hasta el mar Blanco variaba según el autor: por eso va a trazos.
- El avance del Don a los Urales es una animación, no una sucesión de límites históricos.
- Las figuras de Rusia (3 de cada 4 en Europa) redondean. El 65 % de Estambul sale de datos de 2014 y 2021.
- La división del Cáucaso y la de Nueva Guinea son convenciones; el guion lo dice.
