# América no cabe en la Luna

Vídeo vertical, 45 s, a partir de la idea del reel DhV5YZnCqCQ. Los países de América se despegan del globo y se ajustan a la Luna con su superficie real; España llega tarde y no cabe en el hueco.

- `guion.txt`: texto de la voz. `public/voz.wav`: voz definitiva (TTS del autor del canal). `public/asr.json`: segundo de cada palabra según el reconocedor Parakeet (sherpa-onnx); `tools/tiempos.py` lo convierte en `public/palabras.json`, y de ahí salen cámara, vuelos, golpes y subtítulos. `tools/voz_prov.py`: voz provisional con Piper.
- `src/geometria.py`: países en proyección equivalente y reparto de la Luna (diagrama de potencia + transporte óptimo). `src/motor.py`: render. `src/escenas.py`: tiempos y cámara. `src/render.py`: rótulos, subtítulos y salida.

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install moderngl shapely scipy pillow opencv-python-headless soundfile
sh src/descarga.sh && python3 src/texturas.py && python3 src/geometria.py
python3 tools/tiempos.py && python3 tools/mezcla.py
ESC=.5 FPS=30 CRF=23 SS=2 tools/render_todo.sh out/ligera.mp4
ESC=1 FPS=60 CRF=18 SS=1.5 tools/render_todo.sh out/final.mp4
```

## Datos (km²)
Luna 37 932 330 (4πr², r = 1737,4 km). Canadá 9 984 670, EE. UU. 9 525 067 (sin aguas costeras), Brasil 8 515 767, Argentina 2 780 400, México 1 964 375, Perú 1 285 216, Colombia 1 141 748, Bolivia 1 098 581, Venezuela 916 445, Paraguay 406 752: suman 37 619 021 = 99,2 %. Hueco: 313 309. No caben Chile (756 102), Centroamérica (unos 520 000) ni España (505 990; 75 en la Luna entera). América completa, con Groenlandia, unos 42 millones. Midiendo los contornos de Natural Earth salen las mismas conclusiones (98,7 %).
