#!/bin/bash
# render final 1080p, reanudable: colaf.sh  (cada plano: spp en la lista)
cd /tmp/claude-0/s/839712052441/scratchpad; export REB=2
exec 9>colaf.lock; flock -n 9 || { echo ocupado; exit 0; }
while read l s; do e=${l#*_}; n=$(python3 -c "import json;print(len(json.load(open('lst_f1080/$l.json'))))")
 python3 - "$l" <<'P'
import sys,glob,os
from PIL import Image
f=sorted(glob.glob(f"f1080/{sys.argv[1]}/*.jpg"),key=os.path.getmtime)[-2:]
for q in f:
    try: Image.open(q).load()
    except Exception: os.remove(q);print("truncado",q)
P
 for i in 1 2 3 4; do [ "$(ls f1080/$l 2>/dev/null | grep -c jpg)" -ge "$n" ] && break; SPP=$s python3 -u escenas.py $e 0 1 1 1920 lst_f1080/$l.json >> log/f_$l.txt 2>&1; done
 echo "$(date -u +%H:%M) $l $(ls f1080/$l | grep -c jpg)/$n" | tee -a log/avancef.txt; done <<'L'
11_vuelo 4
02_noruega 4
04_lija 4
08_sogne_corte 4
09_sogne_corte 4
10_sogne_corte 4
13_colgados 4
17_harina 4
20_skagefla 4
21_skagefla 4
24_aknes 4
27_sensores 4
29_cierre 4
25_ola 4
26_tafjord 4
07_sogne_mapa 4
03_hielo 4
05_hielo 4
L
echo TODO
