# El escudo (y el otro escudo)
Vertical de 41,2 s, 9:16. Primera parte (0–24 s): rehace en código el reel Dfx9OjcRDZI (curioframefacts, «Earth has an invisible shield») con luz calculada, con sus mismos cortes y su audio, y con cambios de ángulo de la Tierra y su campo en los golpes del ritmo (`toma` en `src/escenas.py`). Segunda parte, una sola toma sin cortes ni negro: la música calla, la cámara gira hasta la cola magnética con la Tierra detrás, el Sol queda eclipsado y asoma por el otro lado, entra la otra música y la cámara se aleja hasta ver al Sol con su campo magnético, la burbuja que forma y la Tierra adentro. No se explica con texto: lo deduce quien mira. El último cuadro enlaza con el primero.

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev && pip install moderngl opencv-python-headless scipy pillow
src/baja.sh && (cd src && python3 hornea.py tierra otros montes)            # texturas -> cache/ (no va en git)
tools/ver.sh /tmp/h 540 2.5 9 17 30                                         # hojas de cuadros sueltos; MARCO=1 pinta la zona segura
tools/mezcla.sh                                                             # las dos músicas -> out/mezcla.wav
tools/render.sh out/escudo_ligera.mp4 540 30 1.5 2 19                       # ligera
tools/render.sh out/escudo.mp4 1080 60 1.25 2 16                            # final
```
- **Audio** (nada de esto es nuestro ni se guarda aquí): `public/reel.mp4`, el reel original, suena de 0 a 25,2 s; silencio hasta 27,8 s; `public/musica.m4a`, audio de «El Campo Magnetico de la Tierra» (youtu.be/dam09SGUHwA), entra desde su segundo 21,56: unos 4,1 s casi muda y el golpe (25,66 s de la canción) en 31,9 s del vídeo, que es cuando se enciende la burbuja (`GOLPE` en `src/escenas.py`). Los cortes de `PLAN` (`src/video.py`) son los del reel.
- `src/motor.py`: OpenGL sin pantalla, luz HDR, cintas y chispas, bloom en siete niveles, revelado ACES. `src/planeta.glsl`: relieve, oclusión ambiental (horneada en `hornea.py`), sombra de nubes, brillo del mar, atmósfera y corte del núcleo. `src/fisica.py`: viento alrededor del escudo (flujo potencial en torno a un paraboloide), líneas de campo (dipolo + imagen + cola) y rayos cósmicos. `src/escenas.py`: las escenas. `src/textos.py`: rótulos dentro de la zona segura.

## Datos
- (Fuera del vídeo, por si se usa en el texto de la publicación) 3 de cada 4: «about three-quarters» de los rayos cósmicos galácticos, NASA, https://www.nasa.gov/solar-system/uncovering-our-solar-systems-shape/
- 9 % en 200 años (media mundial): ESA Swarm, https://www.esa.int/Applications/Observing_the_Earth/FutureEO/Swarm/Swarm_reveals_growing_weak_spot_in_Earth_s_magnetic_field
- Un millón de toneladas por segundo y 1.500.000 km/h: del reel original; son valores redondos y habituales del viento solar, sin fuente propia comprobada.
- No está a escala: distancia del escudo (en realidad unos 10 radios terrestres), aurora, atmósfera, Luna, tamaño del Sol y todo el alejamiento final: las distancias entre el Sol, los planetas y el borde de la burbuja están muy comprimidas para que la Tierra se vea adentro. La «Tierra, a escala» de la tormenta sí tiene su tamaño real respecto al Sol. La forma exacta de la burbuja se sigue discutiendo.

## Imágenes
Tierra y luces: NASA GIBS (Blue Marble, Black Marble). Relieve: Terrain Tiles (AWS). Marte: Solar System Scope (solarsystemscope.com/textures), **CC BY 4.0, hay que citarlo al publicar**. Luna: NASA SVS, CGI Moon Kit. (Marte y Luna, vía el paquete npm astraeus.) Nubes: three-globe. Vía Láctea: mapa Tycho (NASA) de spacekit.js. Venus, Sol, montañas y auroras: calculados. Letra: Barlow Condensed (OFL).
