#!/bin/sh
# Datos que no se guardan en git -> cache/
cd "$(dirname "$0")/.."; mkdir -p cache; cd cache
curl -sSLo ne10.json https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson
