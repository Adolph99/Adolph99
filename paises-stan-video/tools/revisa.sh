#!/bin/bash
# hojas de control con subtítulos y zona segura: tools/revisa.sh nombre t t … (hasta 6 segundos por hoja)
cd "$(dirname "$0")/.."; export LP_NUM_THREADS=1; ESC=.334 python3 src/render.py hoja out/$1.jpg ${@:2} && python3 tools/guias.py out/$1.jpg 324
