# Pangea en bucle

Corto vertical (1080×1920, 60 fps, 24 s) sin narración: Pangea se rompe, a los 15 s están los continentes de hoy y después se cierran en Pangea Próxima. El globo da entonces una vuelta y, mientras se ve solo océano, el futuro se cambia por la Pangea del principio: el último cuadro enlaza con el primero, y la música también.

- `src/prepara.py`: divide la corteza continental en 17 placas y calcula la distancia al margen de cada una.
- `src/placas.py`, `datos/rotaciones.py`: posición de cada placa según la edad. `src/futuro.py`: Pangea Próxima.
- `src/globo.py`: el globo (OpenGL por software). Cada placa arrastra su fondo marino; la dorsal nace donde se encuentran dos fondos que se separan.
- `src/video.py`: tiempo, cámara, rótulos y giro del bucle. `tools/musica.py`: música en bucle.

Rehacer: `pip install numpy scipy opencv-python-headless moderngl pillow`, `apt install libegl1 libgl1-mesa-dri`; poner en `CARPETA/w` `mundo.jpg` y `mundo_m.png` (de `mar-no-es-plano-video/public/datos`, rama `claude/upbeat-cori-vwg0e7`) y en `CARPETA/te` las 256 teselas Terrarium del nivel 4 (`x_y.png`); luego `python3 src/prepara.py CARPETA`, `tools/render.sh CARPETA`.

## Qué es dato y qué es aproximación
- **Dato publicado**: movimiento de África, las Américas, Groenlandia, Eurasia, Iberia, India, Madagascar, Australia y la Antártida.
- **Aproximado a mano**: Arabia, Zelandia y los bloques de Asia (China del Norte y del Sur, Indochina, Tíbet, Irán).
- **Hipótesis**: todo el futuro. Pangea Próxima es una de las propuestas (C. Scotese); la posición exacta es una interpretación.
- Los continentes llevan su aspecto actual (desiertos, selvas) para poder reconocerlos.
