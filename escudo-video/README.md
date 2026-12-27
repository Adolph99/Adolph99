# El escudo (y el otro escudo)
Vertical de 35 s, 9:16. Rehace en código el reel Dfx9OjcRDZI (curioframefacts, «Earth has an invisible shield») con luz calculada, y le añade un falso final: se va a negro, vuelve la música y el Sol resulta ser quien nos protege de los rayos cósmicos. El último cuadro enlaza con el primero.

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev && pip install moderngl opencv-python-headless scipy pillow
src/baja.sh && (cd src && python3 hornea.py tierra otros montes)            # texturas -> cache/ (no va en git)
tools/ver.sh /tmp/h 540 2.5 9 17 30                                         # hojas de cuadros sueltos; MARCO=1 pinta la zona segura
tools/render.sh out/escudo_ligera.mp4 540 30 1.5 2 19                       # ligera
tools/render.sh out/escudo.mp4 1080 60 1.25 2 16                            # final
```
- **Música**: audio del vídeo «El Campo Magnetico de la Tierra» (youtu.be/dam09SGUHwA), pedido por el usuario. No es nuestra y no se guarda aquí: va en `public/musica.m4a`. Unos 129 pulsos por minuto, primer pulso en 0,13 s; casi muda de 18,3 a 25,6 s y golpe en 25,66 s (pulso 55). Los cortes de `PLAN` (`src/video.py`) están en pulsos, `b(n)`.
- `src/motor.py`: OpenGL sin pantalla, luz HDR, cintas y chispas, bloom en siete niveles, revelado ACES. `src/planeta.glsl`: relieve, oclusión ambiental (horneada en `hornea.py`), sombra de nubes, brillo del mar, atmósfera y corte del núcleo. `src/fisica.py`: viento alrededor del escudo (flujo potencial en torno a un paraboloide), líneas de campo (dipolo + imagen + cola) y rayos cósmicos. `src/escenas.py`: las escenas. `src/textos.py`: rótulos dentro de la zona segura.

## Datos
- 3 de cada 4: «about three-quarters» de los rayos cósmicos galácticos, NASA, https://www.nasa.gov/solar-system/uncovering-our-solar-systems-shape/
- 9 % en 200 años (media mundial): ESA Swarm, https://www.esa.int/Applications/Observing_the_Earth/FutureEO/Swarm/Swarm_reveals_growing_weak_spot_in_Earth_s_magnetic_field
- Un millón de toneladas por segundo y 1.500.000 km/h: del reel original; son valores redondos y habituales del viento solar, sin fuente propia comprobada.
- No está a escala: distancia del escudo (en realidad unos 10 radios terrestres), aurora, atmósfera, Luna y tamaño del Sol. Las órbitas del último plano sí guardan su proporción con la burbuja. La forma exacta de la burbuja se sigue discutiendo.

## Imágenes
Tierra y luces: NASA GIBS (Blue Marble, Black Marble). Relieve: Terrain Tiles (AWS). Marte: Solar System Scope (solarsystemscope.com/textures), **CC BY 4.0, hay que citarlo al publicar**. Luna: NASA SVS, CGI Moon Kit. (Marte y Luna, vía el paquete npm astraeus.) Nubes: three-globe. Vía Láctea: mapa Tycho (NASA) de spacekit.js. Venus, Sol, montañas y auroras: calculados. Letra: Barlow Condensed (OFL).
