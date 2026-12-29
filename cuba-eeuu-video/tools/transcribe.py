"""Voz -> datos/whisper.json (palabras con tiempos)."""
import json,os,subprocess
import numpy as np
from faster_whisper import WhisperModel
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',R+'/material/voz.wav','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
s,_=m.transcribe(a,language='es',word_timestamps=True,beam_size=2)
W=[]
for g in s:
    print(f'{g.start:.1f}-{g.end:.1f} {g.text}',flush=True)
    W+=[[w.word.strip(),round(w.start,2),round(w.end,2)] for w in g.words]
os.makedirs(R+'/datos',exist_ok=True); json.dump(W,open(R+'/datos/whisper.json','w'),ensure_ascii=False)
