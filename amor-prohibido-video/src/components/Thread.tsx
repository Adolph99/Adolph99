import React from 'react';
import {C, useT} from '../theme';

type P = [number, number];
/** Hilo rojo entre dos puntos (dentro de un <svg>). sag: comba en px (0 = tenso); buzz: vibración en px; draw 0→1: cuánto se ha dibujado. */
export const Thread: React.FC<{a: P; b: P; sag?: number; buzz?: number; draw?: number; width?: number; opacity?: number}> = ({a, b, sag = 80, buzz = 0, draw = 1, width = 6, opacity = 1}) => {
  const t = useT();
  const n = 40; const pts: string[] = [];
  const sway = Math.sin(t * 1.3) * Math.min(10, sag * 0.12);
  for (let i = 0; i <= n * draw; i++) {
    const k = i / n; const env = 4 * k * (1 - k);
    pts.push(`${(a[0] + (b[0] - a[0]) * k + sway * env).toFixed(1)},${(a[1] + (b[1] - a[1]) * k + sag * env + buzz * env * Math.sin(k * 28 + t * 62)).toFixed(1)}`);
  }
  if (pts.length < 2) return null;
  return <ThreadPath d={'M' + pts.join('L')} width={width} opacity={opacity} />;
};
/** Mismo acabado de hilo para un path cualquiera; draw con pathLength=1. */
export const ThreadPath: React.FC<{d: string; width?: number; opacity?: number; draw?: number}> = ({d, width = 6, opacity = 1, draw = 1}) => {
  const s = {fill: 'none', strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const, pathLength: 1, strokeDasharray: draw < 1 ? `${draw} 2` : undefined};
  return draw <= 0 ? null : (
    <g opacity={opacity}>
      <path d={d} {...s} stroke={C.thread} strokeWidth={width * 4.5} opacity={0.13} />
      <path d={d} {...s} stroke={C.thread} strokeWidth={width * 2.2} opacity={0.2} />
      <path d={d} {...s} stroke={C.thread} strokeWidth={width} />
      <path d={d} {...s} stroke="#ffb3a0" strokeWidth={width * 0.28} opacity={0.7} />
    </g>
  );
};
