cd /tmp/claude-0/s/839712052441/scratchpad; export SPP=2 REB=2
for e in vuelo hielo lija sogne_mapa sogne_corte colgados harina skagefla aknes ola tafjord sensores dalsnibba cierre noruega; do
 for k in 1 2 3; do python3 -u escenas.py $e 0 1 8 432 > log/$e.txt 2>&1 && break; done; echo "$e $(ls f/$e | wc -l) $(date +%T)" >> log/avance.txt
done
