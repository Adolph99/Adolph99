import React from 'react';
import {Backdrop} from '../components/Backdrop';
import {Figure, FigProps, chestOf} from '../components/Figure';
import {Thread, ThreadPath} from '../components/Thread';
import {C, H, W, out, ramp, rnd, useT} from '../theme';

const CX = 540, CY = 660, R = 360;
const pt = (deg: number, r = R): [number, number] => [CX + Math.cos(deg * Math.PI / 180) * r, CY + Math.sin(deg * Math.PI / 180) * r];
const START = -23.4; // el hueco (43°) queda centrado en -45°: arriba a la derecha

export const S12: React.FC = () => {
  const t = useT();
  const draw = 0.88 * ramp(t, 72.5, 74.1);
  const fig = ramp(t, 74.55, 75.4);
  const gap = ramp(t, 74.95, 75.55, out);
  const d = 'M' + Array.from({length: 181}, (_, i) => {
    const k = i / 180;
    const [x, y] = pt(START + k * draw * 360, R + Math.sin(k * draw * 19) * 3 + Math.sin(t * 1.7 + k * draw * 9) * 2.5);
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join('L');
  const tip = pt(START + draw * 360);
  const [gx, gy] = pt(-45);
  const a: FigProps = {x: 390, y: 902 + Math.sin(t * 2) * 1.5, scale: 0.72, kind: 'a', arm: 0.2 * ramp(t, 75, 76.4)};
  const b: FigProps = {x: 690, y: 902 + Math.sin(t * 2 + 1.5) * 1.5, scale: 0.69, kind: 'b', flip: true, arm: 0.2 * ramp(t, 75.1, 76.5)};
  const cam = 1 + 0.05 * ramp(t, 72.5, 76.94, n => n);
  return (
    <>
      <Backdrop mood="night" ground={false} glowY={CY} glow={0.9} />
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0}}>
        <defs>
          <radialGradient id="S12in"><stop offset="0" stopColor={C.glow} stopOpacity="0.55" /><stop offset="0.55" stopColor={C.rose} stopOpacity="0.28" /><stop offset="1" stopColor={C.rose} stopOpacity="0" /></radialGradient>
          <radialGradient id="S12light"><stop offset="0" stopColor="#fff4dc" stopOpacity="1" /><stop offset="0.2" stopColor={C.glow} stopOpacity="0.65" /><stop offset="1" stopColor={C.ember} stopOpacity="0" /></radialGradient>
          <linearGradient id="S12low" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={C.night0} stopOpacity="0" /><stop offset="0.3" stopColor={C.night0} stopOpacity="0.9" /><stop offset="1" stopColor={C.night0} /></linearGradient>
        </defs>
        <rect y={1060} width={W} height={H - 1060} fill="url(#S12low)" />
        <g transform={`translate(${CX} ${CY}) scale(${cam}) translate(${-CX} ${-CY})`}>
          <circle cx={CX} cy={CY + 40} r={R} fill="url(#S12in)" opacity={0.35 + 0.65 * fig} />
          {Array.from({length: 60}, (_, i) => {
            const x = 90 + rnd(i, 20) * 900 + Math.sin(t * 0.7 + i) * 16;
            const y = 250 + ((rnd(i, 21) * 900 - (t - 72.5) * (14 + rnd(i, 22) * 26)) % 900 + 900) % 900;
            return <circle key={i} cx={x} cy={y} r={1.5 + rnd(i, 23) * 3.5} fill={C.glow} opacity={0.2 + 0.45 * Math.abs(Math.sin(t * (0.8 + rnd(i, 24)) + i))} />;
          })}
          <g opacity={fig}>
            <ellipse cx={540} cy={902} rx={260} ry={34} fill="url(#S12in)" />
            <path d="M270 910 Q540 894 810 910" stroke={C.glow} strokeWidth={3} fill="none" opacity={0.55} strokeLinecap="round" />
            <Figure {...a} />
            <Figure {...b} />
            <Thread a={chestOf(a)} b={chestOf(b)} sag={70} width={5.5} />
          </g>
          {/* luz en lo que falta */}
          <g opacity={gap}>
            <circle cx={gx} cy={gy} r={230 + 12 * Math.sin(t * 5)} fill="url(#S12light)" opacity={0.85} />
            <path d={`M${pt(-66.6)} A${R} ${R} 0 0 1 ${pt(-23.4)}`} stroke="#fff4dc" strokeWidth={5} strokeDasharray="2 22" strokeLinecap="round" fill="none" />
            {Array.from({length: 14}, (_, i) => {
              const k = (rnd(i, 30) + (t - 75) * 0.35) % 1, an = -45 + (rnd(i, 31) - 0.5) * 120;
              const r = R + k * 130;
              const [x, y] = pt(-45 + (an + 45) * 0.45, r);
              return <circle key={i} cx={x} cy={y} r={4 * (1 - k) + 1} fill="#fff4dc" opacity={Math.max(0, 1 - k)} />;
            })}
          </g>
          {draw > 0.002 && <ThreadPath d={d} width={9} />}
          {draw > 0.002 && <circle cx={tip[0]} cy={tip[1]} r={46} fill="url(#S12light)" />}
          {gap > 0 && <circle cx={pt(START)[0]} cy={pt(START)[1]} r={36} fill="url(#S12light)" opacity={gap} />}
        </g>
      </svg>
    </>
  );
};
