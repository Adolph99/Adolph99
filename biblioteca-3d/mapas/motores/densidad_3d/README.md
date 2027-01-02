# Esto no son montañas, parte 2: América

Vídeo vertical 1080×1920 para @ge0mad_, continuación de `densidad-video/` (rama `claude/quirky-tesla-54qu52`, reel DheTKgntbmp). Mismo mapa 3D de densidad y misma escala de alturas; al final aparece India al lado, también a la misma escala.

- `src/guion.py`: guion y tiempos (atados a la voz por `publicar/palabras.json`). `guion_tts.txt`: texto para la voz.
- `src/prep.py` → `src/paises.py` → `tools/cifras.py` (escribe `data/india.json`) → `src/capas.py` (luz, costas, lagos, India) → `src/grupos.py` (zonas resaltadas y ríos). `src/motor.py`: motor OpenGL, con sombras de sol en tiempo real (mapa de sombras; dirección en `SOL`, intensidad en `fsom`). `src/escenas.py`: cámara, resaltados, rótulos (todo dentro de la zona segura 8-85 % × 18-70 %).

```
apt-get update && apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install numpy scipy h3 shapely moderngl pillow opencv-python-headless
export TRABAJO=…; mkdir -p $TRABAJO/data $TRABAJO/cache
# data/r6.gpkg: kontur_population_20231101_r6.gpkg.gz descomprimido (geodata-eu-central-1-kontur-public.s3.amazonaws.com/kontur_datasets/)
# data/ de Natural Earth (github nvkelso/natural-earth-vector, geojson/): countries=ne_50m_admin_0_countries, countries10=ne_10m_admin_0_countries,
#   rivers=ne_10m_rivers_lake_centerlines, land10=ne_10m_land, lakes=ne_10m_lakes, adm1=ne_10m_admin_1_states_provinces
for p in src/prep src/paises tools/cifras src/capas src/grupos; do python3 $p.py $TRABAJO; done
python3 src/render.py $TRABAJO hoja hoja.jpg 1 20 60
ESC=.5 FPS=30 CRF=23 tools/render_todo.sh ligera.mp4
ESC=1 FPS=60 CRF=18 tools/render_todo.sh final.mp4
```
Con la voz: guardarla en `public/voz.wav`, `tools/reconocer.py` + `tools/sincronizar.py` → `publicar/palabras.json`, y volver a renderizar.

Pausas: `public/voz_original.wav` es la voz del autor tal cual (1:15). `python3 tools/pausas.py publicar/palabras_original.json 90` alarga las pausas hasta 1:30 y escribe `public/voz.wav` y `publicar/palabras.json`.

## Cifras (Kontur Population, noviembre de 2023)
- Bogotá: 30.307 hab./km² en su celda más densa (unos 36 km²), la mayor de América; después, Nueva York (23.719), Puerto Príncipe (23.692) y Buenos Aires (23.578).
- América sin Hawái: 1.037 M de 8.032 M (12,9 %). India sin islas: 1.439 M.
- La mitad de la población de América cabe en las celdas más densas: 204.000 km², el 0,5 % de unos 42,5 M km² (con Groenlandia).
- Nunavut: 2,0 M km² (México: 1,96 M) y unos 40.700 habitantes (Statistics Canada, enero de 2024). El 62,6 % de Canadá vive al sur de 47,6° N, la latitud de Seattle.
- Boston–Washington (contorno propio): 47,9 M; Canadá: 38,8 M.
- Franja central de México (18,3-21,5° N, 96,5-104° O, recuadro propio): 66,8 M, el 51,9 % del país. Centroamérica: 51,8 M.
- La Española: 23,1 M. Chile: 19,6 M. Lima, en 60 km: 11,4 M, el 34,5 % de Perú. Manaus: 2,0 M.
- Estado de Amazonas (Brasil): el 81 % vive a menos de 15 km de un gran río (solo el 21 % del suelo está tan cerca).
- Chaco paraguayo: cerca del 60 % del territorio; 2,5 % de la población según Kontur, 3,5 % según el censo de 2022.
- Descartado: «Lima, segunda ciudad más grande en un desierto» (discutible: Karachi también está en zona desértica).
