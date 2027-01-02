# El ataque de EE. UU. a Irán (1-2 de enero de 2027)
Vídeo vertical 9:16 para @geomad.mapas, 2:14, todo sobre mapas. Guion en `guion_tts.txt` (el largo, en `guion-largo.txt`), datos y dudas en `FUENTES.md`.

1. `python3 tools/reconocer.py CARPETA_MODELO public/voz.wav rec.json` y `python3 tools/sincronizar.py rec.json`: palabras con su segundo.
2. `python3 -c "import sys,json;sys.path.insert(0,'src');import tiempos;json.dump(tiempos.DUR,open('publicar/dur.json','w'))"`
3. `python3 tools/subtitulos.py`, `python3 tools/mezcla.py`, `python3 tools/revisa.py` (rótulos y zona segura).
4. `ESC=1 python3 tools/precarga_segura.py` y `LISTO=1 ESC=1 FPS=30 tools/render_todo.sh out/iran.mp4` (ligera: `ESC=.5 CRF=24`).

Las escenas están en `src/escenas.py`, ancladas a las palabras de la voz: con otra voz se recolocan solas.
