#!/bin/bash
set -e; cd "$(dirname "$0")/.."; mkdir -p cache/ne out
curl -sL -o cache/ne/osm.tgz https://registry.npmjs.org/@geo-maps/countries-coastline-100m/-/countries-coastline-100m-0.6.0.tgz; tar xzf cache/ne/osm.tgz -C cache/ne
curl -sL -o cache/lakes.json https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_lakes.geojson
curl -sL https://codeload.github.com/Tristan-Hotham/ice-ages/tar.gz/refs/heads/main | tar xzO ice-ages-main/data/ice_outlines.geojson > cache/hielo.geojson
for z in mundo bering europa florida; do for k in sat h; do python3 src/baja.py $z $k & done; done; wait
python3 src/capas.py mundo niveles hielo color
python3 - <<'P'
import numpy as np      # la foto de la NASA no cubre el último tramo de la Antártida: se continúa el hielo
c = np.load("cache/mundo_c.npy", mmap_mode="r+"); j = int(174.6 / 180 * 8192) - 30
for y in range(j, 8192): c[y] = c[j - 1 - (y - j) % 200]
c.flush()
P
for z in europa florida bering; do python3 src/capas.py $z niveles hielo color; done
