#!/bin/bash
# tools/prueba.sh interruptor.wav salida.mp4   (ESC=.67 FPS=30)
cd "$(dirname "$0")/.."; export OSC=.3 RAMPA=1.6 ESC=${ESC:-.6666667} FPS=${FPS:-30}; T=$(mktemp -d); N=$((165*FPS/10)); mkdir -p "$(dirname "$2")"
for i in 0 1 2 3 4 5 6 7; do echo $T/$i.mp4 $((N*i/8)) $((N*(i+1)/8)); echo "file '$T/$i.mp4'" >> $T/l; done | xargs -P 4 -L 1 python3 src/prueba_cuba.py tramo
python3 tools/sonido_apagon.py "$1" $T/a.wav && ffmpeg -v error -y -f concat -safe 0 -i $T/l -i $T/a.wav -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart "$2"
