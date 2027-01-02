#!/bin/bash
# Texturas y alturas -> cache/ (NASA GIBS, Terrain Tiles y mapas de paquetes npm)
cd "$(dirname "$0")/.."; mkdir -p cache out; cd cache
G='https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&STYLES=&FORMAT=image/jpeg&SRS=EPSG:4326&WIDTH=2048&HEIGHT=2048'
for i in 0 1 2 3; do for j in 0 1; do x=$((-180+90*i)); y=$((0-90*j)); for L in BlueMarble_NextGeneration:ng VIIRS_Black_Marble:nb; do curl -sS -m 90 "$G&LAYERS=${L%%:*}&BBOX=$x,$y,$((x+90)),$((y+90))" -o ${L##*:}_${i}_$j.jpg & done; done; done; wait
for x in $(seq 0 31); do for y in $(seq 0 31); do echo "$x $y"; done; done | xargs -P 16 -L1 bash -c 'curl -sS -m 30 --retry 3 -o te_$0_$1.png https://s3.amazonaws.com/elevation-tiles-prod/terrarium/5/$0/$1.png'
n(){ curl -sS -m 90 https://registry.npmjs.org/$1/-/$1-$2.tgz | tar xz -O package/$3 > $(basename $3); }
for f in mars-2k moon-lroc-2k venus-2k-balanced; do n astraeus 0.15.2 src/assets/textures/$f.jpg & done; n spacekit.js 0.1.1 src/assets/skybox/nasa_tycho.jpg & n three-globe 2.45.7 example/clouds/clouds.png & wait
