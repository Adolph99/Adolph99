# «Fuiste todo» (personajes anime 3D)

Vídeo vertical (1080 × 1920, 30 fps, 58 s). Misma historia que `../fuiste-todo-video` (monigotes), con el motor de «La última palabra»: three.js + three-vrm en Chromium.

```bash
npm install
python3 voz/corta.py && python3 tools/mezcla.py                              # música + efectos → public/mezcla.wav (numpy, scipy, soundfile, ffmpeg)
node tools/muestra.mjs out/hoja.png 1 8 35           # fotogramas de esos segundos
node tools/espia.mjs out/e.png 35 ella head 0,.1,1 .5  # primer plano de un hueso
bash tools/rinde.sh 540 out/ligera 15                # ligera; 1080 out/final 13 para la definitiva
PLANO=exper,todo bash tools/rinde.sh 540 out/ligera 15
sh tools/unir.sh out/ligera out/fuiste-todo-ligera.mp4 23
```

- `src/tiempos.js`: diálogos, planos y clics de la cámara de fotos, (la música se encaja a ellos en `tools/mezcla.py`).
- `src/planos.js`: actuación, luz y cámara. `FOTOS`: qué instante y recorte usa cada foto instantánea.
- `src/escenarios.js`: muelle, girasoles, noria, calle, colina (4 estaciones), casa. `src/objetos.js`: cámara, estuche, álbum, paraguas…
- `src/reparto.js`, `src/edad.js`: ella, él y él de mayor (ropa, pelo, poses).
- `src/motor.js`, `actor.js`, `personaje.js`, `mundo.js`, `lagrima.js`: el motor.
- `voz/corta.py`: coloca las frases de las dos voces; de ahí salen la boca de ella y la entrada de cada palabra (`src/voz.js`). Él no mueve la boca: lo piensa.
