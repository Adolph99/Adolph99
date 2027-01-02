#!/bin/sh
# ESC=.5 FPS=30 CRF=23 SS=2 tools/render_todo.sh out/ligera.mp4   |   ESC=1 FPS=60 CRF=18 SS=1.5 tools/render_todo.sh out/final.mp4
cd "$(dirname "$0")/.."; mkdir -p out/t; rm -f out/t/*
for i in 0 1 2 3; do python3 src/render.py tramo out/t/$i.mp4 $i 4 & echo "file '$i.mp4'" >> out/t/l.txt; done; wait
ffmpeg -v error -y -f concat -safe 0 -i out/t/l.txt -i public/mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -movflags +faststart -shortest "$1"
