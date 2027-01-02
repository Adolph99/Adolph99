# Voz provisional (Kokoro, Apache-2.0): una toma por frase, sin silencios → voz_prov.wav + duraciones
import soundfile as sf, numpy as np, json
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
L=[("n","Mi abuelo aprendió a escribir, a los setenta y ocho años."),("n","Por mi culpa."),("n","Cuando me fui del país, me llamaba todos los domingos."),("n","Y yo siempre le decía lo mismo:"),("n","Abuelo, estoy ocupado. Luego te llamo."),("n","Nunca lo llamé."),("n","Un domingo, el teléfono dejó de sonar."),("n","Cuando volví, su silla estaba vacía."),("n","La vecina me entregó una libreta de escuela."),("n","En la primera página, solo estaba mi nombre."),("n","Torcido."),("n","Repetido cien veces."),("n","En la siguiente, ya había palabras."),("n","Después, frases."),("n","Y en la última, una carta."),("a","Mijo, ya no te llamo, para no molestarte."),("a","Por eso aprendí a escribir."),("a","Una carta la puedes leer, cuando tengas tiempo."),("n","Hoy tengo todo el tiempo del mundo, abuelo."),("n","Y no sé a dónde mandarte la respuesta.")]
out=[];t=0;R=[]
for q,s in L:
    a,sr=k.create(s,voice='em_alex' if q=='n' else 'em_santa',speed=.88 if q=='n' else .80,lang='es-419')
    e=np.abs(a); i=np.where(e>.012)[0]; a=a[max(0,i[0]-int(.03*sr)):i[-1]+int(.09*sr)]
    a=a/np.sqrt((a**2).mean())*.09
    out+=[a,np.zeros(int(.3*sr))]; R.append((round(t,3),round(t+len(a)/sr,3),s)); t+=len(a)/sr+.3
    print('%.2f'%(len(a)/sr),s)
sf.write('voz_prov.wav',np.concatenate(out),sr); json.dump(R,open('voz.json','w'),ensure_ascii=False); print('habla',sum(b-a for a,b,_ in R))
