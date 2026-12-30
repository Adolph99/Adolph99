# El mar Caspio: ¿mar o lago?
Versión en español, para @ge0mad_, del reel `DemaFwSscs1` de GeoGlobeTales. **En curso:** hay guion, fuentes y motor de mapas; faltan la voz definitiva y las escenas.

- `guion_tts.txt`: texto de la voz. `fuentes.md`: datos contrastados.
- `src/`: motor de `darien-video`, sin `escenas.py` ni `capas.py`, que se escriben para este vídeo (`caida.py`, `render.py`, `tools/mezcla.py` y `tools/subtitulos.py` aún son los del Darién y hay que adaptarlos). `src/datos.py` baja el fondo del Caspio (GEBCO).
- `public/voz.wav` es una voz provisional de una versión anterior del guion (igual que `publicar/palabras.json`). Al llegar la buena: `tools/reconocer.py MODELO public/voz.wav rec.json` y `tools/sincronizar.py rec.json`.
