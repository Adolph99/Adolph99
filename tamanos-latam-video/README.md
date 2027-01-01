# El mapa te mintió toda la vida (sin voz)

Vídeo vertical para @geomad.mapas, 46,5 s, solo música y rótulos. Siete territorios del norte, inflados por el mapa de Mercator, bajan sobre países de América Latina y se ven a su tamaño real. Pedido tras ver `groenlandia-argentina-video/`, de donde sale el motor.

- `src/escenas.py`: la tabla `P` lo manda todo (pareja, segundo en que cae, cifras, destino y encuadres). Los instantes van en pulsos de 0,75 s, el ritmo de la música. Para cambiar o añadir una pareja: una fila en `P` y su grupo en `GRUPOS` de `src/geometria.py`.
- Polvo y temblor solo en tres caídas (Argentina, Perú y Sudamérica).
- Instalación: la misma que en `groenlandia-argentina-video/README.md`.

```
sh src/descarga.sh && python3 src/texturas.py && python3 src/geometria.py && python3 tools/mezcla.py
ESC=.5 FPS=30 CRF=23 SS=2 sh tools/render_todo.sh out/ligera.mp4
ESC=1 FPS=60 CRF=18 SS=1.5 sh tools/render_todo.sh out/final.mp4
```
