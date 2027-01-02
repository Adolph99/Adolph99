# «Escribiendo…»

Vídeo vertical (1080 × 1920, 30 fps, 108 s) en 3D estilo anime, hecho con el motor de «La última palabra»: three.js + three-vrm en Chromium, sin IA generativa de vídeo.

Ella guardó 112 capturas de su chat. En ninguna él le decía nada; en todas, debajo de su nombre, ponía «escribiendo…».

## Comandos

```bash
npm install
node tools/muestra.mjs out/hoja.png 8 31 42      # hoja de contacto (ANCHO, COL)
python3 tools/voz.py                             # coloca las dos voces según tools/guion.txt → public/voz.wav y src/voz.js
python3 tools/mezcla.py                          # voz + música + ambiente + efectos → public/mezcla.wav
bash tools/rinde.sh 540 out/ligera 12            # versión ligera; 1080 out/final 13 para la definitiva
PLANO=sonrie,todo bash tools/rinde.sh 540 out/ligera 12   # solo esos planos
sh tools/unir.sh out/ligera escribiendo-540.mp4 21
```

## Dónde está cada cosa

- `tools/guion.txt`: cada frase, quién la dice, la pausa de antes y su trozo de audio. `src/tiempos.js`: los 32 cortes, atados a las palabras de la voz.
- `src/planos.js`: actuación, luz y cámara de cada plano.
- `src/escenarios.js`: portal con lluvia, azotea (ocaso, noche, amanecer), los dos cuartos con una sola pared y la estación.
- `src/reparto.js`: Leo, Alma y la hermana (pelo, ropa y luto de él en el presente), sentarse y sujetar el teléfono.
- `src/pantallas.js`, `src/telefono.js`: lo que se ve en los teléfonos.
- `src/motor.js`, `src/actor.js`, `src/personaje.js`, `src/mundo.js`: el motor.

Textos y detalles importantes van dentro de x 86–918, y 346–1344.
