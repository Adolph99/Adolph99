# ¿Qué pasaría si todo el Cinturón de Fuego entrara en erupción hoy?
Reel vertical (69 s) en una sola toma sobre un único globo con datos reales. Todo se calcula por código; no hay imágenes generadas.

- `src/datos.py` prepara las capas en `cache/` (se descargan solas). `src/globo.py` es el motor, `src/escenas.py` la cámara, los sucesos y los rótulos según el segundo de la voz.
- `tools/reconocer.py` saca el segundo de cada palabra (`datos/palabras.json`). `tools/mezcla.py` hace el sonido. `tools/render_todo.sh` renderiza.

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev; pip install moderngl shapely scipy pillow opencv-python-headless==4.14.0.94
python3 src/datos.py color noche cultivos paises anillo andes tambora ny
tools/render_todo.sh out/ligera.mp4                                    # 540×960
ANCHO=1080 SS=1 FPS=60 CRF=17 tools/render_todo.sh out/final.mp4       # entrega
python3 src/render.py hoja hoja.jpg 0 5 20.5 36                        # fotogramas sueltos
```

## Datos
- Mapa y luces nocturnas: NASA GIBS (Blue Marble, VIIRS City Lights 2012). Cultivos: Croplands 2000 (NASA SEDAC). Relieve: Terrain Tiles (AWS). Países: Natural Earth.
- Volcanes del Holoceno: Smithsonian Global Volcanism Program. Límites de placas: Bird (2003), PB2002.
- El corte de la Tierra es un esquema con la profundidad exagerada; el globo se abre un poco para que se vea todo el anillo.
- 75 %: escenario de 150 Tg de hollín, Xia y otros (2022), *Nature Food*. Es un estudio de guerra nuclear, no de erupciones; por eso la voz dice «podría» y hay nota en pantalla.
- Nieve de junio de 1816 en el noreste de Estados Unidos: «año sin verano» tras el Tambora (1815).

## Sonido y letra
Voz del usuario; música `inevitable` (vitalezzz, CC0, opengameart.org); golpes CC0 y graves sintetizados. Montserrat (OFL).

## Comentario fijado
> El 75 % viene de un estudio sobre invierno nuclear: humo que tapa el Sol y arruina las cosechas. Nadie lo ha calculado para todo el Cinturón de Fuego, y que estalle entero es casi imposible. 🌋 ¿Tú crees que sobreviviríamos? ¿Qué volcán tienes más cerca?
