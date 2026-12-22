import React from 'react';
import {Backdrop} from '../components/Backdrop';
import {ThreadPath} from '../components/Thread';
import {C, H, SERIF, W, back, lerp, out, ramp, rnd, useT} from '../theme';
import {BUST, FACE, Sparkle} from './_ag2Common';

const S = 5.8, OX = 244, OY = 318;
/** Ovillo: un solo trazo que empieza como garabato y termina formando un corazón enredado. */
const YARN = (() => {
  const n = 760, loops = 8; let d = '';
  for (let i = 0; i <= n; i++) {
    const u = i / n, a = u * Math.PI * 2 * loops - Math.PI;
    const m = Math.min(1, Math.max(0, (u - 0.18) / 0.42)), k = m * m * (3 - 2 * m);
    const hx = 16 * Math.sin(a) ** 3, hy = -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) - 2.5;
    const r = 4 + 22 * Math.min(1, u * 3) + 5 * Math.sin(u * 61);
    const bx = Math.cos(a * 1.31) * r * 0.62 + Math.sin(a * 0.47) * 4, by = Math.sin(a * 1.31) * r * 0.55 + Math.cos(a * 0.71) * 5;
    const s = 1 - 0.3 * (0.5 - 0.5 * Math.cos(u * Math.PI * 2 * 3.3)) * (u < 0.86 ? 1 : 0);
    const x = lerp(bx * 6, hx * 11.6 * s, k) + Math.sin(u * 173) * 9 + Math.sin(u * 419) * 4;
    const y = lerp(by * 6, hy * 11.6 * s, k) + Math.cos(u * 149) * 9 + Math.sin(u * 337) * 4;
    d += (i ? 'L' : 'M') + (514 + x).toFixed(1) + ' ' + (590 + y).toFixed(1);
  }
  return d;
})();

export const S03: React.FC = () => {
  const t = useT();
  const hit = ramp(t, 13.08, 13.3, out);
  const draw = ramp(t, 10.15, 12.6, (x) => x);
  const beat = 1 + 0.03 * Math.max(0, Math.sin((t - 12.5) * 7)) ** 4 * (t > 12.4 ? 1 : 0);
  const cam = 1 + 0.05 * ramp(t, 9.9, 15.1, (x) => x);
  const slam = ramp(t, 13.1, 13.45, back);
  const strike = ramp(t, 13.6, 14.2);
  return (
    <>
      <Backdrop mood="void" glowX={560} glowY={640} glow={0.9 + 0.1 * Math.sin(t * 2)} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs>
          <radialGradient id="S03halo"><stop offset="0" stopColor={C.ember} stopOpacity="0.55" /><stop offset="0.55" stopColor={C.rose} stopOpacity="0.25" /><stop offset="1" stopColor={C.rose} stopOpacity="0" /></radialGradient>
          <linearGradient id="S03fill" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="172"><stop offset="0" stopColor="#0b0914" /><stop offset="0.72" stopColor="#0e0b18" /><stop offset="1" stopColor="#0e0b18" stopOpacity="0" /></linearGradient>
          <linearGradient id="S03rim" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="165"><stop offset="0" stopColor={C.glow} stopOpacity="0.7" /><stop offset="0.4" stopColor={C.glow} /><stop offset="0.75" stopColor={C.ember} stopOpacity="0.85" /><stop offset="1" stopColor={C.ember} stopOpacity="0" /></linearGradient>
          <radialGradient id="S03heart"><stop offset="0" stopColor={C.thread} stopOpacity="0.45" /><stop offset="1" stopColor={C.thread} stopOpacity="0" /></radialGradient>
        </defs>
        <g transform={`translate(540 720) scale(${cam}) translate(-540 -720)`}>
          <g opacity={lerp(1, 0.22, hit)}>
            <ellipse cx={640} cy={720} rx={540} ry={620} fill="url(#S03halo)" />
            <g transform={`translate(${OX} ${OY}) scale(${S})`}>
              <path d={BUST} fill="url(#S03fill)" />
              <path d={FACE} fill="none" stroke="url(#S03rim)" strokeWidth={4.6} opacity={0.16} strokeLinecap="round" />
              <path d={FACE} fill="none" stroke="url(#S03rim)" strokeWidth={1.25} strokeLinecap="round" strokeLinejoin="round" />
              <path d="M50 0 C29 0 12 9 3.5 27 C-3 39 -2.5 55 4.5 69 C9 79 18.5 84 19.5 93 C20.5 112 20 130 14 139 C4 150 -14 160 -18 178" fill="none" stroke="#9a78b8" strokeWidth={0.8} opacity={0.6} />
              {/* párpado cerrado y ceja */}
              <path d="M77 53.5 Q82 57 87.5 54" fill="none" stroke={C.glow} strokeWidth={0.8} opacity={0.5} strokeLinecap="round" />
              <path d="M76 47 Q83 43.5 90 46" fill="none" stroke={C.glow} strokeWidth={0.7} opacity={0.3} strokeLinecap="round" />
            </g>
            <circle cx={514} cy={590} r={260} fill="url(#S03heart)" opacity={ramp(t, 11.2, 12.6)} />
            <g transform={`translate(514 590) scale(${beat}) translate(-514 -590)`}>
              <ThreadPath d={YARN} draw={draw} width={3.6} />
            </g>
            <ThreadPath d={`M514 778 C500 850 430 870 452 960 C470 1040 560 1050 ${540 + Math.sin(t * 1.4) * 12} 1260`} draw={ramp(t, 12.1, 12.9)} width={4.5} />
          </g>
        </g>
          {t >= 13.08 && (
            <g transform={`translate(540 740) scale(${lerp(1.35, 1, slam)}) translate(-540 -740)`} opacity={ramp(t, 13.08, 13.22)}>
              {[['Amor', 700], ['prohibido', 900]].map(([w, y]) => (
                <text key={w} x={540} y={y} textAnchor="middle" fontFamily={SERIF} fontSize={182} fontWeight={640} fill={C.bone} style={{fontVariationSettings: '"wght" 640'}}>{w}</text>
              ))}
              <ThreadPath d="M90 866 C240 852 390 864 540 854 C700 844 850 854 990 840" draw={strike} width={7} />
            </g>
          )}
        {Array.from({length: 24}, (_, i) => (
          <circle key={i} cx={80 + rnd(i, 1) * 920} cy={220 + ((rnd(i, 2) * 1000 - t * (8 + rnd(i) * 16)) % 1000 + 1000) % 1000} r={1.5 + rnd(i, 3) * 2.5} fill={C.glow} opacity={0.15 + 0.2 * Math.sin(t * 2 + i) ** 2} />
        ))}
        {t > 13.1 && t < 14.1 && Array.from({length: 14}, (_, i) => {
          const k = ramp(t, 13.1, 14.0, out), a = rnd(i, 5) * Math.PI * 2, r = 240 + k * (200 + rnd(i, 6) * 160);
          return <Sparkle key={i} x={540 + Math.cos(a) * r} y={760 + Math.sin(a) * r * 0.75} r={8 + rnd(i, 7) * 14} fill={C.glow} opacity={(1 - k) * 0.9} />;
        })}
      </svg>
    </>
  );
};
