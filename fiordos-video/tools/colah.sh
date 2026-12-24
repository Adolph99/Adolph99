#!/bin/bash
# hielo a 1080p con menos malla (escenas_h.py) y sin guardar datos entre fotogramas; reanudable
cd /tmp/claude-0/s/839712052441/scratchpad; export REB=2 SPP=4 PERS=0; exec 9>colaf.lock; flock -n 9 || { echo ocupado; exit 0; }
for l in 03_hielo 05_hielo; do n=$(python3 -c "import json;print(len(json.load(open('lst_f1080/$l.json'))))")
 for i in $(seq 12); do [ "$(ls f1080/$l 2>/dev/null | grep -c jpg)" -ge "$n" ] && break; python3 -u escenas_h.py hielo 0 1 1 1920 lst_f1080/$l.json >> log/fh_$l.txt 2>&1; done
 echo "$(date -u +%H:%M) $l $(ls f1080/$l | grep -c jpg)/$n" | tee -a log/avancef.txt; done
