# «Fuiste todo»

Historia triste de amor (58 s, 9:16, monigotes 2D). Final pedido por el usuario: ella «Fuiste una experiencia maravillosa», él «Para ti, sí… Y tú fuiste todo para mí».
Ella numera cada foto de su álbum como una experiencia más (él acaba siendo la #45); él esconde un anillo y conserva una sola foto, la de ella, rotulada «Todo».

- 0 s andén: «No me esperes», el anillo a la espalda · 5 a 24 s recuerdos, que terminan en foto (#41 a #44) · 24 s la casa, ensaya la pregunta; «Me voy.»
- 29 s despedida · 38,6 s se cierran las puertas y se va el tren · 43,4 s el álbum de ella · 48,2 s los años de él, el banco, el árbol y la foto.
- `src/escenas.js` historia, tiempos y luces (una frase del piano = 4,8 s, `PU(k)`) · `src/reparto.js` los dos personajes, ropa y utilería · `src/lugares.js` fondos.
- `src/nucleo.js`, `cuerpo.js`, `luz.js`, `escena.js`, `gente.js`, `cuadro.js`: motor de `juntos-video`.
- Sonido: piano CC0 de `amor-prohibido-video/public` (créditos allí) y efectos; `tools/mezcla.py` lo monta. Letra de las fotos: Caveat (OFL, `fuentes/`).

```
npm install && python3 tools/mezcla.py
FPS=30 sh tools/render.sh out/ligera.mp4 540 .5 23   # versión ligera (unos 7 min)
sh tools/render.sh out/final.mp4 1080 1 16           # versión final, 60 fps
sh tools/mira.sh out/hoja.jpg 6 300 1 5.6 13.3       # fotogramas en esos segundos
```
