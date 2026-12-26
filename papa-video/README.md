# «Papá, me avergüenzas»

Historia corta (35 s, 9:16). Un papá vende helados en la plaza y su hija adolescente se avergüenza de él delante de sus
amigos. La cámara entra en la cabeza de él: la mamá se fue con otro hombre, se quedó sin nada y con una bebé llorando.
Cuando la toma en brazos estalla el estribillo, y los recuerdos alternan el trabajo duro con los ratos de jugar con ella.
Al final los recuerdos vuelan de regreso hacia él.

- Música: «My Ordinary Life», tomada del reel DhWE1hnP2XW. Pulso .5908 s; el estribillo entra en 11,82 s.
- `src/escenas.js` historia, tiempos y luces · `src/lugares.js` fondos · `src/gente.js` personajes de perfil y utilería ·
  `src/frente.js` los mismos personajes de frente y de espaldas (barba y pérdida de pelo según la edad, flequillo de ella).
- `src/cuerpo.js` anatomía: brazos y piernas con volumen, hombros fundidos con el torso, manos con palma, dedos y pulgar
  (`rel`, `abi`, `jun`, `pu`), zapatos y manos grandes de primer plano. De espaldas, la espalda y el pelo tapan los brazos.
- `src/nucleo.js` motor; `solve` obliga a codos, rodillas y tobillos a doblar solo en el sentido humano.
- `src/escena.js` actores, cámara y globos · `src/luz.js`, `src/cuadro.js` luz y composición (60 fps; el decorado se baña de luz una vez por escena en `fondo`, de `src/escenas.js`).

```
npm install
python3 tools/musica.py original.wav audio/musica.wav
sh tools/render.sh out/prueba.mp4 540 .4 23     # versión ligera
sh tools/render.sh out/final.mp4 1080 1 16      # versión final
```
