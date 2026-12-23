# Mapa 3D de densidad de población: Eurasia y África

`densidad-eurasia-africa.png` (6000×4000). La altura de cada hexágono es proporcional a sus habitantes por km².

## Repetirlo

Todo cuelga de una carpeta de trabajo `S` con `S/src` (copia de `src/`) y `S/data`:

- `data/r6.gpkg`: `kontur_population_20231101_r6.gpkg.gz` de Kontur, descomprimido
  (https://geodata-eu-central-1-kontur-public.s3.amazonaws.com/kontur_datasets/)
- `data/countries.geojson`: `ne_50m_admin_0_countries` de Natural Earth
- `data/Marcellus.ttf` y `data/Cinzel.ttf`: Google Fonts

```
pip install numpy h3 shapely        # prep.py
pip install bpy==4.5.* pillow       # resto (Python 3.11)
python src/prep.py $S
python src/render.py $S $S/final.exr 6000 4000 20
python src/grade.py final.exr base.png
python src/label.py $S base.png final.exr.json final.png
```

Para otra zona: el filtro de países y el centro de la proyección están en `prep.py`; el encuadre y la altura (`HM`), en `render.py`; las ciudades, en `cities.json` y `place.json`.

Datos: Kontur Population (CC BY), noviembre de 2023. La densidad por hexágono parece tener un tope de unos 46.200 hab./km² en la fuente, así que las ciudades más densas quedan casi igualadas.
