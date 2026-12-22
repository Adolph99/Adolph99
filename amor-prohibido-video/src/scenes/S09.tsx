import React from 'react';
import {Backdrop} from '../components/Backdrop';
import {Figure, chestOf} from '../components/Figure';
import {ThreadPath} from '../components/Thread';
import {C, GROUND, H, W, ramp, rnd, useT} from '../theme';
import {FACE, Sparkle} from './_ag2Common';

// Unidades del perfil (mira a la derecha); se dibuja en espejo para que mire a la figura de la izquierda.
const S = 4.75, X0 = 915, Y0 = 285;
const tr = `translate(${X0} ${Y0}) scale(${-S} ${S})`;
const P = (x: number, y: number): [number, number] => [X0 - x * S, Y0 + y * S];

type Chain = [number, number][];
// Perfil: coronilla → frente → ceja → nariz → labios → mentón → garganta → cuello → hombro
const face: Chain = [[50, 0], [71, 4], [86, 17], [90, 32], [92, 46], [89, 51.5], [95, 59], [102.5, 67], [91.5, 72.5], [94, 77.5], [90, 80.6], [93.4, 83.5], [88, 89], [90.8, 95.5], [82, 101.5], [60, 104.5], [57, 118], [60, 132], [78, 145], [100, 157], [108, 172]];
// Melena: coronilla → espalda → puntas, y mechón interior que enmarca la cara
const hair: Chain = [[50, 0], [27, -5], [6, 5], [-9, 26], [-13, 50], [-9, 72], [-15, 96], [-22, 122], [-14, 146], [4, 152], [18, 138], [20, 114], [30, 98], [42, 80], [47, 60], [54, 40], [68, 22], [86, 17]];
const nape: Chain = [[4, 152], [-4, 165], [-12, 178]];
const chains = [face, hair, nape];
const stars = chains.flatMap((c, k) => c.map((p, i) => ({p, prev: i ? c[i - 1] : null, order: k === 0 ? i / c.length : 0.12 + (i / c.length) * 0.85})));
// Un solo relleno: cara por delante y, por detrás, la misma línea de la melena de la constelación.
const SILH = `${FACE} C64 141 82 146 96 154 L108 172 L-12 178 L-4 165 L4 152 L-14 146 L-22 122 L-15 96 L-9 72 L-13 50 L-9 26 L6 5 L27 -5 Z`;

