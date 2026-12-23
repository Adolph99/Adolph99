# Europa contra América

Edit vertical de 20 s para @ge0mad_: el esquema del reel «Golems aura farming» (amenaza, silencio, golpe) contado solo con mapas en relieve y banderas.

- `src/escenas.py`: textos, cifras, cámara y tiempos, contados en pulsos de la música (99,384 por minuto; el golpe cae en el pulso 20 = 12,07 s).
- `src/engine.py`, `src/geo.py`: motor de `mapa-realista/` (rama de los desiertos) con banderas sobre el relieve, color del golpe, destellos y rayos.
- `tools/musica.py`: música original sintetizada, sin muestras ajenas. El ritmo coincide con el de la canción del reel, por si se quiere cambiar por ella al publicar en Instagram.

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install moderngl shapely scipy pillow opencv-python-headless==4.14.0.94
ESC=.5 FPS=30 tools/render_todo.sh out/ligera.mp4      # para revisar
ESC=1 FPS=60 tools/render_todo.sh out/final.mp4        # calidad final
```

Cifras: PIB nominal de 2026, FMI (Perspectivas de la economía mundial, octubre de 2026), en billones de dólares (10¹²): EEUU 32,64 · UE 22,81 · Alemania 5,47 · Reino Unido 4,27 · Francia 3,55 · Italia 2,70 · Brasil 2,65 · México 2,18 · España 2,09. «UE + Reino Unido» = 27,08. No se dice «toda Europa» porque con Rusia, Turquía, Suiza y Noruega la suma es otra. Los datos por país se leyeron en worldometers.info, que cita al FMI; los de EEUU y la UE, en el DataMapper del FMI.

Procedencia: satélite NASA Blue Marble Next Generation (dominio público); relieve, Terrain Tiles de AWS (atribución en https://github.com/tilezen/joerd/blob/master/docs/attribution.md); fronteras © colaboradores de OpenStreetMap (ODbL); banderas de flag-icons (MIT); tipografía Barlow Condensed (OFL).
