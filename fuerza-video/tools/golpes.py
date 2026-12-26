"""Distancia de cada corte e impacto al golpe más cercano de la pista ya montada. python3 tools/golpes.py audio/musica.wav"""
import sys, numpy as np, soundfile as sf
x, sr = sf.read(sys.argv[1]); m = x.mean(1); H = 110; n = 1024; B = 60/122.45; C = 4*B; S = lambda k: 1.122+k*C; D = S(6)+5*B; P = D+11*B; Q = P+24*B; Z = Q+37*B
F = np.array([np.log1p(60*np.abs(np.fft.rfft(m[i:i+n]*np.hanning(n)))) for i in range(0, len(m)-n, H)]); o = np.maximum(0, F[3:]-F[:-3]).mean(1); tt = (np.arange(len(o))*H+n*.62)/sr
ev = {'mesa': S(1), 'cinta': S(2), 'flexiones': S(3), 'saco': S(4), 'ROMPE': D, 'dominadas': D+2*B, 'saco2': D+3*B, 'neumatico cae': D+6*B, 'comba': D+7*B, 'manoplas': D+9*B, 'hacha1': P, 'hacha2': P+2*B, 'sprint': P+4*B, 'cuerdas': P+6*B, 'una mano': P+9*B, 'hombros': P+12*B, 'recuerdos': P+16*B, 'barra': P+20*B, 'BARRA ARRIBA': Q, 'llega': Q+6*B, 'manos': Q+12*B, 'final': Q+24*B, 'ULTIMO': Z}
med = np.median(o)
for k, t in ev.items():
    i = np.where(abs(tt-t) < .12)[0]; j = i[np.argmax(o[i])]; print(f'{k:14s} {t:6.2f}  golpe a {1000*(tt[j]-t):+4.0f} ms  fuerza x{o[j]/med:.1f}')
