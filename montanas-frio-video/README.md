# ¿Por qué hay hielo en las montañas si están más cerca del sol?

Vídeo vertical (1080 × 1920, 1 min 42 s sin voz grabada) con el estilo de mapas de @ge0mad_: una sola toma sobre el globo real, del Everest al espacio, a la llanura de la India, al Kilimanjaro y vuelta.

- `guion.json` / `guion_tts.txt`: texto. `src/tiempos.py` estima el segundo de cada palabra por sílabas; cuando haya voz, `public/voz.wav` y `datos/palabras.json` (`[escena, palabra, inicio, fin]`) y todo se recoloca solo. `tools/palabras.py` saca esos tiempos.
- `src/escenas.py`: cámara, rótulos y animaciones. `src/dibujo.py`: el sol, la cancha, la lupa y la burbuja. `src/engine.py`, `geo.py`: el globo (motor de `everest-video`).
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
- **−36 °C en enero en la cima del Everest:** media estimada (en la cima no hay estación permanente). En julio, unos −19 °C.
- **Cancha y cabello:** 8,85 km de 149,6 millones de km es el 0,0000059 %; en 100 m son 5,9 micras. Un cabello mide unas 70. La lupa respeta esa proporción; el sol, la Tierra y su distancia no están a escala.
- **La luz calienta poco el aire:** de la luz que llega, la atmósfera absorbe cerca del 23 % y el suelo y el mar el 48 % (NASA Earth Observatory).
- **42 °C y −3 °C:** temperatura del **suelo**, no del aire: VIIRS/NOAA-20, media de día de mayo de 2024, celdas de unos 5 km, en 86,60° E 26,40° N (Bihar, India) y en la cima del Everest, a unos 180 km. Con cielo despejado y de día.
- **−6,5 °C por km:** promedio de la atmósfera. Una burbuja de aire seco que sube se enfría más, cerca de 10 °C por km. Los colores de esa escena se calculan con 35 °C al nivel del mar y 6,5 °C menos por km de altura real; no son una medición.
- **La burbuja** crece más de lo real para que se note: hasta la altura del Everest, el radio aumentaría alrededor de un 35 %.
- **El sol quema más arriba:** la radiación ultravioleta sube cerca de un 10 % por cada 1.000 m (OMS).
- **La nieve recién caída** refleja en torno al 80 % de la luz.
- **Kilimanjaro:** 5.895 m, a 3,08° S (unos 340 km del ecuador). Sus glaciares perdieron más del 80 % en el siglo XX.
- El relieve está exagerado en vertical en todo el mapa. Los rayos de luz y los hilos de calor son ilustrativos.
