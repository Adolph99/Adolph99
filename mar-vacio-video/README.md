# ¿Y si el mar se vaciara?

Vídeo vertical de 40 s en bucle y sin voz: el nivel del mar baja sobre el relieve real y el contador lo cuenta todo. Una sola toma sobre el mismo globo.

- `src/datos.py`, `src/hornea.py`: descargan y preparan las texturas del planeta seco (en `cache/`, no se guarda en git).
- `src/globo.py`: el globo, con el mar a cualquier nivel.
- `src/escenas.py`: guion. Cámara, nivel del mar, textos, lugares y rutas, por segundos.
- `tools/umbrales.py`: a qué nivel se une cada lugar, por dónde se camina en seco y cuánta agua queda → `datos/umbrales.json`.
- `tools/mezcla.py`, `tools/render_todo.sh`: sonido y vídeo.

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install moderngl shapely scipy pillow opencv-python-headless==4.14.0.94 rasterio
python3 src/hornea.py && python3 tools/umbrales.py
SUB=1 python3 src/render.py hoja out/hoja.jpg 0 7.6 13 19.4 25 30.5       # fotogramas sueltos
tools/render_todo.sh out/mar_vacio_ligera.mp4                             # versión ligera
ESC=1 FPS=60 CRF=17 tools/render_todo.sh out/mar_vacio.mp4                # final
```

## Datos
- Londres–París se une a −35 m, Asia–América a −44 m, Patagonia–Malvinas a −161 m y África–Europa a −300 m, según GEBCO 2024 (celdas de ~450 m). En Gibraltar la bibliografía suele dar unos −280 a −290 m.
- «Queda el X % del agua» se calcula con el mismo relieve. El mar baja igual en todas partes, también en las cuencas que quedan encerradas; el Caspio y los lagos no se tocan.
- Última glaciación: hace unos 20.000 años el mar estaba unos 120-130 m más bajo. No se dibujan los hielos de entonces.
- El relieve vertical está exagerado.
