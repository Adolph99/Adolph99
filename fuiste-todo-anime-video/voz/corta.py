"""Coloca cada frase de voz/ella.wav y voz/el.wav en su segundo → public/voz_ella.wav, public/voz_el.wav y src/voz.js (boca y entrada de cada palabra)."""
import subprocess, numpy as np, soundfile as sf
SR, DUR = 48000, 2198/30
# quién, desde, hasta (en la toma), segundo del vídeo, inicio de cada palabra en la toma
T = [('ella', 0, 1.20, .10, (.15, .32, .45)), ('ella', 2.28, 2.98, 27.15, (2.33, 2.5)), ('ella', 4.2, 6.6, 33.88, (4.4, 4.72, 4.9, 5.6, 6.45)),
     ('el', 0, 1.36, 52.27, (.02, .4, .96)), ('el', 2.80, 5.11, 54.32, (2.88, 3.05, 3.28, 4.1, 4.74, 4.9))]
pista = {q: np.zeros(int(SR*DUR)) for q in ('ella', 'el')}; toma = {q: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'voz/{q}.wav', '-af', 'highpass=f=75,acompressor=threshold=-24dB:ratio=3:attack=4:release=120', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float) for q in pista}
for q, a, b, c, _ in T:
    x = toma[q][int(a*SR):int(b*SR)].copy(); k = int(.008*SR); r = np.linspace(0, 1, k); x[:k] *= r; x[-k:] *= r[::-1]; i = int(c*SR); pista[q][i:i+len(x)] += x/np.sqrt((x[np.abs(x) > .02]**2).mean())*.13
for q in pista: sf.write(f'public/voz_{q}.wav', pista[q], SR)
e = np.array([np.sqrt((pista['ella'][max(0, int((f-.3)/30*SR)):int((f+1.3)/30*SR)]**2).mean()) for f in range(int(DUR*30))]); e = np.clip((e-.012)/.16, 0, 1)
pal = [[round(c+w-a, 2) for w in W] for _, a, _, c, W in T]
open('src/voz.js', 'w').write(f"// Generado por voz/corta.py: cuánto abre ella la boca en cada fotograma que habla, y en qué segundo entra cada palabra.\nconst B = {{{', '.join(f'{i}: {v:.2f}' for i, v in enumerate(e) if v > .02)}}};\nexport const boca = t => B[Math.round(t * 30)] ?? 0;\nexport const PALABRAS = {pal};\n")
for (q, a, b, c, _), p in zip(T, pal): print(q, c, round(c+b-a, 2), p)
