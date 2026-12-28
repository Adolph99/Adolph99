#!/bin/bash
# Mezcla: audio del reel (0–25,6 s) y la canción desde su segundo 20,92, con volúmenes igualados → out/mezcla.wav
cd "$(dirname "$0")/.."; mkdir -p out
ffmpeg -v error -y -i public/musica.m4a -i public/reel.mp4 -filter_complex "[1:a]aresample=48000,volume=4.5dB,atrim=0:25.62,afade=t=out:st=25.05:d=0.55,apad=whole_dur=39.5[a];[0:a]aresample=48000,volume=-2.5dB,atrim=20.92:35,asetpts=PTS-STARTPTS,afade=t=in:d=0.5,afade=t=out:st=13.98:d=0.1,adelay=25420:all=1,apad=whole_dur=39.5[b];[a][b]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97:level=0,atrim=0:39.5[o]" -map "[o]" -ac 2 -c:a pcm_s16le out/mezcla.wav
