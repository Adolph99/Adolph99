#!/bin/bash
# cola.sh NOMBRE spp reb planos... : cada plano se reanuda solo si se corta
cd /tmp/claude-0/s/839712052441/scratchpad; N=$1; export SPP=$2 REB=$3; shift 3
for l in "$@"; do e=${l#*_}; n=$(python3 -c "import json;print(len(json.load(open('lst/$l.json'))))")
 for i in 1 2 3 4; do [ "$(ls f16/$l 2>/dev/null | grep -c jpg)" -ge "$n" ] && break; python3 -u escenas.py $e 0 1 1 960 lst/$l.json > log/r16_$l.txt 2>&1; done
 echo "$(date +%H:%M) $l $(ls f16/$l | grep -c jpg)/$n" >> log/avance16_$N.txt; done
