import React from 'react';
import {Easing} from 'remotion';
import {Backdrop} from '../components/Backdrop';
import {Figure, FigProps, chestOf, handOf} from '../components/Figure';
import {Thread} from '../components/Thread';
import {C, GROUND, H, W, ramp, lerp, rnd, useT} from '../theme';

export const S06 = () => {
  const t = useT();
  const p = ramp(t, 28.0, 30.7, Easing.out(Easing.sin));
  const walk = (off: number) => p < 1 ? p * Math.PI * 6 + off : undefined;
  const y = GROUND + 14;
  const bow = 0.3 * ramp(t, 33.0, 33.9);
  const a: FigProps = {x: lerp(160, 286, p), y, scale: 1.15, kind: 'a', arm: ramp(t, 30.2, 31.4), walk: walk(0), bow};
  const b: FigProps = {x: lerp(920, 786, p), y, scale: 1.1, kind: 'b', flip: true, arm: ramp(t, 30.35, 31.5), walk: walk(1), bow};
  const wall = ramp(t, 31.4, 32.2);
  const pulse = ramp(t, 33.3, 33.55) * (1 - ramp(t, 33.6, 34.4));
  const cam = 1 + 0.23 * ramp(t, 30.0, 34.7, Easing.inOut(Easing.sin));
  const [hax, hay] = handOf(a), [hbx, hby] = handOf(b);
  const top = lerp(700, -260, wall), bot = lerp(700, GROUND + 14, wall);
  return (
    <>
      <Backdrop />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs>
          <radialGradient id="S06halo"><stop offset="0" stopColor="#fff6e0" stopOpacity="0.8" /><stop offset="0.3" stopColor={C.glow} stopOpacity="0.35" /><stop offset="1" stopColor={C.glow} stopOpacity="0" /></radialGradient>
          <linearGradient id="S06pane" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#cfe4ff" stopOpacity="0" /><stop offset="0.5" stopColor="#e8f2ff" stopOpacity="0.34" /><stop offset="1" stopColor="#cfe4ff" stopOpacity="0" /></linearGradient>
          <clipPath id="S06clip"><rect x={492} y={top} width={96} height={bot - top} /></clipPath>
        </defs>
        <g transform={`translate(540 ${y}) scale(${cam}) translate(-540 ${-y})`}>
          <ellipse cx={a.x} cy={y + 2} rx={115} ry={14} fill="#000" opacity={0.45} />
          <ellipse cx={b.x} cy={y + 2} rx={115} ry={14} fill="#000" opacity={0.45} />
          <Figure {...a} />
          <Figure {...b} />
          {wall > 0 && (
            <g opacity={Math.min(1, wall * 2)}>
              <ellipse cx={540} cy={(hay + hby) / 2} rx={90 + pulse * 40} ry={(bot - top) * 0.55} fill="url(#S06halo)" opacity={0.55 + 0.12 * Math.sin(t * 4) + pulse * 0.4} />
              <rect x={492} y={top} width={96} height={bot - top} fill="url(#S06pane)" />
              <g clipPath="url(#S06clip)" stroke="#fff" strokeLinecap="round">
                {Array.from({length: 10}, (_, i) => {
                  const yy = -280 + ((i * 160 + t * 90) % 1600);
                  return <path key={i} d={`M486 ${yy + 70} L594 ${yy - 40}`} strokeWidth={2 + rnd(i) * 9} opacity={0.18 + rnd(i, 1) * 0.3} />;
                })}
              </g>
              <path d={`M540 ${top} V${bot}`} stroke="#dcecff" strokeWidth={12 + pulse * 10} opacity={0.25} strokeLinecap="round" />
              <path d={`M540 ${top} V${bot}`} stroke="#fffaf0" strokeWidth={3.5} strokeLinecap="round" />
              {[[hax + 12, hay, -1], [hbx - 12, hby, 1]].map(([x, yy, d], i) => [0, 1].map((j) => {
                const k = (t * 0.8 + j * 0.5) % 1;
                return <ellipse key={`${i}${j}`} cx={540 + d * 2} cy={yy} rx={5 + k * 16} ry={18 + k * 60} fill="none" stroke="#fff3d8" strokeWidth={2.5} opacity={(1 - k) * 0.6 * ramp(t, 31.9, 32.4)} />;
              }))}
            </g>
          )}
          <Thread a={chestOf(a)} b={chestOf(b)} sag={lerp(90, 170, p)} />
          {wall > 0.9 && <circle cx={540} cy={chestOf(a)[1] + lerp(90, 170, p) + 4} r={38 + 6 * Math.sin(t * 6)} fill="url(#S06halo)" />}
          {[chestOf(a), chestOf(b)].map(([x, yy], i) => <circle key={i} cx={x} cy={yy} r={10} fill={C.thread} />)}
        </g>
      </svg>
    </>
  );
};
