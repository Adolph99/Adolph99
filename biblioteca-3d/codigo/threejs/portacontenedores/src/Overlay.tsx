import React from 'react';
import {CAPTIONS, cue, span} from './timing';
import {clamp, easeOut, ramp, useT} from './engine';
// Zona segura vertical: x 86–918, y 346–1344. Todo el texto cae dentro.
const CX = 502, sombra = '0 3px 8px rgba(0,8,18,.8), 0 0 34px rgba(0,8,18,.65)', letra = {fontFamily: 'Rotulo', fontWeight: 600} as const;
const Subs: React.FC = () => {
  const t = useT(); let i = -1; CAPTIONS.forEach((c, k) => {if (t >= c.a - 0.06) i = k;}); if (i < 0) return null;
  const c = CAPTIONS[i], end = Math.min(c.b + 0.35, (CAPTIONS[i + 1]?.a ?? 1e9) - 0.06); if (t > end + 0.08) return null; const p = ramp(t, c.a - 0.06, c.a + 0.08, easeOut);
  return <div style={{position: 'absolute', left: 86, width: 832, top: 1234, height: 96, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: p * (1 - ramp(t, end, end + 0.08))}}><div style={{...letra, fontSize: 70, lineHeight: 1.05, color: '#fff', textAlign: 'center', textShadow: sombra, whiteSpace: 'nowrap'}}>{c.w.map((x) => x.w).join(' ')}</div></div>;
};
/** Nota pequeña y honesta donde el dibujo es un esquema o está exagerado. */
const Nota: React.FC<{a: number; b: number; text: string}> = ({a, b, text}) => {const t = useT(); if (t < a || t > b) return null; return <div style={{position: 'absolute', left: 86, width: 832, top: 1176, textAlign: 'center', ...letra, fontSize: 36, letterSpacing: '0.02em', color: '#dfe9f0', opacity: 0.8 * clamp(ramp(t, a, a + 0.35) - ramp(t, b - 0.3, b)), textShadow: sombra}}>{text}</div>;};
/** Oscurece con suavidad lo que pasa por detrás del subtítulo (las líneas de la plomada). */
const Velo: React.FC<{a: number; b: number}> = ({a, b}) => {const t = useT(); if (t < a || t > b) return null; return <div style={{position: 'absolute', left: 0, width: 1004, top: 1120, height: 290, opacity: clamp(ramp(t, a, a + 0.5) - ramp(t, b - 0.5, b)), background: 'radial-gradient(closest-side, rgba(3,10,24,.86) 0%, rgba(3,10,24,.80) 45%, rgba(3,10,24,.38) 75%, rgba(3,10,24,0) 100%)'}} />;};
/** Virus de la gripe: esfera de 100 nm con sus espículas. */
const Virus: React.FC<{x: number; y: number; r: number}> = ({x, y, r}) => <g transform={`translate(${x} ${y})`}>
  {Array.from({length: 26}, (_, i) => {const a = (i / 26) * 360; return <g key={i} transform={`rotate(${a})`}><line x1={0} y1={-r * 0.86} x2={0} y2={-r * 1.0} stroke="#c9573f" strokeWidth={r * 0.05} /><ellipse cx={0} cy={-r * 1.03} rx={r * 0.065} ry={r * 0.05} fill={i % 4 ? '#e8785a' : '#f0b45a'} /></g>;})}
  <circle r={r * 0.87} fill="url(#vir)" />{Array.from({length: 34}, (_, i) => {const g = i * 2.39996, q = Math.sqrt((i + 0.5) / 34) * 0.8; return <circle key={i} cx={Math.cos(g) * q * r} cy={Math.sin(g) * q * r} r={r * 0.062 * (1.1 - q * 0.45)} fill={i % 4 ? '#ef8d6d' : '#f5c173'} opacity={0.92} />;})}<circle r={r * 0.87} fill="url(#luzv)" />
