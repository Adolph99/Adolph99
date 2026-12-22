# Mapa realista

El mapa con aspecto de foto aérea del vídeo de los desiertos (el de América del Sur que gustó en @ge0mad_), listo para otros proyectos. Sirve para cualquier zona del mundo.

- `america-del-sur.jpg`: América del Sur limpia, 2160×3840, sin rótulos ni fronteras.
- `src/geo.py`: imagen de la NASA sin sombras pintadas, sombreado a más detalle, fondo marino y fronteras exactas.
- `src/engine.py`: cámara, luz, bruma, países que se levantan, rótulos y corrientes de aire. `src/volumen.py`: nubes con volumen.
- `src/foto.py`: imagen suelta de cualquier sitio. Un vídeo completo hecho con esto: `desiertos-video/`.

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install moderngl shapely scipy pillow opencv-python-headless==4.14.0.94 rasterio
ESC=2 python3 src/foto.py america-del-sur.jpg -61 -22 62 0        # lon, lat, ancho en grados, inclinación
LEVANTA="CHL" python3 src/foto.py chile.jpg -70 -30 40 30         # un país levantado
```

La primera vez descarga los datos en `cache/` (no se guarda en git); después va rápido.

Imagen: NASA Blue Marble Next Generation (dominio público). Relieve: Terrain Tiles de AWS (atribución en https://github.com/tilezen/joerd/blob/master/docs/attribution.md). Fronteras: © colaboradores de OpenStreetMap (ODbL). De muy cerca (menos de ~5° de ancho): © ESA WorldCover / Copernicus Sentinel (CC BY 4.0).
