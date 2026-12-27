#!/bin/bash
# tools/une.sh carpeta canción salida.mp4 [crf]: une los planos y pone el tramo de la canción
d=$1; a=$2; o=$3; : > "$d/lista.txt"; for i in rio boca ojo caida caida2 proa proa2 calle pisada cara rayo meteoro toque alza mirada pulso prado cosmos halo tinta{0..7} vuelta; do echo "file '$i.mp4'" >> "$d/lista.txt"; done
D=$(python3 -c "print(59*60/91.9)")
ffmpeg -v error -y -f concat -safe 0 -i "$d/lista.txt" -ss 15.657 -t "$D" -i "$a" -map 0:v -map 1:a -c:v libx264 -preset slow -crf "${4:-24}" -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af "afade=t=in:d=0.03,afade=t=out:st=$(python3 -c "print(59*60/91.9-.18)"):d=0.18" -c:a aac -b:a 192k -movflags +faststart -shortest "$o"; ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$o"
