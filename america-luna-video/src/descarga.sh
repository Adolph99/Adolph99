#!/bin/sh
# Datos que no se guardan en git -> cache/
cd "$(dirname "$0")/.."; mkdir -p cache; cd cache
curl -sSLo ne10.json https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson
curl -sSLo ce_hi.jpg https://raw.githubusercontent.com/CelestiaProject/CelestiaContent/master/textures/hires/moon.jpg
curl -sSLo st_moon_normals.png https://raw.githubusercontent.com/Stellarium/stellarium/master/textures/moon_normals.png
