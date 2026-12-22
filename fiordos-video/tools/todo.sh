cd /tmp/claude-0/s/839712052441/scratchpad; export REB=2
r(){ for k in 1 2 3; do SPP=$2 python3 -u escenas.py $1 0 1 $4 $3 > log/$1.txt 2>&1 && break; done; echo "$1 $(ls f/$1 | wc -l) $(date +%T)" >> log/avance.txt; }
r vuelo 3 540 3.685  # 51 fotogramas
r lija 4 540 5.377  # 86 fotogramas
r sogne_corte 4 540 7.000  # 336 fotogramas
r hielo 2 432 6.500  # 220 fotogramas
r colgados 4 540 8.359  # 167 fotogramas
r harina 4 540 5.543  # 83 fotogramas
r sogne_mapa 3 540 6.141  # 80 fotogramas
r aknes 3 540 5.292  # 95 fotogramas
r ola 2 432 8.647  # 121 fotogramas
r skagefla 3 540 08.500  # 226 fotogramas
r tafjord 2 432 8.352  # 108 fotogramas
r cierre 3 540 5.641  # 73 fotogramas
r dalsnibba 3 540 3.140  # 31 fotogramas
r sensores 3 540 8.349  # 100 fotogramas
r noruega 3 540 4.680  # 42 fotogramas
