# ¿Por qué nieva en las montañas de México, si está en el trópico?

Vídeo vertical (1080 × 1920, 1 min 30 s, con la voz del usuario) con el estilo de mapas de @ge0mad_: una sola toma sobre el globo real, toda en México: de la playa de Veracruz a la cima del Pico de Orizaba, al espacio, y a los cuatro volcanes donde nieva.

- `guion.json` / `guion_tts.txt`: texto. `src/tiempos.py` estima el segundo de cada palabra por sílabas; cuando haya voz, `public/voz.wav` y `datos/palabras.json` (`[escena, palabra, inicio, fin]`) y todo se recoloca solo. `tools/palabras.py` saca esos tiempos.
- `src/escenas.py`: cámara, rótulos y animaciones. `src/acabado.py`: enfoque, sol, cancha, lupa y burbuja de cristal, partículas, resplandor y color, todo en HDR. `src/volumen.py`: la nube. `src/dibujo.py`: líneas de los números. `src/engine.py`, `geo.py`: el globo (motor de `everest-video`, sin los efectos que aquí no se usan).
- `src/baja.py`: temperatura del suelo por satélite → `cache/lst.npz`. Las nubes van a mano (ver `public/CREDITOS.md`).

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install moderngl shapely scipy pillow opencv-python-headless rasterio
python3 src/baja.py
tools/hojas.sh prueba "3 9" "38 53"                              # fotogramas; avisa de textos fuera de la zona segura
tools/render.sh publicar/montanas_frio_ligera.mp4                # ligera
ESC=1 FPS=60 CRF=17 P=3 tools/render.sh publicar/montanas_frio.mp4   # final
```

## Datos
- **Pico de Orizaba (Citlaltépetl), 5.605 m** según el INEGI (2024). Está a 19,03° N, al sur del trópico de Cáncer (23,44° N), y a unos 122 km de la playa de Veracruz en línea recta. Todas las fuentes, en `FUENTES.md`.
- **Cancha y cabello:** 5,6 km de 149,6 millones de km son 3,7 micras en 100 m. Un cabello mide unas 70. La lupa respeta esa proporción; el sol, la Tierra y su distancia no están a escala.
- **La luz calienta poco el aire:** de la luz que llega, la atmósfera absorbe cerca del 23 % y el suelo y el mar el 48 % (NASA Earth Observatory).
- **15 y −6 °C de noche:** temperatura del **suelo**, no del aire, con cielo despejado: VIIRS/NOAA-20, celdas de 1 km, media de enero de 2026. Costa: 96,23° O 19,17° N, 17 pasadas de día (36,3 °C) y 20 de noche (15,4). Cima: 27 de día (6,7 °C) y 15 de noche (−6,2). Entre esos dos puntos hay 110 km. En el vídeo solo se dicen las de noche: de día el altiplano, seco, se calienta tanto como la costa. Los colores del mapa de día y del de noche no usan la misma escala.
- **−6,5 °C por km:** promedio de la atmósfera. Una burbuja de aire seco que sube se enfría más, cerca de 10 °C por km. Los colores de esa escena se calculan con 30 °C al nivel del mar y 6,5 °C menos por km de altura real; no son una medición.
- **La burbuja** crece más de lo real para que se note: hasta los 5.605 m, el radio aumentaría alrededor de un 20 %.
- **La humedad:** el aire que sube por la ladera del Golfo se enfría y condensa. Los alisios dejan casi toda su lluvia en las laderas; la nieve de las cimas llega sobre todo con frentes fríos, a veces con humedad del Pacífico.
- **Dónde nieva:** Pico de Orizaba, Popocatépetl, Iztaccíhuatl y Nevado de Toluca son los cuatro que se nombran; también nieva a veces en otros, como La Malinche o el Cofre de Perote, y en el norte del país, ya fuera del trópico.
- **La nieve del mapa es ilustrativa:** se pinta por altura, por encima de unos 4.000 m, para enseñar una nevada; no es una foto de un día concreto ni quiere decir que haya nieve todo el año. Las nubes, los copos, los rayos y los hilos de calor también son ilustrativos.
- El relieve está exagerado en vertical en todo el mapa.
