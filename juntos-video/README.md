# «Juntos»

Historia corta (47,6 s, 9:16), sin voces ni diálogos, inspirada en la estructura del reel DhavaYtgbIq (allí son dos hermanos;
aquí, un padre y su hijo). Un niño empuja el bote «él solo» y la cámara se aleja: el papá tiraba de la cuerda desde el agua.
Años después es el papá quien empuja, y el hijo quien tira de la cuerda sin decirlo. Lo entiende y se abrazan.
El bote se llama MARINA, como la mamá, que muere al principio.

- Marina es la protagonista joven de `solo-una-mama-video`: mismas coletas, cintas rojas y camiseta del 7 (pedido del usuario).
- La cinta roja de Marina pasa al papá, al hijo y a la nieta: envuelve el almuerzo en el bus, está en su escritorio y vuelve en su cuello.
- Música: la del reel de referencia. El audio no está en el repositorio porque es de terceros. Pulso .6545 s; la explosión
  entra en 10,42 s, el último golpe en 24,15 s (se mueve el bote) y otro suave en 29,37 s (entiende y lo abraza).
- `src/escenas.js` historia, tiempos y luces · `src/lugares.js` fondos · `src/cosas.js` bote, bici, bus y utilería ·
  `src/reparto.js` la familia a cualquier edad, de perfil, y sus posturas.
- Todo a escala: un adulto mide 640 px (1,75 m), el bote 3,9 m con una caseta en la que cabe de pie, el bus 2,8 m. `K.pon` pinta el bote con la popa y la quilla en el origen.
- En la tormenta (`temporal`) el bote flota sobre la misma ola que después lo tapa por delante.
- Escenas de carrera (`bici`, `bus`, `corre`, `V3`): `esprint` da tres apoyos por pulso y `camara` corre con ellos (latigazo al entrar, temblor e inclinación).
- La imagen late con la canción: `tools/pulsos.py` mide cada pulso y deja `src/pulsos.json`; `cuadro.js` empuja y sacude la cámara con esa fuerza (más suave en el abrazo).
- `src/nucleo.js`, `cuerpo.js`, `luz.js`, `escena.js`, `gente.js`, `frente.js`, `cuadro.js`: motor de `papa-video`.
- Luz (`luz.js`): `iluminar` da volumen, filo de luz y tres sombras a cada figura: la proyectada (nítida en los pies, difusa a lo lejos), la de contacto
  con el suelo y la que un cuerpo echa sobre el de detrás. `oclu` (`nucleo.js`) oscurece dentro de la figura lo que queda bajo la cabeza, los brazos y el pelo.
- Luces que cambian: `LUCES[escena]` puede ser una función de `t` (rayos, lámpara que se mece, farolas que pasan). `reb` = rebote del suelo.
- Detalles vivos: `inercia` (pelo), respiración en `fig`, `pisada`, `gotas`, `motas` y `K.reflejo` (el bote en el agua).

```
npm install
python3 tools/musica.py original.wav audio/musica.wav
FPS=30 sh tools/render.sh out/prueba.mp4 540 .4 23   # versión ligera
sh tools/render.sh out/final.mp4 1080 1 16           # versión final, 60 fps
node tools/hoja.js out/hoja.jpg 6 330 1 5.6 13.3     # fotogramas en esos segundos (NIVEL=.2, más rápido)
```

## Versión 3: MARINA, sin diálogos

Pedida por el usuario: sin una sola palabra, la mamá muere, el bote lleva su nombre, la tormenta del final la pasan juntos,
y los personajes usan el modelo de `solo-una-mama-video` (reel DhYGQHpuXYP).

- **0 a 10,4 s**: la familia en la playa. El niño no quiere ayuda; Marina anima desde el bote; el papá tira de la cuerda a escondidas y pide silencio.
- **10,4 s (golpe)** `M.madre`: la tumba de MARINA con la cinta roja de su pelo. La cámara se sacude en cada pulso.
- **13 a 22,2 s**: `bici, cena, mar, zapatos, bus, llamada, corre`, dos pulsos cada una. El papá lleva la cinta al cuello; el retrato de ella está en la cocina.
- **22,2 a 34,6 s** `E2`, `E3`: el papá empuja, el hijo tira a escondidas; el recuerdo con Marina a bordo; el abrazo.
- **34,6 s (golpe)** `V1`: la misma tormenta, ahora juntos; el hijo sujeta al papá. `V2` parten el pescado, `V3` la bici, `E4` la nieta hereda la cinta.

`sacude()` (núcleo) mueve la cámara; cada escena declara sus golpes en `sac: [[segundo, fuerza]…]`. `tools/mira.sh` saca hojas de fotogramas en paralelo.
La música de la segunda vuelta la monta `tools/musica.py`: principio de la canción otra vez, 8 pulsos, salto a los 5 últimos y cierre.
