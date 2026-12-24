# La cucaracha y la chancla

Vídeo propio con la fórmula de `guia-estilo-0pscur/`. De momento, el dibujo 1 y su plano; faltan el clip real y el dibujo 2.

- `src/manga.py`: tinta de presión variable, luces en plumilla, tramas de puntos y en X, y deformación para romper la simetría.
- `src/dibujo1.py`: la cucaracha frena la chancla con dos brazos; los otros dos, en la cintura.
- `src/plano.py`: alejamiento con temblor y, a los 2,0 s, golpe con viñeta y congelado.

```
apt-get install libegl1 libgl1 && pip install skia-python opencv-python-headless shapely
python3 src/dibujo1.py out/dibujo1.png 2
python3 src/plano.py out/dibujo1.png out/muestra.mp4 720
```

Dibujo original hecho por código; no usa ninguna imagen de @0pscur.
