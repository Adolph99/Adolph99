import React from 'react';
import {Easing, interpolate} from 'remotion';
import {Backdrop} from '../components/Backdrop';
import {Figure, FigProps, chestOf} from '../components/Figure';
import {Thread} from '../components/Thread';
import {C, GROUND, H, W, lerp, ramp, useT} from '../theme';

/** Media vuelta: la figura se estrecha y reaparece mirando al otro lado. */
const Turner: React.FC<{f: FigProps; at: number[]; t: number}> = ({f, at, t}) => {
  const sq = at.reduce((m, s) => Math.min(m, 0.45 + 0.55 * Math.min(1, Math.abs(t - s) / 0.16)), 1);
  return (
    <>
      <ellipse cx={f.x} cy={f.y + 2} rx={115} ry={14} fill="#000" opacity={0.45} />
      <g transform={`translate(${f.x} 0) scale(${sq} 1) translate(${-f.x} 0)`}><Figure {...f} /></g>
    </>
  );
};

export const S08 = () => {
  const t = useT();
  const TA = [45.05, 47.3, 48.55], TB = [45.2, 47.55, 48.75]; // vuelta · mirada atrás · seguir
  const walkK = (t0: number) => ramp(t, t0, 47.25, Easing.inOut(Easing.sin));
  const more = ramp(t, 48.7, 49.8, (x) => x);
  const wa = walkK(45.12), wb = walkK(45.28);
  const xa = lerp(410, 205, wa) - more * 40, xb = lerp(670, 875, wb) + more * 40;
  const flipsA = TA.filter((s) => t >= s).length, flipsB = TB.filter((s) => t >= s).length;
  const gait = (w: number, off: number) => (w > 0 && w < 1) || t > 48.7 ? (w * 5 + more * 2) * Math.PI + off : undefined;
  const bow = (flips: number) => flips === 0 ? lerp(0.35, 0.8, ramp(t, 43.6, 44.6)) : flips === 2 ? 0.05 : lerp(0.5, 0.65, ramp(t, 45.2, 46));
  const y = GROUND + 14;
  const a: FigProps = {x: xa, y, scale: 1.18, kind: 'a', flip: flipsA % 2 === 1, bow: bow(flipsA), walk: gait(wa, 0)};
  const b: FigProps = {x: xb, y, scale: 1.12, kind: 'b', flip: flipsB % 2 === 0, bow: bow(flipsB), walk: gait(wb, 0.4)};
  const tens = Math.min(1, (xb - xa - 260) / 410);
  const glow = lerp(1, 0.35, ramp(t, 43.6, 49.2, (x) => x));
  const sunY = lerp(940, 1190, ramp(t, 43.35, 49.4, (x) => x));
  const cam = 1.05 - 0.045 * ramp(t, 43.35, 49.7, (x) => x);
  const dim = interpolate(glow, [0.35, 1], [0.5, 0]);
  return (
    <>
      <Backdrop mood="dusk" glow={glow} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs>
          <radialGradient id="S08sun"><stop offset="0" stopColor="#fff0cc" /><stop offset="0.6" stopColor={C.glow} /><stop offset="1" stopColor={C.ember} /></radialGradient>
          <radialGradient id="S08halo"><stop offset="0" stopColor={C.glow} stopOpacity="0.55" /><stop offset="1" stopColor={C.ember} stopOpacity="0" /></radialGradient>
          <linearGradient id="S08dim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={C.night0} stopOpacity="1" /><stop offset="0.65" stopColor={C.night0} stopOpacity="0.7" /><stop offset="1" stopColor={C.night0} stopOpacity="0.15" /></linearGradient>
          <clipPath id="S08sky"><rect width={W} height={GROUND} /></clipPath>
        </defs>
        <rect width={W} height={GROUND} fill="url(#S08dim)" opacity={dim} />
        <g clipPath="url(#S08sky)">
          <circle cx={540} cy={sunY} r={360} fill="url(#S08halo)" opacity={glow} />
          <circle cx={540} cy={sunY} r={150} fill="url(#S08sun)" opacity={lerp(0.45, 1, glow)} />
          <path d={`M0 ${GROUND} L0 1130 Q180 1096 360 1136 Q470 1160 600 1150 Q820 1100 1080 1128 L1080 ${GROUND}Z`} fill="#2a1a34" />
        </g>
        <g transform={`translate(540 900) scale(${cam}) translate(-540 -900)`}>
          <Turner f={a} at={TA} t={t} />
          <Turner f={b} at={TB} t={t} />
          <Thread a={chestOf(a)} b={chestOf(b)} sag={lerp(110, 4, tens)} buzz={tens * tens * (3.5 + 1 * Math.sin(t * 7))} width={lerp(8, 6, tens)} />
          {[chestOf(a), chestOf(b)].map(([x, yy], i) => <circle key={i} cx={x} cy={yy} r={10} fill={C.thread} />)}
        </g>
      </svg>
    </>
  );
};
