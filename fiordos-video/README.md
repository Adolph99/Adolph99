# Fiordos de Noruega (en curso)

Animaciones 3D verticales hechas con Blender (`pip install bpy`) sobre terreno real. Todavía no hay montaje, voz ni fotos.

- `tools/geo.py`, `g2.py`–`g5.py`, `prep.py`, `ao.py`: descargan y preparan relieve (AWS Terrain Tiles), satélite (Sentinel-2, NASA Blue Marble) y oclusión.
- `tools/lib3d.py`, `tools/escenas.py`: materiales, luz y las 15 escenas. `todo.sh` renderiza el borrador.
- `tools/wm.py`: busca fotos y vídeos en Wikimedia Commons con autor y licencia.

Orden: `g2`, `prep`, `g3`, `g4`, `g5`, `ao`, `escenas`. Antes hace falta `geir_dem.npy` (relieve de Geiranger con `geo.dem(12, (385000,6873000,430000,6910000), "EPSG:32632", 10)`) y las texturas `tx/`, sacadas de «Photorealistic Texture Pack 1» (CC0, opengameart.org). Las rutas apuntan a la carpeta temporal de la sesión.
