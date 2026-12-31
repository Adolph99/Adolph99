#!/bin/bash
# comprueba.sh video.mp4 hoja.png: saltos bruscos de imagen, niveles de sonido por zonas y hoja de fotogramas
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,duration -of csv=p=0 "$1"
python3 - "$1" <<'E'
import subprocess,numpy as np,sys
b=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-vf","scale=68:120,format=gray","-f","rawvideo","-"],capture_output=True).stdout; a=np.frombuffer(b,np.uint8).reshape(-1,120,68).astype(float); a=np.concatenate([a[:,:20],a[:,88:]],1); d=np.abs(np.diff(a,axis=0)).mean((1,2)); m=np.array([np.median(d[max(0,i-6):i+7]) for i in range(len(d))]); k=np.where((d>.35)&(d>3*m+.12))[0]
print(len(a),"cuadros; saltos bruscos en s:",[(round(float((i+1)/30),2),round(float(d[i]),2)) for i in k])
E
for r in "3 12" "102.6 1.6" "104.6 0.6" "115 10" "138 2"; do set -- "$1" "$2" $r; echo "$3 +$4 s: $(ffmpeg -hide_banner -ss $3 -t $4 -i "$1" -af volumedetect -vn -f null - 2>&1 | grep -oE '(mean|max)_volume.*' | tr '\n' ' ')"; done
ffmpeg -loglevel error -y -i "$1" -vf "fps=1/3.5,scale=180:-1,tile=14x3" -frames:v 1 "$2"
