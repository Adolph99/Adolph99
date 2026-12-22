import React from 'react';
import {Easing} from 'remotion';
import {Backdrop} from '../components/Backdrop';
import {Figure, FigProps, chestOf} from '../components/Figure';
import {ThreadPath} from '../components/Thread';
import {C, GROUND, H, W, lerp, ramp, rnd, useT} from '../theme';
import {Cajita, coilPoint} from './_Cajita';

const MX = 540, MY = 540, R = 330, BX = 540, BY = 1180, BS = 0.85;

export const S13: React.FC = () => {
  const t = useT();
  const full = ramp(t, 80.6, 81.8);
  const half = ramp(t, 83.1, 85.4);
  const end = ramp(t, 85.9, 86.8);
  const fig: FigProps = {x: lerp(300, 190, end), y: GROUND + 8, scale: 0.8 * (1 + 0.008 * Math.sin(t * 2)), kind: 'a', bow: -0.45};
  const ma: FigProps = {x: 430, y: 650, scale: 0.6, kind: 'a', fill: '#4a2440', rim: '#a94f5f'};
  const mb: FigProps = {x: 650, y: 650, scale: 0.58, kind: 'b', flip: true, fill: '#4a2440', rim: '#a94f5f'};
  const chest = chestOf(fig);

  // hilo: del pecho a la luna y, al final, enrollado en la caja
  const n = 150; const pts: string[] = [];
  const P0 = chest, P2 = chestOf(ma), P1 = [450, 690];
  for (let i = 0; i <= n; i++) {
    const k = i / n, u = 1 - k;
    const sway = Math.sin(k * Math.PI) * Math.sin(t * 1.4 + k * 3) * 14;
    const x0 = u * u * P0[0] + 2 * u * k * P1[0] + k * k * P2[0] + sway;
    const y0 = u * u * P0[1] + 2 * u * k * P1[1] + k * k * P2[1];
    const f = ramp(t, 85.9 + (1 - k) * 0.35, 86.85 + (1 - k) * 0.4, v => v);
    const [cx, cy] = coilPoint(i, n);
    const x = lerp(x0, BX + cx * BS, Easing.inOut(Easing.quad)(f)) + Math.sin(k * 13 + t * 5) * 50 * Math.sin(f * Math.PI);
    const y = lerp(y0, BY + cy * BS, Easing.in(Easing.quad)(f));
    pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
  }
  const d = 'M' + pts.join('L');
  const open = 1 - ramp(t, 87.25, 87.85, Easing.in(Easing.quad));
  const glow = 0.3 + 0.55 * ramp(t, 87.7, 88.1) + 0.06 * Math.sin(t * 5);
  const box = ramp(t, 85.5, 86.2);
  const cam = 1 + 0.05 * ramp(t, 76.6, 86, n2 => n2) - 0.05 * end;
  const moonDim = 1 - 0.55 * end;
  const thread = <ThreadPath d={d} width={6.5} opacity={1 - ramp(t, 87.6, 87.8)} />;
  return (
    <>
      <Backdrop mood="night" glowY={MY} glow={(0.8 + 0.3 * full - 0.45 * half)} />
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0}}>
        <defs>
          <radialGradient id="S13moon" cx="0.38" cy="0.36" r="0.7"><stop offset="0" stopColor="#fffaec" /><stop offset="0.6" stopColor="#f2ddba" /><stop offset="1" stopColor="#c9a58c" /></radialGradient>
          <radialGradient id="S13halo"><stop offset="0.5" stopColor={C.glow} stopOpacity="0.5" /><stop offset="0.72" stopColor={C.ember} stopOpacity="0.14" /><stop offset="1" stopColor={C.ember} stopOpacity="0" /></radialGradient>
          <radialGradient id="S13knot"><stop offset="0" stopColor={C.thread} stopOpacity="0.9" /><stop offset="1" stopColor={C.thread} stopOpacity="0" /></radialGradient>
          <clipPath id="S13clip"><circle cx={MX} cy={MY} r={R + 1} /></clipPath>
          <linearGradient id="S13edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#14122a" stopOpacity="0" /><stop offset="1" stopColor="#14122a" stopOpacity="0.97" /></linearGradient>
        </defs>
        <g transform={`translate(540 800) scale(${cam}) translate(-540 -800)`}>
          <g opacity={moonDim}>
            <circle cx={MX - 90 * half} cy={MY} r={R * (1.62 + 0.16 * full - 0.2 * half + 0.02 * Math.sin(t * 1.8))} fill="url(#S13halo)" opacity={1 - 0.35 * half} />
            <circle cx={MX} cy={MY} r={R} fill="url(#S13moon)" />
            <g clipPath="url(#S13clip)">
              {Array.from({length: 16}, (_, i) => {
                const an = rnd(i, 40) * 6.28, rr = Math.sqrt(rnd(i, 41)) * R * 0.9, r = 12 + rnd(i, 42) ** 2 * 58;
                return <ellipse key={i} cx={MX + Math.cos(an) * rr} cy={MY + Math.sin(an) * rr} rx={r} ry={r * 0.82} fill="#a8816f" opacity={0.2} />;
              })}
              {full > 0 && (
                <g opacity={full * 0.92}>
                  <path d={`M240 648 Q540 ${628} 840 648 L840 900 L240 900 Z`} fill="#8a5a68" opacity={0.5} />
                  <Figure {...ma} />
                  <Figure {...mb} />
                  <ThreadPath d={`M${chestOf(ma)} Q540 ${chestOf(ma)[1] + 90} ${chestOf(mb)}`} width={4.5} />
                </g>
              )}
              {/* la sombra cubre exactamente media luna */}
              {half > 0 && (
                <g>
                  <rect x={lerp(MX + R, MX, half)} y={MY - R - 5} width={R * 2} height={R * 2 + 10} fill="#14122a" opacity={0.97} />
                  <rect x={lerp(MX + R, MX, half) - 60} y={MY - R - 5} width={60.5} height={R * 2 + 10} fill="url(#S13edge)" />
                </g>
              )}
            </g>
            <circle cx={MX} cy={MY} r={R} fill="none" stroke="#8b7fc0" strokeWidth={3} opacity={0.4 * half} />
          </g>
          {/* loma */}
          <path d={`M-60 ${GROUND + 10} Q180 ${GROUND - 46} 340 ${GROUND + 2} Q600 ${GROUND + 44} 1140 ${GROUND - 6} L1140 1300 L-60 1300 Z`} fill="#0d0a19" />
          <path d={`M-60 ${GROUND + 10} Q180 ${GROUND - 46} 340 ${GROUND + 2}`} stroke={C.glow} strokeWidth={3} fill="none" opacity={0.4} />
          <g opacity={1 - 0.75 * end}><Figure {...fig} /></g>
          <g opacity={box}>
            <Cajita x={BX} y={BY} scale={BS} open={open} glow={glow * box}>
              <g transform={`scale(${1 / BS}) translate(${-BX} ${-BY})`}>{t >= 86.3 && thread}</g>
            </Cajita>
          </g>
          {t < 86.3 && thread}
          {t < 86.1 && <circle cx={chestOf(ma)[0]} cy={chestOf(ma)[1]} r={46 + 5 * Math.sin(t * 4)} fill="url(#S13knot)" opacity={1 - ramp(t, 85.9, 86.1)} />}
        </g>
      </svg>
    </>
  );
};
