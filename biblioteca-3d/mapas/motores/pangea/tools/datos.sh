#!/bin/bash
# prepara en cache/ lo que pide src/prepara.py: el mapa sale de mapas/imagenes de esta biblioteca y las alturas, de Terrain Tiles
cd "$(dirname "$0")/.."; I=../../imagenes; mkdir -p cache/w cache/te; cp $I/mundo/mundo_8k.jpg cache/w/mundo.jpg; cp $I/relieve_y_mascaras/mundo_m.png cache/w/
for x in $(seq 0 15); do for y in $(seq 0 15); do echo "$x $y"; done; done | xargs -P 16 -L1 bash -c '[ -s cache/te/$0_$1.png ] || curl -sS -m 30 --retry 3 -o cache/te/$0_$1.png https://s3.amazonaws.com/elevation-tiles-prod/terrarium/4/$0/$1.png'
python3 src/prepara.py cache
