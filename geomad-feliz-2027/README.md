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

## Segunda imagen: «Un territorio por descubrir»

`territorio-2027-publicacion.jpg` (4:5) y `territorio-2027-historia.jpg` (9:16). Cada cifra es una isla con la superficie y el relieve reales de un lugar: 2, Altiplano y salar de Uyuni (Bolivia); 0, Himalaya y Tíbet; 2, Sahara con la estructura de Richat (Mauritania); 7, Gran Cañón (Arizona). Se cambian en `LUGAR`.

```
python3 src/territorio.py post territorio-2027-publicacion.jpg   # o «historia»; descarga lo que necesita en cache/
```

Imágenes: NASA Blue Marble (dominio público). Relieve: Terrain Tiles en AWS, atribución en https://github.com/tilezen/joerd/blob/master/docs/attribution.md
