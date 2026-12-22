import React from 'react';
import {C, lerp} from '../theme';

/** Cajita de madera y latón (dentro de un <svg>). x,y = centro de la base en el suelo; ancho ≈ 420·scale.
 *  open 1 = tapa levantada, 0 = cerrada. glow 0..1 = resplandor cálido (rendija al cerrarse).
 *  children: se pintan DENTRO de la caja (coordenadas locales: boca entre y=-170 y y=-110), detrás de la pared frontal. */
export const Cajita: React.FC<{x: number; y: number; scale?: number; open?: number; glow?: number; children?: React.ReactNode}> = ({x, y, scale = 1, open = 1, glow = 0, children}) => {
  const id = 'caj' + React.useId().replace(/:/g, '');
  const th = open * 105 * Math.PI / 180;
  const ly = -170 + 60 * Math.cos(th) - 182 * Math.sin(th); // borde libre de la tapa
  const lw = 193 + 19 * Math.cos(th);
  const inside = ly < -170;
  const lip = 26 * Math.max(0, Math.cos(th));
  const lid = `M-193 -170 L193 -170 L${lw} ${ly} L${-lw} ${ly} Z`;
  const shut = Math.max(0, 1 - open * 5);
  const lidEl = (
    <g>
      <path d={lid} fill={`url(#${id}${inside ? 'v' : 't'})`} stroke="#b98a4e" strokeWidth={7} strokeLinejoin="round" />
      {inside
        ? <path d={`M-170 -182 L170 -182 L${lw - 26} ${ly + 20} L${-lw + 26} ${ly + 20} Z`} fill="none" stroke="#c46a70" strokeWidth={3} opacity={0.5} strokeLinejoin="round" />
        : <g opacity={0.8}>
            <path d={`M-160 ${lerp(-170, ly, 0.2)} L160 ${lerp(-170, ly, 0.2)} L${lw - 36} ${lerp(-170, ly, 0.82)} L${-lw + 36} ${lerp(-170, ly, 0.82)} Z`} fill="none" stroke="#c99b5c" strokeWidth={3} />
            <path d={`M0 ${lerp(-170, ly, 0.33)} L34 ${lerp(-170, ly, 0.52)} L0 ${lerp(-170, ly, 0.71)} L-34 ${lerp(-170, ly, 0.52)} Z`} fill="#c99b5c" />
          </g>}
      {lip > 1 && <rect x={-lw - 3} y={ly - 2} width={lw * 2 + 6} height={lip} rx={6} fill={`url(#${id}f)`} stroke="#c99b5c" strokeWidth={3} />}
    </g>
  );
  return (
    <g transform={`translate(${x} ${y}) scale(${scale})`}>
      <defs>
        <linearGradient id={`${id}f`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#8a4d38" /><stop offset="0.45" stopColor="#5a2c2a" /><stop offset="1" stopColor="#2a1219" /></linearGradient>
        <linearGradient id={`${id}t`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#6e3a30" /><stop offset="1" stopColor="#a05f42" /></linearGradient>
        <linearGradient id={`${id}v`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3a1426" /><stop offset="1" stopColor="#7a2a3c" /></linearGradient>
        <radialGradient id={`${id}g`}><stop offset="0" stopColor={C.glow} stopOpacity="0.85" /><stop offset="0.4" stopColor={C.ember} stopOpacity="0.32" /><stop offset="1" stopColor={C.ember} stopOpacity="0" /></radialGradient>
      </defs>
      <ellipse cx={0} cy={4} rx={290} ry={30} fill="#05030a" opacity={0.6} />
      <ellipse cx={0} cy={-110} rx={430} ry={250} fill={`url(#${id}g)`} opacity={glow * 0.75} />
      {inside && lidEl}
      {/* interior */}
      <path d="M-193 -170 L193 -170 L212 -110 L-212 -110 Z" fill="#1d0a16" stroke="#b98a4e" strokeWidth={6} strokeLinejoin="round" />
      <path d="M-176 -162 L176 -162 L190 -116 L-190 -116 Z" fill="#4a182a" />
      <ellipse cx={0} cy={-135} rx={175} ry={40} fill={`url(#${id}g)`} opacity={(0.35 + glow * 0.6) * open} />
      {children}
      {/* pared frontal */}
      <path d="M-212 -110 L212 -110 L202 -8 Q201 0 190 0 L-190 0 Q-201 0 -202 -8 Z" fill={`url(#${id}f)`} />
      {[-78, -52, -28].map((v, i) => <path key={v} d={`M-196 ${v} C-90 ${v - 9 + i * 3} 40 ${v + 10 - i * 4} 196 ${v - 3}`} stroke="#2a1018" strokeWidth={2.5} fill="none" opacity={0.55} />)}
      <path d="M-212 -110 L212 -110" stroke="#e3b878" strokeWidth={7} strokeLinecap="round" />
      <path d="M-194 -8 L194 -8" stroke="#b98a4e" strokeWidth={9} strokeLinecap="round" />
      {[-1, 1].map(s => <g key={s} transform={`scale(${s} 1)`}>
        <path d="M166 -110 L212 -110 L208 -66 C196 -70 190 -88 166 -92 Z" fill="#c99b5c" />
        <path d="M168 0 L201 0 L205 -40 C194 -36 188 -20 168 -18 Z" fill="#a97c46" />
        <circle cx={198} cy={-98} r={4} fill="#5a3a22" />
      </g>)}
      <path d="M-30 -108 L30 -108 L30 -70 Q0 -44 -30 -70 Z" fill="#d7aa68" stroke="#7a5430" strokeWidth={3} />
      <circle cx={0} cy={-84} r={8} fill="#2a1018" /><path d="M-4 -82 L4 -82 L7 -66 L-7 -66 Z" fill="#2a1018" />
      <path d="M212 -110 L202 -8" stroke={C.glow} strokeWidth={3} opacity={0.6} />
      {!inside && lidEl}
      {shut > 0 && glow > 0 && (
        <g opacity={shut * glow}>
          <ellipse cx={0} cy={ly + lip} rx={300} ry={46} fill={`url(#${id}g)`} />
          <path d={`M-200 ${ly + lip} L200 ${ly + lip}`} stroke={C.glow} strokeWidth={14} opacity={0.35} strokeLinecap="round" />
          <path d={`M-196 ${ly + lip} L196 ${ly + lip}`} stroke="#fff1d6" strokeWidth={5} strokeLinecap="round" />
        </g>
      )}
    </g>
  );
};

/** Punto i de n del hilo enrollado dentro de la caja (coordenadas locales). */
export const coilPoint = (i: number, n: number): [number, number] => {
  const k = i / n; const a = k * Math.PI * 9;
  const r = 0.55 + 0.4 * Math.abs(Math.sin(k * 7.3));
  return [Math.cos(a) * 165 * r + (k - 0.5) * 36, -136 + Math.sin(a) * 25 * r];
};
