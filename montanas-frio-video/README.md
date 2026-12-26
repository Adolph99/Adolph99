# ¿Por qué hay hielo en las montañas si están más cerca del sol?

Vídeo vertical (1080 × 1920, 1 min 42 s sin voz grabada) con el estilo de mapas de @ge0mad_: una sola toma sobre el globo real, toda en los Andes: del Chimborazo al espacio, al desierto y al Huascarán, y a los glaciares del Perú.

- `guion.json` / `guion_tts.txt`: texto. `src/tiempos.py` estima el segundo de cada palabra por sílabas; cuando haya voz, `public/voz.wav` y `datos/palabras.json` (`[escena, palabra, inicio, fin]`) y todo se recoloca solo. `tools/palabras.py` saca esos tiempos.
- `src/escenas.py`: cámara, rótulos y animaciones. `src/dibujo.py`: el sol, la cancha, la lupa y la burbuja. `src/engine.py`, `geo.py`: el globo (motor de `everest-video`, sin los efectos que aquí no se usan).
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
- **Chimborazo (6.263 m, 1,47° S):** su cima es el punto de la superficie más alejado del centro de la Tierra (unos 6.384,4 km), porque el planeta es más ancho en el ecuador. Está en el trópico, así que dos veces al año el sol le pasa por encima: en ese momento ningún otro punto fijo del suelo puede estar más cerca del sol. Es una deducción geométrica propia a partir de ese dato (NOAA y Wikipedia); las fuentes suelen decir «el punto más cercano a las estrellas».
- **Cancha y cabello:** 6,26 km de 149,6 millones de km son 4,2 micras en 100 m. Un cabello mide unas 70. La lupa respeta esa proporción; el sol, la Tierra y su distancia no están a escala.
- **La luz calienta poco el aire:** de la luz que llega, la atmósfera absorbe cerca del 23 % y el suelo y el mar el 48 % (NASA Earth Observatory).
- **49 °C y −5 °C:** temperatura del **suelo**, no del aire, de día y con cielo despejado: VIIRS/NOAA-20, mayo de 2024. Media de 27 días en 78,105° O 9,615° S (interior de la costa de Áncash, Perú) y de 16 días en la cima sur del Huascarán (−5,4 °C; mediana −6,9), a 77 km. Celdas de 1 km en esa zona y de 5 km en el resto del mapa.
- **−6,5 °C por km:** promedio de la atmósfera. Una burbuja de aire seco que sube se enfría más, cerca de 10 °C por km. Los colores de esa escena se calculan con 33 °C al nivel del mar y 6,5 °C menos por km de altura real; no son una medición. En el gancho, igual, con 18 °C.
- **La burbuja** crece más de lo real para que se note: hasta los 6.768 m, el radio aumentaría alrededor de un 25 %.
- **El sol quema más arriba:** la radiación ultravioleta sube cerca de un 10 % por cada 1.000 m (OMS).
- **La nieve recién caída** refleja en torno al 80 % de la luz.
- **68 % de los glaciares tropicales:** cifra del INAIGEM para el Perú (inventario de 2023), que también informa de que ha perdido más del 56 % de esa superficie en seis décadas. Los puntos marcan diez cordilleras con glaciares, no todas, y sin tamaño real.
- El relieve está exagerado en vertical en todo el mapa. Los rayos de luz y los hilos de calor son ilustrativos.
