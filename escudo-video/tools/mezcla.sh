#!/bin/bash
# Mezcla: audio del reel (0–25,2 s), silencio hasta 27,8 y la canción desde su segundo 21,56, con volúmenes igualados → out/mezcla.wav
cd "$(dirname "$0")/.."; mkdir -p out
ffmpeg -v error -y -i public/musica.m4a -i public/reel.mp4 -filter_complex "[1:a]aresample=48000,volume=4.5dB,atrim=0:25.2,afade=t=out:st=24.92:d=0.28,apad=whole_dur=41.2[a];[0:a]aresample=48000,volume=-2.5dB,atrim=21.56:34.96,asetpts=PTS-STARTPTS,afade=t=in:d=0.5,afade=t=out:st=13.3:d=0.1,adelay=27800:all=1,apad=whole_dur=41.2[b];[a][b]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97:level=0,atrim=0:41.2[o]" -map "[o]" -ac 2 -c:a pcm_s16le out/mezcla.wav
