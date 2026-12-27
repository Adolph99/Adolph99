# Top 10: los países más densamente poblados
Vídeo vertical de 67 s, sin voz: cada país se levanta como un edificio de luces; la altura es proporcional a sus habitantes por km², con la misma escala para los diez.

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install moderngl shapely scipy pillow opencv-python-headless rasterio pyarrow
python3 tools/edificios.py                       # edificios reales → cache/edificios.pkl
for k in mundo ESP MUS BRB PSE VAT BGD MDV MLT BHR SGP MCO; do EDIF=cache/edificios.pkl python3 src/prepara.py $k; done
python3 src/video.py hoja out/h.jpg 3 8 20 47    # fotogramas; avisa de textos fuera de la zona segura
tools/render.sh publicar/top10_densidad_ligera.mp4
ESC=1 FPS=60 CRF=18 tools/render.sh publicar/top10_densidad.mp4     # final
```
- `datos/densidad.json`: cifras, orden y criterio. `src/lugares.py`: encuadres. `src/video.py`: cámara, tiempos (en pulsos de la música, 77 por minuto) y rótulos. `src/motor.py`: motor. `tools/mezcla.py`: música.

## Datos y licencias que se toma el dibujo
- Cuentan los miembros y observadores de la ONU. Quedan fuera los territorios (Macao, Hong Kong, Gibraltar…) y Taiwán, que con 653 hab./km² iría 10.º, por delante de Mauricio.
- Mónaco: 18.537 con sus 2,08 km² reales. La ONU publica 25.732 porque divide entre 1,49 km².
- Malta y Maldivas están casi empatadas: en las cifras de la ONU para 2025 van al revés.
- «Toda la humanidad cabría en España»: 8.162 millones ÷ 18.537 = unos 440.000 km²; España tiene unos 506.000.
- «m² por persona» reparte todo el territorio, calles y campo incluidos; no es el tamaño de las casas.
- Las islas de Maldivas van un poco engordadas; las ventanas son decorativas. Cada raya de la torre son 500 hab./km².
- Los puntos de luz del principio salen de las luces nocturnas reales; no son un recuento de personas.
