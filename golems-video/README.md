# Golems: Europa, América Latina y Estados Unidos

Edit vertical de 15 s con la misma puesta en escena que el reel «Golems aura farming» (instagram.com/reel/DgnpOsbRa9u), redibujada desde cero: personajes de manga con cabeza esférica. Los atacantes son Europa, el aldeano es América Latina y los golems son Estados Unidos.

- `src/tinta.py`: tinta de grosor variable, tramas rayadas y cabezas esféricas con banderas.
- `src/personajes.py`: los personajes. `src/escenas.py`: fondos, cámara y los cinco planos, contados en pulsos (99,384 por minuto; golpe en el pulso 12 = 7,24 s, como en el reel).
- `tools/musica.py`: música original sintetizada, al mismo ritmo y con el golpe en el mismo sitio que el audio del reel, por si se cambia por él al publicar.
- `tools/globo.py`: el globo de América Latina (`public/globo_latam.png`), con Natural Earth 1:50 m.

```
pip install skia-python opencv-python-headless shapely scipy pillow
tools/render_todo.sh out/golems_ligera.mp4                          # para revisar, 540×960
ESC=1 FPS=60 CRF=18 tools/render_todo.sh out/golems.mp4             # calidad final, 1080×1920
```

Procedencia: banderas de flag-icons (MIT); fronteras de Natural Earth (dominio público); tipografía Bangers (OFL). Los dibujos son propios; no se usa ninguna imagen ni audio del reel.