</g>;
/** Lupa con el tamaño real de las cosas: lo que se curva el agua (o la bajada en la pelota) junto a algo conocido, a la misma escala. */
const Lupa: React.FC<{a: number; b: number; cual: 'virus' | 'pelo'; muestra: number}> = ({a, b, cual, muestra}) => {
  const t = useT(); if (t < a || t > b) return null; const k = ramp(t, a, a + 0.5, easeOut), o = 1 - ramp(t, b - 0.35, b), R = 238, cy = 580, m = ramp(t, muestra - 0.15, muestra + 0.45, easeOut);
  const base = 86, h = cual === 'virus' ? 40 : 24 /* 20 nm a 2 px/nm · 8,3 µm a 2,9 px/µm */, r = 100 /* 100 nm · 70 µm */, s = cual === 'virus' ? -1 : 1;
  const sup = `M -300 ${base} Q 0 ${base + 2 * s * h} 300 ${base}`, sR = (h * (1 - (R / 300) ** 2)); void sR;
  return <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, opacity: o}}>
    <defs><clipPath id="len"><circle r={R} /></clipPath><radialGradient id="fon" cx="50%" cy="35%" r="75%"><stop offset="0" stopColor="#17466b" /><stop offset="1" stopColor="#061525" /></radialGradient><linearGradient id="agu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3fb0d6" /><stop offset="1" stopColor="#0b3d66" /></linearGradient><radialGradient id="vir" cx="38%" cy="32%" r="75%"><stop offset="0" stopColor="#d96a50" /><stop offset="1" stopColor="#5a1f22" /></radialGradient><radialGradient id="luzv" cx="34%" cy="28%" r="80%"><stop offset="0" stopColor="#fff" stopOpacity=".34" /><stop offset=".45" stopColor="#fff" stopOpacity="0" /><stop offset="1" stopColor="#000" stopOpacity=".5" /></radialGradient><linearGradient id="pel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3a2518" /><stop offset=".35" stopColor="#8a5c3a" /><stop offset=".6" stopColor="#5f3c26" /><stop offset="1" stopColor="#21140d" /></linearGradient></defs>
    <g transform={`translate(${CX} ${cy}) scale(${0.22 + 0.68 * k})`} opacity={k}><g clipPath="url(#len)"><rect x={-R} y={-R} width={2 * R} height={2 * R} fill="url(#fon)" />
      <path d={`${sup} L 300 300 L -300 300 Z`} fill="url(#agu)" /><path d={sup} fill="none" stroke="#a9efff" strokeWidth={5} /><line x1={-300} x2={300} y1={base} y2={base} stroke="#fff" strokeWidth={3} strokeDasharray="13 10" opacity={0.95} />
      <g opacity={m} transform={`translate(0 ${-26 * (1 - m)})`}>{cual === 'virus' ? <Virus x={-92} y={base - 128} r={r} /> : <g transform={`translate(0 ${base - 122})`}><rect x={-300} y={-r} width={600} height={2 * r} fill="url(#pel)" />{Array.from({length: 13}, (_, i) => <path key={i} d={`M ${-300 + i * 48} ${-r} q 26 ${r * 0.5} 4 ${r} q -18 ${r * 0.5} 6 ${r}`} fill="none" stroke="#1d110a" strokeWidth={4} opacity={0.5} />)}</g>}</g>
    </g><circle r={R} fill="none" stroke="#eaf6fc" strokeWidth={7} />
      <g style={{...letra, fontSize: 46}} fill="#fff" textAnchor="middle">{cual === 'virus' ? <><text x={92} y={base - 116} opacity={m} style={{textShadow: sombra}}>virus</text><text x={0} y={base + 82} fill="#d9f7ff">curva del agua</text></> : <><text x={0} y={base - 106} opacity={m} style={{textShadow: sombra}}>cabello</text><text x={0} y={base + 92} fill="#d9f7ff">la bajada</text></>}</g>
    </g></svg>;
};
export const Overlay: React.FC = () => {const c = cue; return <>
  <Lupa a={c('S03', 'curva') + 0.3} b={c('S04', 'imagina') + 0.25} cual="virus" muestra={c('S03', 'virus')} /><Lupa a={c('S07', 'más') - 0.45} b={span('S08')[0] + 0.45} cual="pelo" muestra={c('S07', 'cabello')} />
  <Velo a={c('S05', 'partes') - 0.5} b={span('S06')[0] + 0.5} />
  <Subs />
  <Nota a={c('S00', 'arriba')} b={c('S01', 'explica')} text="esquema, no a escala" /><Nota a={c('S04', 'kilómetros') - 0.2} b={span('S05')[0] + 0.3} text="curva exagerada" /><Nota a={c('S05', 'torres')} b={c('S05', 'planeta')} text="esquema, no a escala" /><Nota a={c('S06', 'masa')} b={c('S07', 'hoyo') + 0.2} text="alturas exageradas" /><Nota a={c('S07', 'dos') + 0.2} b={c('S07', 'si')} text="alturas exageradas" /><Nota a={c('S08', 'ninguno') - 0.6} b={span('S08b')[0] + 0.2} text="alturas exageradas" /><Nota a={c('S08b', 'cruza')} b={c('S08b', 'pero')} text="esquema, no a escala" /><Nota a={c('S09', 'encima') + 0.5} b={c('S09', 'con', 2)} text="alturas exageradas" />
</>;};