export const S09: React.FC = () => {
  const t = useT();
  const gold = ramp(t, 55.35, 55.9);
  const build = ramp(t, 49.55, 54.9, (x) => x);
  const cam = 1 + 0.05 * ramp(t, 49.35, 57, (x) => x);
  const fig = {x: 185, y: GROUND + 8, scale: 0.86, kind: 'a' as const, bow: -0.75};
  const chest = chestOf(fig);
  const anchor = P(60, 132);
  const col = (a: string, b: string) => (gold > 0.5 ? b : a);
  return (
    <>
      <Backdrop mood="night" glowX={680} glowY={620} glow={0.55 + 0.45 * gold} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs>
          <radialGradient id="S09halo"><stop offset="0" stopColor={C.glow} stopOpacity="0.5" /><stop offset="0.55" stopColor={C.ember} stopOpacity="0.18" /><stop offset="1" stopColor={C.ember} stopOpacity="0" /></radialGradient>
          <radialGradient id="S09star"><stop offset="0" stopColor={C.glow} stopOpacity="0.8" /><stop offset="1" stopColor={C.glow} stopOpacity="0" /></radialGradient>
          <linearGradient id="S09fade" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="182"><stop offset="0" stopColor="#8f83d0" stopOpacity="0.34" /><stop offset="0.65" stopColor="#8f83d0" stopOpacity="0.22" /><stop offset="1" stopColor="#8f83d0" stopOpacity="0" /></linearGradient>
          <linearGradient id="S09gold" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="182"><stop offset="0" stopColor="#ffd29a" stopOpacity="0.55" /><stop offset="0.65" stopColor="#e58a5b" stopOpacity="0.38" /><stop offset="1" stopColor="#e58a5b" stopOpacity="0" /></linearGradient>
        </defs>
        <g transform={`translate(540 800) scale(${cam}) translate(-540 -800)`}>
          <ellipse cx={680} cy={640} rx={520} ry={560} fill="url(#S09halo)" opacity={gold * (0.85 + 0.15 * Math.sin(t * 5))} />
          <g transform={tr}>
            <g opacity={ramp(t, 52.6, 55.2)}>
              <path d={SILH} fill="url(#S09fade)" />
            </g>
            <g opacity={gold}>
              <path d={SILH} fill="url(#S09gold)" />
            </g>
            {/* ojo y ceja */}
            <path d="M76 55 Q81 58.5 87 55 M75 47.5 Q82 43.5 90 46.5" fill="none" stroke={col('#d9d0ff', '#fff1d0')} strokeWidth={0.85} strokeLinecap="round" opacity={ramp(t, 53.6, 54.6)} />
            {/* contorno suave que aparece al final */}
            <path d={FACE} fill="none" stroke={col('#d9d0ff', '#ffe2ab')} strokeWidth={1.1} strokeLinecap="round" opacity={ramp(t, 54.6, 55.4) * 0.45 + gold * 0.55} />
          </g>
          <ThreadPath d={`M${chest[0]} ${chest[1]} C${chest[0] + 150} ${chest[1] + 210} ${anchor[0] - 140 + Math.sin(t * 1.3) * 20} ${anchor[1] + 190} ${anchor[0]} ${anchor[1]}`} draw={ramp(t, 50.4, 52.6)} width={5} />
          {stars.map((s, i) => {
            const at = s.order * 0.94; const k = Math.min(1, Math.max(0, (build - at) / 0.05));
            if (k <= 0) return null;
            const [x, y] = P(...s.p);
            const tw = 0.82 + 0.18 * Math.sin(t * (2 + rnd(i) * 3) + i);
            const big = i % 5 === 0;
            const pr = s.prev ? P(...s.prev) : null;
            return (
              <g key={i}>
                {pr && <line x1={pr[0]} y1={pr[1]} x2={pr[0] + (x - pr[0]) * k} y2={pr[1] + (y - pr[1]) * k} stroke={col('#e8737f', C.glow)} strokeWidth={2 + gold * 1.8} opacity={0.85} strokeLinecap="round" />}
                <circle cx={x} cy={y} r={(big ? 13 : 10) * (1 + gold * 0.7)} fill="url(#S09star)" opacity={tw * k} />
                <circle cx={x} cy={y} r={(big ? 4 : 3) * k * (1 + gold * 0.35)} fill={col(C.bone, '#fff4d8')} opacity={tw} />
              </g>
            );
          })}
          {/* estrella donde termina el hilo */}
          <g opacity={ramp(t, 52.35, 52.7)}>
            <circle cx={anchor[0]} cy={anchor[1]} r={24 + 3 * Math.sin(t * 4)} fill="url(#S09star)" />
            <circle cx={anchor[0]} cy={anchor[1]} r={6} fill="#fff4d8" />
          </g>
          {gold > 0 && stars.filter((_, i) => i % 3 === 0).map((s, i) => {
            const [x, y] = P(...s.p);
            return <Sparkle key={i} x={x} y={y} r={(14 + rnd(i, 2) * 22) * (0.55 + 0.45 * Math.sin(t * 7 + i * 2))} fill="#fff1d0" opacity={gold} />;
          })}
          {gold > 0 && Array.from({length: 26}, (_, i) => {
            const k = ramp(t, 55.4, 57.0, (x) => x), a = rnd(i, 5) * Math.PI * 2, r = 260 + rnd(i, 6) * 120 + k * 120;
            return <Sparkle key={i} x={680 + Math.cos(a) * r * 0.85} y={650 + Math.sin(a) * r} r={5 + rnd(i, 7) * 11} fill={C.glow} opacity={gold * (0.4 + 0.6 * Math.sin(t * 6 + i) ** 2)} />;
          })}
          <ellipse cx={fig.x} cy={GROUND + 10} rx={130} ry={16} fill="#000" opacity={0.5} />
          <Figure {...fig} y={fig.y + Math.sin(t * 1.8) * 2} />
        </g>
      </svg>
    </>
  );
};
