# Esto no son montañas, parte 2: América

> Primer guion de América (Canadá, Estados Unidos en dos, Andes, Brasil, Buenos Aires), con la voz del autor. La versión con los datos nuevos y sombras está en `densidad-america-video/`.
> Las escenas conservan los tiempos del borrador sin voz (`publicar/est.json`); `tools/colocar.py` coloca cada frase de `public/voz_original.wav` en su escena alargando solo los silencios, y da `public/voz.wav` y `publicar/palabras.json` (los subtítulos). Antes de `grupos.py` hay que ejecutar `paises.py`.

Vídeo vertical 1080×1920 para @ge0mad_, continuación de `densidad-video/` (rama `claude/quirky-tesla-54qu52`, reel DheTKgntbmp). Mismo mapa 3D de densidad y misma escala de alturas; al final aparece India al lado, también a la misma escala.

- `src/guion.py`: guion y tiempos (estimados hasta que exista `publicar/palabras.json`). `guion_tts.txt`: texto para la voz.
- `src/prep.py` → `src/paises.py` → `tools/cifras.py` (escribe `data/india.json`) → `src/capas.py` (luz, costas, lagos, India) → `src/grupos.py` (zonas resaltadas y frontera). `src/motor.py`: motor OpenGL. `src/escenas.py`: cámara, resaltados, rótulos (todo dentro de la zona segura 8-85 % × 18-70 %).

```
apt-get update && apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install numpy scipy h3 shapely moderngl pillow opencv-python-headless
export TRABAJO=…; mkdir -p $TRABAJO/data $TRABAJO/cache
# data/r6.gpkg: kontur_population_20231101_r6.gpkg.gz descomprimido (geodata-eu-central-1-kontur-public.s3.amazonaws.com/kontur_datasets/)
# data/ de Natural Earth (github nvkelso/natural-earth-vector, geojson/): countries=ne_50m_admin_0_countries, countries10=ne_10m_admin_0_countries,
#   land10=ne_10m_land, lakes=ne_10m_lakes, adm1=ne_10m_admin_1_states_provinces, fronteras=ne_10m_admin_0_boundary_lines_land
for p in src/prep src/paises tools/cifras src/capas src/grupos; do python3 $p.py $TRABAJO; done
python3 src/render.py $TRABAJO hoja hoja.jpg 1 20 60
ESC=.5 FPS=30 CRF=23 tools/render_todo.sh ligera.mp4
ESC=1 FPS=60 CRF=18 tools/render_todo.sh final.mp4
```
Con la voz: guardarla en `public/voz.wav`, `tools/reconocer.py` + `tools/sincronizar.py` → `publicar/palabras.json`, y volver a renderizar.

## Cifras (Kontur Population, noviembre de 2023)
- Bogotá: 30.307 hab./km² en su celda más densa (unos 36 km²), la mayor de América; después, Nueva York (23.719), Puerto Príncipe (23.692) y Buenos Aires (23.578).
- América sin Hawái: 1.037 M de 8.032 M (12,9 %). India sin islas: 1.439 M.
- Canadá: el 64,7 % a menos de 100 km de EE. UU. EE. UU.: el 75 % al este del meridiano 100° O.
- Franja central de México (18,3-21,5° N, 96,5-104° O, recuadro propio): 66,8 M, el 51,9 % del país. Centroamérica: 51,8 M.
- La Española: 23,1 M. Chile: 19,6 M. Manaus: 2,0 M.
- Brasil a menos de 150 km de la costa: 57 % (el IBGE da 54,8 % en el censo de 2022). Gran Buenos Aires con La Plata: 16,8 M, el 36,6 % de Argentina.
