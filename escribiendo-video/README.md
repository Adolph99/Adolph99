# «Escribiendo…»

Vídeo vertical (1080 × 1920, 30 fps, 100 s) en 3D estilo anime, hecho con el motor de «La última palabra»: three.js + three-vrm en Chromium, sin IA generativa de vídeo.

Ella guardó 112 capturas de su chat. En ninguna él le decía nada; en todas, debajo de su nombre, ponía «escribiendo…».

## Comandos

```bash
npm install
node tools/muestra.mjs out/hoja.png 8 31 42      # hoja de contacto (ANCHO, COL)
python3 tools/mezcla.py                          # música + ambiente + efectos → public/mezcla.wav
bash tools/rinde.sh 540 out/ligera 12            # versión ligera; 1080 out/final 13 para la definitiva
PLANO=sonrie,todo bash tools/rinde.sh 540 out/ligera 12   # solo esos planos
sh tools/unir.sh out/ligera escribiendo-540.mp4 21
```

## Dónde está cada cosa

- `src/tiempos.js`: cada frase con su segundo de entrada y salida, y los 32 cortes. Para montar una voz se cambia aquí y se deja la pista en `public/voz.wav`.
- `src/planos.js`: actuación, luz y cámara de cada plano.
- `src/escenarios.js`: portal con lluvia, azotea (ocaso, noche, amanecer), los dos cuartos con una sola pared y la estación.
- `src/reparto.js`: Leo, Alma y la hermana (pelo, ropa y luto de él en el presente), sentarse y sujetar el teléfono.
- `src/pantallas.js`, `src/telefono.js`: lo que se ve en los teléfonos.
- `src/motor.js`, `src/actor.js`, `src/personaje.js`, `src/mundo.js`: el motor.

Textos y detalles importantes van dentro de x 86–918, y 346–1344.
