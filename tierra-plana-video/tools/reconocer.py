import os,json,wave,numpy as np
os.environ['HF_HUB_DISABLE_XET']='1'
from faster_whisper import WhisperModel
a=np.frombuffer(wave.open(os.environ['W']).readframes(-1),np.int16).astype('float32')/32768
m=WhisperModel('small',compute_type='int8',cpu_threads=3)
o=[]
for s in m.transcribe(a,language='es',word_timestamps=True,beam_size=5)[0]:
    for w in s.words: o.append([w.word.strip(),round(w.start,2),round(w.end,2),round(w.probability,2)])
json.dump(o,open(os.environ['O'],'w'),ensure_ascii=False); print(' '.join(f'{w[0]}@{w[1]}' for w in o))
