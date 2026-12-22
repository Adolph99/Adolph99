# Fiordos de Noruega

Vídeo horizontal 16:9 (3:48) con voz del usuario (TTS), animaciones 3D sobre terreno real, vídeos y fotos de Pixabay, subtítulos y música.

- `guion_tts.txt`: guion limpio para la voz.
- `tools/geo.py`, `g2.py`–`g5.py`, `prep.py`, `ao.py`, `prep2.py`: relieve (AWS Terrain Tiles), satélite (Sentinel-2, NASA Blue Marble), texturas, lagos, bosque y oclusión.
- `tools/lib3d.py`, `detalle.py`, `escenas.py`: materiales, luz, terreno fino con árboles y las 15 escenas en Blender (`pip install bpy`).
- `tools/dtw2.py`: sincroniza el guion con la voz palabra a palabra (usa `dtw.py`/espeak). La voz omite la frase del crucero.
- `tools/m16.py`: lista de planos atada a palabras de la voz; `listas` genera los fotogramas que hay que renderizar y `segs` monta cada plano.
- `tools/cola.sh`: renderiza planos por colas y se reanuda si se corta.
- `tools/etiq16.py`, `final16.py`, `audio16.py`: etiquetas ancladas al 3D, subtítulos, mezcla y unión.
- `montaje.py`, `final.py`, `etiquetas.py`, `audio.py`, `todo.sh`: versión vertical anterior.

Orden: `m16.py listas` → `cola.sh` → `etiq16.py <escena>` → `audio16.py` → `final16.py salida.mp4`. Las rutas apuntan a la carpeta temporal de la sesión.
