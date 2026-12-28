# «4 km» — la historia de Austin

Vídeo vertical 2D de 38 s sobre Austin Appelbee (13 años), que el 30 de enero de 2026 nadó unas cuatro horas y luego corrió hasta un teléfono en Quindalup (Australia Occidental) para que rescataran a su madre Joanne y a sus hermanos Beau (12) y Grace (8). Los monigotes son inventados y no imitan el aspecto de nadie.

- `src/escenas.js`: la historia, plano a plano · `src/mar.js`: mar, cielos y costa · `src/reparto.js`: la familia · `src/cosas.js`: kayak, tabla, helicóptero.
- `src/mov.js`: las zancadas y las brazadas, por claves.
- `tools/musica.py original.wav audio/musica.wav` monta la música (no incluida: es de terceros) y `tools/pulsos.py` mide los golpes.
- Vista previa: `NIVEL=.3 sh tools/mira.sh out/x.jpg 5 400 1 2 3` · Ligero: `FPS=30 sh tools/render.sh out/austin-ligero.mp4 540 .4 23` · Final: `FPS=60 sh tools/render.sh out/austin-final.mp4 1080 1 16`.

## Hechos y fuentes

Unos 4 km a nado en unas 4 horas; el kayak se llenó de agua; se quitó el chaleco porque le frenaba; cayó rendido en la playa; corrió unos 2 km (según el medio, entre 1,5 y 2); pidió un helicóptero hacia las 18:00 y se desplomó poco después (Daily Tribune; Neos Kosmos dice que se desmayó por el esfuerzo); a los tres los encontraron hacia las 20:30, a unos 14 km de la costa, agarrados a una tabla y tras cantar para animarse.

- https://www.rnz.co.nz/news/world/585839/austin-appelbee-speaks-after-superhuman-swim-off-quindalup-to-save-family-in-geographe-bay
- https://www.abc.net.au/news/2026-02-04/austin-appelbee-13yo-boy-swims-to-shore-to-save-family-australia/106301468
- https://www.wa.gov.au/government/announcements/ocean-rescue-quindalup
- https://www.irishtimes.com/world/australia/2026/02/11/im-really-scared-police-release-emergency-call-of-boy-who-swam-hours-to-rescue-family/
- https://tribune.net.ph/2026/02/13/police-release-teens-emergency-call-after-ocean-rescue
- https://neoskosmos.com/el/?p=504266

Inventado para el dibujo: ropa, colores, la sombrilla con el bolso, el tronco del camino, que cayera de rodillas y la habitación.
