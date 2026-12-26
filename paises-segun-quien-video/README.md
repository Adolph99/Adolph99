# Países según a quién le preguntes
Vídeo vertical 9:16 de 94 s para @ge0mad_: Transnistria, Kosovo, Taiwán y el Sáhara Occidental sobre mapa real. El texto está en `guion_tts.txt` y los datos contrastados en `fuentes.md`.

```
ln -s ../somalilandia-video/cache cache                           # opcional: aprovecha los mapas ya descargados
python3 tools/subtitulos.py                                       # publicar/subtitulos.ass
python3 tools/mezcla.py                                           # voz + música + golpes suaves -> public/mezcla.wav
python3 tools/revisa.py                                           # rótulos (solapes, zona segura) y saltos bruscos
P=4 ESC=.5 FPS=30 CRF=24 tools/render_todo.sh out/paises_ligera.mp4   # revisión
P=4 K=96 CRF=20 ESC=1 FPS=60 tools/render_todo.sh out/paises.mp4      # final
```
- `src/escenas.py`: cámara, colores y rótulos segundo a segundo. Los cuatro territorios van en oro; quien los reclama o los rechaza, en rojo.
- `src/capas.py`: formas de Transnistria, los dos lados del muro del Sáhara, Cataluña y Euskadi.
- `src/caida.py`: polvo y temblor, solo en dos momentos («no existe» y «la misión cerró»).
- `src/geo.py`: el motor de `somalilandia-video` más un suavizado del mar Negro, que en la imagen de la NASA sale a cuadros.

## Licencias que se toma el dibujo
- Transnistria usa el contorno de Natural Earth, algo menor que el territorio real que controla (no incluye bien la zona de Bender).
- El muro del Sáhara es la línea de Natural Earth: unos dos tercios al oeste (Marruecos) y un tercio al este.
- En verde, los países que reconocen a Kosovo según la lista de Wikipedia de diciembre de 2026; alguno lo discute Serbia.
- Las líneas (Madrid, Moscú, los chips, los doce aliados de Taiwán) son esquemáticas. Los aliados de América quedan fuera de cuadro.
- Los puntos de votantes del Sáhara y las luces de Transnistria son un símbolo, no datos de población.
- En la Unión Africana no se señalan los países suspendidos.
