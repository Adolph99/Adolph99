# «Papá, me avergüenzas»

Historia corta (29 s, 9:16). Un papá vende helados con su carrito en la plaza; su hija adolescente se avergüenza de él
delante de sus amigos. Estalla el estribillo y se ve, a un recuerdo cada dos pulsos, todo lo que salió de ese carrito…
y de quién es la manita azul que lleva pintada.

- Música: «My Ordinary Life», tomada del reel DhWE1hnP2XW. Pulso .5908 s; el estribillo entra en 7,09 s.
- `src/escenas.js` historia, tiempos y luces · `src/lugares.js` fondos · `src/gente.js` personajes, posturas derechas y utilería.
- `src/escena.js` actores, cámara y globos · `src/luz.js`, `src/cuadro.js`, `src/nucleo.js` motor.

```
npm install
python3 tools/musica.py original.wav audio/musica.wav
sh tools/render.sh out/prueba.mp4 540 .4 23     # versión ligera
sh tools/render.sh out/final.mp4 1080 1 16      # versión final
```
