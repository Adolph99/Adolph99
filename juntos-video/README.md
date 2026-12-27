# «Juntos»

Historia corta (35,7 s, 9:16), sin voces, inspirada en la estructura del reel DhavaYtgbIq (allí son dos hermanos; aquí, un
padre y su hijo). Un niño empuja el bote «él solo»: «¡No me ayudes, papá!». La cámara se aleja y se ve que el papá tiraba de
la cuerda desde el agua: «Sí, hijo. Tú solito». Tras una vida de ayudas calladas, es el papá quien empuja el bote, y el hijo
quien tira de la cuerda sin decirlo. Lo entiende, recuerda aquella mañana y se abrazan.

- El pañuelo rojo pasa del papá al hijo: envuelve el almuerzo en el bus, está en su escritorio y vuelve en su cuello.
- Música: la del reel de referencia. El audio no está en el repositorio porque es de terceros. Pulso .6545 s; la explosión
  entra en 10,42 s, el último golpe en 24,15 s (se mueve el bote) y otro suave en 29,37 s (entiende y lo abraza).
- `src/escenas.js` historia, tiempos y luces · `src/lugares.js` fondos · `src/cosas.js` bote, bici, bus y utilería ·
  `src/reparto.js` el papá y el hijo a cualquier edad, de perfil y de frente, y sus posturas.
- `src/nucleo.js`, `cuerpo.js`, `luz.js`, `escena.js`, `gente.js`, `frente.js`, `cuadro.js`: motor de `papa-video`.

```
npm install
python3 tools/musica.py original.wav audio/musica.wav
FPS=30 sh tools/render.sh out/prueba.mp4 540 .4 23   # versión ligera
sh tools/render.sh out/final.mp4 1080 1 16           # versión final, 60 fps
node tools/hoja.js out/hoja.jpg 6 330 1 5.6 13.3     # fotogramas en esos segundos (NIVEL=.2, más rápido)
```

## Segunda vuelta del golpe (34,6 s al final)

Pedida por el usuario tras ver la primera versión: después del abrazo vuelve el golpe fuerte de la canción.
`V1` los dos saltando olas, `V2` el hijo devuelve el «Yo ya comí» y parten el pescado, `V3` el papá en la bici
(«¡No me sueltes!»), `E4` la nieta empuja el bote y papá y abuelo tiran juntos: «Sí, hija. Tú solita».
La música la monta `tools/musica.py`: principio de la canción otra vez, 8 pulsos, salto a los 5 últimos y cierre.
