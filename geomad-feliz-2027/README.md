# Feliz 2027 · @geomad.mapas

El 2027 amanece detrás de América de noche y salen fuegos artificiales de ciudades reales.

- `feliz-2027-publicacion.jpg`: 2160×2700 (4:5), para el perfil.
- `feliz-2027-historia.jpg`: 2160×3840 (9:16), para historia o reel.

```
pip install numpy pillow requests opencv-python-headless
python3 src/datos.py                                    # descarga las capas en cache/ (no va a git)
python3 src/imagen.py post feliz-2027-publicacion.jpg   # o «historia»; tercer argumento: escala (2 por defecto)
```

Las ciudades y sus explosiones están en `CIUDADES`; las medidas de cada formato, en `FMT` (`src/imagen.py`).
Imágenes: NASA Black Marble 2016 y Blue Marble (dominio público). Letra: Barlow Condensed (OFL).
