import React from 'react';
import {C, GROUND, H, W, rnd, useT} from '../theme';

/** Fondo a sangre. mood: 'dusk' (atardecer, siluetas oscuras) | 'night' (noche con estrellas) | 'void' (interior oscuro con halo).
 *  ground=false quita el suelo. glowX/glowY/glow: halo cálido. */
export const Backdrop: React.FC<{mood?: 'dusk' | 'night' | 'void'; ground?: boolean; glowX?: number; glowY?: number; glow?: number}> = ({mood = 'dusk', ground = mood !== 'void', glowX = W / 2, glowY = mood === 'void' ? 720 : GROUND - 40, glow = 1}) => {
  const t = useT();
  const id = React.useId().replace(/:/g, '');
  const stops = mood === 'dusk'
    ? [[0, C.night1], [0.24, C.night2], [0.42, C.plum], [0.54, C.rose], [0.62, C.ember]]
    : mood === 'night' ? [[0, C.night0], [0.35, C.night1], [0.62, C.night2]] : [[0, '#120f22'], [0.5, '#1c1730'], [1, '#0e0b18']];
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id={`${id}s`} x1="0" y1="0" x2="0" y2="1">{stops.map(([o, c]) => <stop key={o} offset={o} stopColor={c as string} />)}</linearGradient>
        <radialGradient id={`${id}g`}><stop offset="0" stopColor={C.glow} stopOpacity={mood === 'dusk' ? 0.85 : 0.34} /><stop offset="0.45" stopColor={C.ember} stopOpacity={mood === 'dusk' ? 0.3 : 0.12} /><stop offset="1" stopColor={C.ember} stopOpacity="0" /></radialGradient>
        <linearGradient id={`${id}f`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={mood === 'dusk' ? '#2a1a30' : '#171430'} /><stop offset="0.3" stopColor="#100c1c" /><stop offset="1" stopColor="#0a0812" /></linearGradient>
      </defs>
      <rect width={W} height={H} fill={`url(#${id}s)`} />
      {mood !== 'void' && Array.from({length: 70}, (_, i) => (
        <circle key={i} cx={rnd(i) * W} cy={rnd(i, 1) * (mood === 'dusk' ? 480 : 1050)} r={0.8 + rnd(i, 2) * 1.9} fill={C.bone} opacity={(0.2 + rnd(i, 3) * 0.6) * (0.75 + 0.25 * Math.sin(t * (1 + rnd(i, 4) * 2) + i))} />
      ))}
      <ellipse cx={glowX} cy={glowY} rx={760} ry={mood === 'dusk' ? 420 : 620} fill={`url(#${id}g)`} opacity={glow} />
      {ground && <rect y={GROUND} width={W} height={H - GROUND} fill={`url(#${id}f)`} />}
      {ground && Array.from({length: 26}, (_, i) => {
        const k = i / 26; const w = (260 + rnd(i, 7) * 260) * (1 - k * 0.55) * (0.8 + 0.2 * Math.sin(t * 1.1 + i * 1.7));
        return <rect key={i} x={glowX - w / 2 + (rnd(i, 8) - 0.5) * 120} y={GROUND + 6 + k * k * 420} width={w} height={2 + k * 4} rx={2} fill={mood === 'dusk' ? C.ember : '#8b7fc0'} opacity={(1 - k) * (mood === 'dusk' ? 0.34 : 0.16) * glow} />;
      })}
    </svg>
  );
};

/** Viñeta + grano; va una sola vez encima de todo (Video.tsx). */
export const Finish: React.FC = () => {
  const t = useT();
  const k = Math.floor(t * 12);
  return (
    <>
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse 78% 66% at 50% 46%, transparent 55%, rgba(6,4,12,.55) 100%)'}} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: 0.1, mixBlendMode: 'overlay'}}>
        <defs><filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="1" seed="4" /><feColorMatrix type="saturate" values="0" /></filter>
        <pattern id="gp" width="256" height="256" patternUnits="userSpaceOnUse" patternTransform={`translate(${(k * 97) % 256} ${(k * 61) % 256})`}><rect width="256" height="256" filter="url(#grain)" /></pattern></defs>
        <rect width={W} height={H} fill="url(#gp)" />
      </svg>
    </>
  );
};
