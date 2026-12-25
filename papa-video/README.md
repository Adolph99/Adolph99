# «Papá, me avergüenzas»

Historia corta (29 s, 9:16) con los monigotes de `solo-una-mama-video`. Un papá mayor lleva a la escuela la lonchera
olvidada; su hija adolescente se avergüenza de él y de su chaqueta con un corazón en el codo. Estalla el estribillo y se ve,
a un recuerdo por compás, lo que hizo por ella… y quién cosió ese corazón.

- Música: «My Ordinary Life», tomada del reel DhWE1hnP2XW. Pulso .5908 s; el estribillo entra en 7,09 s.
- `src/gente.js` personajes · `src/escenas.js` historia y tiempos · `src/decorados.js`, `src/luz.js`, `src/nucleo.js` motor.
- Durante el recuerdo la cabeza del papá queda clavada en `FIJO` (`src/cuadro.js`) y se mueve el mundo.

```
npm install
python3 tools/musica.py original.wav audio/musica.wav
sh tools/render.sh out/prueba.mp4 540 .4 23     # versión ligera
sh tools/render.sh out/final.mp4 1080 1 16      # versión final
```
