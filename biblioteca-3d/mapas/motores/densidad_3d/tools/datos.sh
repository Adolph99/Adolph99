#!/bin/bash
# descarga en cache/data lo que piden src/prep.py y los demás (185 MB comprimidos)
cd "$(dirname "$0")/.."; export TRABAJO=${TRABAJO:-$PWD/cache}; mkdir -p $TRABAJO/{data,cache}; cd $TRABAJO/data
[ -s r6.gpkg ] || curl -sS https://geodata-eu-central-1-kontur-public.s3.amazonaws.com/kontur_datasets/kontur_population_20231101_r6.gpkg.gz | gunzip > r6.gpkg
for q in countries=ne_50m_admin_0_countries countries10=ne_10m_admin_0_countries rivers=ne_10m_rivers_lake_centerlines land10=ne_10m_land lakes=ne_10m_lakes adm1=ne_10m_admin_1_states_provinces; do [ -s ${q%%=*}.geojson ] || curl -sS -o ${q%%=*}.geojson https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/${q##*=}.geojson; done
