# El capibara que no se inmuta (aura farming)

Vertical de 38,5 s. Un capibara mastica tan tranquilo mientras todo a su alrededor crece: un caimán gigante, una explosión, un rayo, un meteorito y, al final, la Tierra apoyada en su cabeza como la naranja del prado. El último cuadro enlaza con el primero, así que se repite sin corte.

- **Música:** «MONTAGEM SETHRON (Alt Version Super Slowed)», SASORIIXPP, DJ Javi26 y Zhanbxqq; archivo que mandó el usuario. Se usa seguida, del segundo 15,657 al 54,18. No se guarda aquí porque no es nuestra.
- **Ritmo:** 91,9 pulsos por minuto. Los planos (`src/planos.js`) están escritos en pulsos: primera caída en el 8, silencio en el 40, golpes en 41, 41,5, 42 y 42,5, segunda caída en el 43.
- `tools/capibara.py`, `tools/caiman.py`: los modelos, hechos con campos de distancia (`tools/sdf.py`). `tools/golpes.py`: envolvente de la canción que mueve cámara y aura.
- `src/heroe.js`: huesos, pelo por capas, ojos, naranja y capa simulada. `src/mundo.js`: escenarios. `src/video.js`: motor, aura, encuadre dentro de la zona segura y contador. `src/post.js`: acabado.
- La Tierra lleva imágenes de la NASA (Blue Marble y Black Marble), tomadas del paquete three-globe.

```
npm install && pip install numpy scikit-image
tools/pulsos.sh hoja.jpg 270 6 8.7 24 44                     # ver cuadros sueltos, por pulsos (MARCO=1 pinta la zona segura)
tools/render.sh out/ligera 540 30 1.25 14                    # versión ligera
tools/render.sh out/final 1080 60 1.25 12                    # versión final
tools/une.sh out/ligera cancion.m4a out/capibara_aura_ligera.mp4 25
```
