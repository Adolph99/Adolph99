#!/bin/bash
# rehace el cierre con mas detalle de cerca; reanudable
cd /tmp/claude-0/s/839712052441/scratchpad; export REB=2 SPP=4; exec 9>colaf.lock; flock -n 9 || { echo ocupado; exit 0; }
for i in 1 2 3 4; do [ "$(ls f1080/29_cierre_c 2>/dev/null | grep -c jpg)" -ge 88 ] && break; python3 -u escenas_c.py cierre 0 1 1 1920 t1080/29_cierre_c.json >> log/f_29_cierre_c.txt 2>&1; done
echo "$(date -u +%H:%M) 29_cierre_c $(ls f1080/29_cierre_c | grep -c jpg)/88" | tee -a log/avancef.txt
