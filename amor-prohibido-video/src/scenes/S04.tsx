import React from 'react';
import {Backdrop} from '../components/Backdrop';
import {ThreadPath} from '../components/Thread';
import {C, H, W, lerp, ramp, rnd, useT} from '../theme';
import {HEART, Sparkle} from './_ag2Common';

const PX = 540, PY = 420, ARM = 322, CHAIN = 440;

export const S04: React.FC = () => {
  const t = useT();
  const d = t - 16.05;
  const k = d < 0 ? 0 : 1 - Math.exp(-d * 4.2) * Math.cos(d * 11);
  const ang = 13 * k + 2.2 * Math.sin(t * 2.3) * (1 - Math.min(1, ramp(t, 15.8, 16.2)));
  const rad = (ang * Math.PI) / 180;
  const end = (s: number): [number, number] => [PX + s * ARM * Math.cos(rad), PY + s * ARM * Math.sin(rad)];
  const L = end(-1), R = end(1);
  const swing = d > 0 ? Math.exp(-d * 2) * Math.sin(d * 9) * 10 : 0;
  const lx = L[0] - swing * 0.6, ly = L[1] + CHAIN, rx = R[0] + swing, ry = R[1] + CHAIN;
  const ph = (t * 1.15) % 1;
  const beat = 1 + 0.07 * Math.exp(-(((ph - 0.1) / 0.06) ** 2)) + 0.045 * Math.exp(-(((ph - 0.32) / 0.06) ** 2));
  const z = ramp(t, 18.75, 20.2);
  const cam = 1 + 0.04 * ramp(t, 14.75, 18.8, (x) => x) + 0.55 * z;
  const fx = lerp(540, rx, z), fy = lerp(760, ry - 130, z);
  const tx = lerp(540, 560, z), ty = lerp(760, 760, z);

  const pan = (x: number, y: number) => (
    <g>
      <path d={`M${x} ${y - CHAIN} L${x - 140} ${y} M${x} ${y - CHAIN} L${x + 140} ${y}`} stroke="#c9975c" strokeWidth={5} strokeDasharray="13 4" strokeLinecap="round" fill="none" />
      <ellipse cx={x} cy={y} rx={148} ry={24} fill="#2a1a22" stroke={C.glow} strokeWidth={4} />
    </g>
  );
  const dish = (x: number, y: number) => (
    <g>
      <path d={`M${x - 148} ${y} C${x - 120} ${y + 70} ${x + 120} ${y + 70} ${x + 148} ${y} C${x + 100} ${y + 32} ${x - 100} ${y + 32} ${x - 148} ${y} Z`} fill="url(#S04brass)" />
      <path d={`M${x - 148} ${y} C${x - 100} ${y + 32} ${x + 100} ${y + 32} ${x + 148} ${y}`} stroke="#ffe4b8" strokeWidth={4} fill="none" />
    </g>
  );
  const half = (side: number) => side < 0
    ? 'M0 -0.45 C-0.14 -0.86 -0.62 -0.98 -0.88 -0.68 C-1.16 -0.34 -0.98 0.12 -0.68 0.42 C-0.45 0.65 -0.18 0.82 0 1 L0.1 0.66 L-0.16 0.4 L0.13 0.12 L-0.1 -0.14 Z'
    : 'M0 -0.45 C0.14 -0.86 0.62 -0.98 0.88 -0.68 C1.16 -0.34 0.98 0.12 0.68 0.42 C0.45 0.65 0.18 0.82 0 1 L0.1 0.66 L-0.16 0.4 L0.13 0.12 L-0.1 -0.14 Z';

  return (
    <>
      <Backdrop mood="void" glowX={lerp(540, 760, k)} glowY={780} glow={0.85 + 0.15 * k} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs>
          <linearGradient id="S04brass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#c99457" /><stop offset="0.5" stopColor="#7d5134" /><stop offset="1" stopColor="#35202a" /></linearGradient>
          <linearGradient id="S04post" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#2e1c28" /><stop offset="0.45" stopColor="#8d5f3c" /><stop offset="0.7" stopColor="#e0ac6c" /><stop offset="1" stopColor="#4a2d2c" /></linearGradient>
          <linearGradient id="S04red" x1="0" y1="0" x2="0.6" y2="1"><stop offset="0" stopColor="#ff6a5c" /><stop offset="0.5" stopColor="#c92637" /><stop offset="1" stopColor="#5e0f24" /></linearGradient>
          <linearGradient id="S04grey" x1="0" y1="0" x2="0.6" y2="1"><stop offset="0" stopColor="#b7adcb" /><stop offset="0.5" stopColor="#77708f" /><stop offset="1" stopColor="#38334c" /></linearGradient>
          <radialGradient id="S04halo"><stop offset="0" stopColor="#ff6a50" stopOpacity="0.6" /><stop offset="0.5" stopColor={C.thread} stopOpacity="0.2" /><stop offset="1" stopColor={C.thread} stopOpacity="0" /></radialGradient>
          <radialGradient id="S04shadow"><stop offset="0" stopColor="#000" stopOpacity="0.65" /><stop offset="1" stopColor="#000" stopOpacity="0" /></radialGradient>
        </defs>
        <g transform={`translate(${tx} ${ty}) scale(${cam}) translate(${-fx} ${-fy})`}>
          <ellipse cx={540} cy={1180} rx={380} ry={52} fill="url(#S04shadow)" />
          {/* base y columna */}
          <path d="M390 1178 C390 1140 450 1136 480 1122 C500 1112 508 1100 512 1082 L568 1082 C572 1100 580 1112 600 1122 C630 1136 690 1140 690 1178 Q540 1196 390 1178 Z" fill="url(#S04brass)" />
          <path d={`M522 1084 C526 940 514 920 528 890 C514 870 516 850 530 838 L532 ${PY} L548 ${PY} L550 838 C564 850 566 870 552 890 C566 920 554 940 558 1084 Z`} fill="url(#S04post)" />
          <path d={`M540 ${PY} L540 ${PY - 64}`} stroke="#c99457" strokeWidth={14} strokeLinecap="round" />
          <circle cx={540} cy={PY - 84} r={22} fill="url(#S04brass)" stroke={C.glow} strokeWidth={3} />
          {pan(lx, ly)}{pan(rx, ry)}
          {/* travesaño */}
          <g transform={`rotate(${ang} ${PX} ${PY})`}>
            <path d={`M${PX - ARM} ${PY - 8} C${PX - 200} ${PY - 8} ${PX - 100} ${PY - 26} ${PX} ${PY - 26} C${PX + 100} ${PY - 26} ${PX + 200} ${PY - 8} ${PX + ARM} ${PY - 8} L${PX + ARM} ${PY + 8} C${PX + 200} ${PY + 8} ${PX + 100} ${PY + 22} ${PX} ${PY + 22} C${PX - 100} ${PY + 22} ${PX - 200} ${PY + 8} ${PX - ARM} ${PY + 8} Z`} fill="url(#S04brass)" />
            <path d={`M${PX - ARM} ${PY - 8} C${PX - 200} ${PY - 8} ${PX - 100} ${PY - 26} ${PX} ${PY - 26} C${PX + 100} ${PY - 26} ${PX + 200} ${PY - 8} ${PX + ARM} ${PY - 8}`} stroke={C.glow} strokeWidth={3.5} fill="none" />
            {[-ARM, ARM].map((o) => <circle key={o} cx={PX + o} cy={PY} r={15} fill="#c99457" stroke={C.glow} strokeWidth={3} />)}
          </g>
          <circle cx={PX} cy={PY} r={28} fill="url(#S04brass)" stroke={C.glow} strokeWidth={4} />
          {/* corazón roto */}
          <g transform={`translate(${lx} ${ly - 100})`}>
            {[-1, 1].map((s) => (
              <g key={s} transform={`translate(${s * (15 + 3 * Math.sin(t * 1.6))} ${s < 0 ? -2 : 4}) rotate(${s * 9} 0 100) scale(102)`}>
                <path d={half(s)} fill="url(#S04grey)" stroke="#d5cde8" strokeWidth={0.028} strokeLinejoin="round" />
              </g>
            ))}
          </g>
          {dish(lx, ly)}
          {/* corazón entero envuelto en hilo */}
          <circle cx={rx} cy={ry - 130} r={260 * beat} fill="url(#S04halo)" opacity={0.65 + 0.35 * k} />
          <g transform={`translate(${rx} ${ry - 8}) scale(${beat}) translate(0 -122)`}>
            <g transform="scale(122)">
              <path d={HEART} fill="url(#S04red)" stroke="#ff9d80" strokeWidth={0.03} />
              <path d="M-0.78 -0.45 C-0.7 -0.72 -0.42 -0.78 -0.24 -0.66" stroke="#ffd0c0" strokeWidth={0.07} fill="none" strokeLinecap="round" opacity={0.7} />
            </g>
            <ThreadPath width={5} d="M-126 -50 C-50 -10 60 -40 128 -66 M-129 -16 C-40 -60 50 30 116 14 M-108 36 C-30 70 60 8 108 34 M-70 76 C-10 50 30 80 56 80 M-92 -100 C-40 -30 20 60 40 90 M92 -102 C50 -40 -10 40 -46 84" />
          </g>
          {dish(rx, ry)}
          <ThreadPath width={4.5} d={`M${rx + 110} ${ry - 80} C${rx + 190} ${ry - 20} ${rx + 130} ${ry + 90} ${rx + 100 + Math.sin(t * 1.5) * 10} ${ry + 180}`} />
          {Array.from({length: 9}, (_, i) => {
            const ph2 = (t * 0.45 + rnd(i)) % 1;
            return <Sparkle key={i} x={rx + (rnd(i, 1) - 0.5) * 330} y={ry - 40 - ph2 * 270} r={6 + rnd(i, 2) * 10} fill={C.glow} opacity={Math.sin(ph2 * Math.PI) * (0.4 + 0.6 * k)} />;
          })}
        </g>
      </svg>
    </>
  );
};
