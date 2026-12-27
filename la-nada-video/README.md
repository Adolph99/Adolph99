# La nada

Vertical de unos 82 s sobre qué es «la nada». Todo pasa en miniaturas de madera, latón y vidrio hechas en Blender; la nada es un hueco liso, sin luz, sombra ni grano, que se come la imagen. La letra cambia de color donde termina el mundo.

- **Referencia:** Short «¿Qué hay fuera del universo?» de Un tal mundo (roJ4NDpRdxE). El gancho es el mismo, palabra por palabra, porque lo pidió el usuario; el resto del guion, las escenas, los modelos y la música son propios.
- `guion_tts.txt`: texto para la voz. `tools/tiempos_prov.py`: tiempos provisionales de cada palabra. Con la voz definitiva, rehacer `datos/palabras.json` y después `tools/planos.py`: todas las escenas salen de ahí.
- `src/comun.py`: materiales, formas y el grupo de nodos NADA. `src/escenas.py`: las ocho escenas. `src/acabado.py`: brillo, grano y subtítulos. `tools/musica.py`: música sintetizada, con silencio cuando la nada llena la pantalla.

```
uv venv --python 3.13 bl && uv pip install --python bl/bin/python bpy numpy scipy pillow soundfile
tools/render_todo.sh bl/bin/python cuadros 864 24 8          # ligera (se puede cortar y seguir)
bl/bin/python tools/musica.py musica.wav [voz.wav]
bl/bin/python src/acabado.py cuadros ligera.mp4 --ancho 540 --audio musica.wav      # --zona pinta la zona segura
```
