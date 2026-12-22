cd /tmp/claude-0/s/839712052441/scratchpad; export REB=2
while pgrep -f "bash .*scratchpad/resto.sh" >/dev/null; do sleep 5; done
r(){ grep -q "^$1 " log/avance.txt && return; for k in 1 2 3; do if SPP=$2 python3 -u escenas.py $1 0 1 $4 $3 > log/$1.txt 2>&1; then echo "$1 $(ls f/$1 | wc -l) $(date +%T)" >> log/avance.txt; return; fi; done; echo "FALLO $1"; }
eval "$(grep '^r [a-z]' todo.sh)"
python3 montaje.py; python3 audio.py; echo LISTO2
