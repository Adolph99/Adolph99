import React from 'react';
import {Easing, interpolate} from 'remotion';
import {Backdrop} from '../components/Backdrop';
import {Figure, FigProps, chestOf} from '../components/Figure';
import {Thread} from '../components/Thread';
import {C, GROUND, H, HAND, W, lerp, ramp, rnd, useT} from '../theme';

const CX = 540, CY = 515, R = 280;

export const S02: React.FC = () => {
  const t = useT();
  const xa = interpolate(t, [3.75, 6.5, 8.0, 10.24], [165, 420, 660, 925], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const a: FigProps = {x: xa, y: GROUND + 4, scale: 0.68, kind: 'a', walk: t * 5.6};
  const b: FigProps = {x: 1080 - xa, y: GROUND + 16, scale: 0.66, kind: 'b', flip: true, walk: t * 5.6 + 1.7};
  const past = ramp(t, 7.4, 9.6);
  const dist = Math.abs(1080 - 2 * xa);
  // las agujas corren; se disparan mientras se cruzan
  const min = (t - 3.75) * 70 + 1000 * ramp(t, 6.3, 8.3) + 60;
  const hr = min / 12 + 290;
  const w = ramp(t, 8.45, 9.45, Easing.inOut(Easing.quad));
  const cam = 1 + 0.05 * ramp(t, 3.75, 10.2, n => n);
  const hand = (ang: number, len: number, wd: number) => (
    <g transform={`translate(${CX} ${CY}) rotate(${ang})`}>
      <path d={`M${-wd} 40 L${-wd * 0.8} ${-len * 0.8} L0 ${-len} L${wd * 0.8} ${-len * 0.8} L${wd} 40 Q0 54 ${-wd} 40 Z`} fill={C.ink} />
    </g>
  );
  return (
    <>
      <Backdrop mood="dusk" />
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0}}>
        <defs>
          <radialGradient id="S02face" cx="0.5" cy="0.45" r="0.55"><stop offset="0" stopColor="#fff6e2" /><stop offset="0.7" stopColor="#f3ddb8" /><stop offset="1" stopColor="#c99a78" /></radialGradient>
          <radialGradient id="S02halo"><stop offset="0.45" stopColor={C.glow} stopOpacity="0.55" /><stop offset="1" stopColor={C.glow} stopOpacity="0" /></radialGradient>
          <linearGradient id="S02metal" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#6a4a52" /><stop offset="0.35" stopColor="#1b1628" /><stop offset="1" stopColor="#0b0914" /></linearGradient>
          <clipPath id="S02write"><rect x={60} y={CY - 200} width={960 * w} height={400} /></clipPath>
        </defs>
        <g transform={`translate(540 760) scale(${cam}) translate(-540 -760)`}>
          {/* ciudad lejana */}
          <path d={`M-40 ${GROUND} ${Array.from({length: 19}, (_, i) => {const x = -40 + i * 64, h = 1010 - rnd(i, 11) * 120; return `L${x} ${h} L${x + 64} ${h}`;}).join(' ')} L1180 ${GROUND} Z`} fill="#3a2244" opacity={0.75} />
          {Array.from({length: 34}, (_, i) => <rect key={i} x={rnd(i, 12) * 1060} y={1040 + rnd(i, 13) * 100} width={8} height={12} rx={2} fill={C.glow} opacity={0.3 + 0.25 * Math.sin(t * 1.5 + i)} />)}
          {/* farolas */}
          {[78, 1002].map((x, i) => (
            <g key={x}>
              <circle cx={x} cy={770} r={130} fill="url(#S02halo)" opacity={0.8 + 0.1 * Math.sin(t * 3 + i * 2)} />
              <path d={`M${x} ${GROUND} L${x} 790`} stroke={C.ink} strokeWidth={14} />
              <path d={`M${x - 22} ${GROUND} Q${x} ${GROUND - 40} ${x + 22} ${GROUND}Z`} fill={C.ink} />
              <path d={`M${x - 30} 748 L${x + 30} 748 L${x + 20} 796 L${x - 20} 796 Z`} fill="#ffe2b0" stroke={C.ink} strokeWidth={7} strokeLinejoin="round" />
              <path d={`M${x - 40} 748 Q${x} 706 ${x + 40} 748 Z`} fill={C.ink} />
            </g>
          ))}
          {/* reloj colgante */}
          <circle cx={CX} cy={CY} r={R + 150} fill="url(#S02halo)" />
          {[-90, 90].map(d => <path key={d} d={`M${CX + d} -60 L${CX + d} ${CY - R + 30}`} stroke={C.ink} strokeWidth={18} />)}
          <path d={`M${CX - 130} 205 L${CX + 130} 205`} stroke={C.ink} strokeWidth={14} strokeLinecap="round" />
          <circle cx={CX} cy={CY} r={R + 14} fill="url(#S02metal)" />
          <circle cx={CX} cy={CY} r={R + 14} fill="none" stroke={C.glow} strokeWidth={4} opacity={0.8} />
          <circle cx={CX} cy={CY} r={R - 22} fill="url(#S02face)" stroke="#8a5a48" strokeWidth={7} />
          {Array.from({length: 60}, (_, i) => {
            const an = i * Math.PI / 30, big = i % 5 === 0, r0 = R - (big ? 76 : 50);
            return <line key={i} x1={CX + Math.sin(an) * r0} y1={CY - Math.cos(an) * r0} x2={CX + Math.sin(an) * (R - 36)} y2={CY - Math.cos(an) * (R - 36)} stroke={C.inkSoft} strokeWidth={big ? 12 : 3} strokeLinecap="round" />;
          })}
          <g opacity={1 - 0.45 * ramp(t, 8.3, 8.7)}>
            {hand(hr, 140, 13)}
            {hand(min, 215, 9)}
          </g>
          <circle cx={CX} cy={CY} r={18} fill={C.ink} /><circle cx={CX} cy={CY} r={6} fill={C.glow} />
          <path d={`M${CX - 225} ${CY - 70} A235 235 0 0 1 ${CX - 60} ${CY - 228}`} stroke="#fff" strokeWidth={10} fill="none" opacity={0.45} strokeLinecap="round" />
          {w > 0 && (
            <g transform={`rotate(-8 ${CX} ${CY})`}>
              <g clipPath="url(#S02write)">
                <text x={CX} y={CY + 122} textAnchor="middle" fontFamily={HAND} fontWeight={700} fontSize={196} fill={C.thread} stroke="#2a0c16" strokeWidth={13} paintOrder="stroke">equivocado</text>
              </g>
            </g>
          )}
          {/* borde del andén */}
          <path d={`M-60 ${GROUND + 34} L1140 ${GROUND + 34}`} stroke={C.glow} strokeWidth={6} opacity={0.45} />
          <path d={`M-60 ${GROUND + 52} L1140 ${GROUND + 52}`} stroke={C.glow} strokeWidth={3} strokeDasharray="26 18" opacity={0.3} />
          {[a, b].map((f, i) => <ellipse key={i} cx={f.x} cy={f.y + 2} rx={70} ry={11} fill="#05030a" opacity={0.65} />)}
          <Figure {...b} />
          <Figure {...a} />
          <Thread a={chestOf(a)} b={chestOf(b)} sag={lerp(lerp(150, 90, 1 - Math.min(1, dist / 600)), 8, past)} buzz={5 * past} width={7} />
        </g>
      </svg>
    </>
  );
};
