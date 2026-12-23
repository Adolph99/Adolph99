# Golems: Europa, América Latina, Estados Unidos y China

Edit vertical de 15 s con la misma puesta en escena que el reel «Golems aura farming» (instagram.com/reel/DgnpOsbRa9u), redibujada desde cero: personajes de manga con cabeza esférica. Los atacantes son Europa, el aldeano es América Latina y los golems son Estados Unidos y China. Sin textos en pantalla: se entiende por las banderas.

- `src/tinta.py`: tinta de grosor variable, tramas rayadas y cabezas esféricas con banderas.
- `src/personajes.py`: ojos, bocas, cejas, paso, polvo. `src/europa.py`: el jefe, su tropa, la bestia y el aldeano. `src/golems.py`: los golems de los planos 3 a 5. Figuras y encuadre van en las coordenadas del reel.
- `src/fondos.py`: los fondos de bloques desenfocados. `src/escenas.py`: cámara, los cinco planos y el acabado.
- `src/tiempos.py`: curvas de movimiento, cortes, destellos y barridos, medidos cuadro a cuadro en el reel; los planos se mueven con ellas.
- `tools/musica.py`: música original sintetizada, al mismo ritmo y con el golpe en el mismo sitio que el audio del reel, como alternativa. La versión que eligió el usuario lleva el audio del fragmento que mandó (AUDIO=…): «MONTAGEM GALACTO LOCONA (Slowed)», de WXRTNAX y DJ HuTao. Ese archivo no se guarda aquí porque la canción no es nuestra.
- `tools/globo.py`: el globo de América Latina (`public/globo_latam.png`), con Natural Earth 1:50 m.

```
pip install skia-python opencv-python-headless shapely scipy pillow
tools/render_todo.sh out/golems_ligera.mp4                          # para revisar, 540×960
AUDIO=reel.mp4 ESC=1 FPS=60 CRF=18 tools/render_todo.sh out/golems.mp4   # calidad final, 1080×1920
```

Procedencia: banderas de flag-icons (MIT); fronteras de Natural Earth (dominio público). Los dibujos son propios; no se usa ninguna imagen del reel.
