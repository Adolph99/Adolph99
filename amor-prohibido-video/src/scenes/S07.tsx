import React from 'react';
import {Backdrop} from '../components/Backdrop';
import {Figure, FigProps, chestOf} from '../components/Figure';
import {ThreadPath} from '../components/Thread';
import {C, GROUND, H, W, back, lerp, ramp, rnd, useT} from '../theme';

type P = [number, number];
const gold = '#f4bd62';

/** Hilo dorado curvo: sag = comba, buzz = vibración. */
const curve = (a: P, b: P, sag: number, buzz: number, t: number) => 'M' + Array.from({length: 31}, (_, i) => {
  const k = i / 30, env = 4 * k * (1 - k);
  return `${(a[0] + (b[0] - a[0]) * k).toFixed(1)},${(a[1] + (b[1] - a[1]) * k + env * (sag + buzz * Math.sin(k * 22 + t * 58))).toFixed(1)}`;
}).join('L');

const Gold: React.FC<{a: P; b: P; sag: number; buzz: number; draw: number; tense: number}> = ({a, b, sag, buzz, draw, tense}) => {
  const t = useT();
  if (draw <= 0) return null;
  const d = curve(a, b, sag, buzz, t);
  const s = {d, fill: 'none', pathLength: 1, strokeLinecap: 'round' as const, strokeDasharray: draw < 1 ? `${draw} 2` : undefined};
  return (
    <g>
      <path {...s} stroke={C.glow} strokeWidth={22} opacity={0.1 + tense * 0.12} />
      <path {...s} stroke={gold} strokeWidth={6} />
      <path {...s} stroke="#fff0cc" strokeWidth={1.8} />
    </g>
  );
};

const Spark: React.FC<{x: number; y: number; r: number; o: number}> = ({x, y, r, o}) => (
  <path d={`M${x} ${y - r} Q${x + r * .1} ${y - r * .1} ${x + r} ${y} Q${x + r * .1} ${y + r * .1} ${x} ${y + r} Q${x - r * .1} ${y + r * .1} ${x - r} ${y} Q${x - r * .1} ${y - r * .1} ${x} ${y - r}Z`} fill="#fff4d6" opacity={o} />
);

/** Anillo de compromiso, centrado en (0,0). */
const Ring: React.FC = () => {
  const t = useT();
  return (
    <g>
      <circle r={240} fill="url(#S07halo)" />
      <g transform="rotate(-12)">
        <ellipse cy={8} rx={130} ry={140} fill="none" stroke="#7a4a22" strokeWidth={42} />
        <ellipse rx={130} ry={140} fill="none" stroke="url(#S07gold)" strokeWidth={34} />
        <ellipse rx={118} ry={128} fill="none" stroke="#fff0c4" strokeWidth={4} opacity={0.7} />
        <path d="M-96 -108 A138 148 0 0 0 -142 -14" fill="none" stroke="#fffbe8" strokeWidth={8} strokeLinecap="round" />
        {/* engaste y diamante */}
        <path d="M-36 -130 L-24 -166 L24 -166 L36 -130 Q0 -144 -36 -130Z" fill="url(#S07gold)" />
        <path d="M-58 -196 L-32 -226 L32 -226 L58 -196 L0 -148Z" fill="#dff0ff" stroke="#fff" strokeWidth={4} strokeLinejoin="round" />
        <path d="M-58 -196 L58 -196 M-32 -226 L-20 -196 L0 -148 L20 -196 L32 -226 M-20 -196 L0 -226 L20 -196" fill="none" stroke="#7fa6d6" strokeWidth={2.6} />
      </g>
      <Spark x={-6} y={-232} r={52 + 12 * Math.sin(t * 5)} o={0.95} />
      <Spark x={118} y={-60} r={22 + 10 * Math.sin(t * 4 + 2)} o={0.8} />
      <Spark x={-128} y={86} r={18 + 9 * Math.sin(t * 3.3 + 4)} o={0.75} />
    </g>
  );
};

/** Arco gótico con vitral y vela; centrado, base en y=0, alto ≈ 350. */
const Chapel: React.FC = () => {
  const t = useT();
  const f = 1 + 0.08 * Math.sin(t * 9) + 0.05 * Math.sin(t * 17);
  const arch = 'M-150 0 L-150 -200 C-150 -280 -80 -340 0 -368 C80 -340 150 -280 150 -200 L150 0Z';
  const glass = 'M-122 -26 L-122 -198 C-122 -262 -66 -312 0 -338 C66 -312 122 -262 122 -198 L122 -26Z';
  const cols = ['#a94f5f', '#e58a5b', '#6a5aa8', '#ffd29a', '#3f6f8f', '#b8628a'];
  return (
    <g>
      <ellipse cy={-190} rx={250} ry={240} fill="url(#S07halo)" opacity={0.8} />
      <path d={arch} fill="#241c36" stroke={C.glow} strokeWidth={5} />
      <clipPath id="S07glass"><path d={glass} /></clipPath>
      <g clipPath="url(#S07glass)">
        {Array.from({length: 24}, (_, i) => <rect key={i} x={-122 + (i % 4) * 61} y={-340 + Math.floor(i / 4) * 54} width={61} height={54} fill={cols[(i * 5 + Math.floor(i / 4)) % 6]} opacity={0.62 + 0.14 * Math.sin(t * 1.4 + i)} />)}
        <path d="M0 -340 V-26 M-61 -340 V-26 M61 -340 V-26 M-122 -232 H122 M-122 -124 H122" stroke="#1a1228" strokeWidth={6} />
        <circle cy={-232} r={52} fill="#ffd29a" stroke="#1a1228" strokeWidth={7} />
        <path d="M0 -284 V-180 M-52 -232 H52 M-37 -269 L37 -195 M37 -269 L-37 -195" stroke="#1a1228" strokeWidth={5} />
      </g>
      <path d={glass} fill="none" stroke="#120c1e" strokeWidth={10} />
      <rect x={-175} y={-6} width={350} height={24} rx={8} fill="#2c2140" stroke={C.glow} strokeWidth={3} />
      {/* vela */}
      <circle cy={-150} r={96 * f} fill="url(#S07halo)" />
      <path d="M-26 -6 L-26 -108 Q-10 -118 0 -110 Q16 -120 26 -108 L26 -6Z" fill="url(#S07wax)" stroke="#120c1e" strokeWidth={5} />
      <path d="M-26 -108 Q-24 -82 -17 -80 Q-12 -90 -12 -110" fill="#fff3d8" />
      <path d="M0 -110 V-124" stroke={C.ink} strokeWidth={5} />
      <g transform={`translate(0 -122) scale(${1 / f} ${f}) skewX(${Math.sin(t * 6) * 4})`}>
        <path d="M0 -76 C10 -48 26 -34 22 -16 C18 6 -18 6 -22 -16 C-26 -34 -6 -50 0 -76Z" fill="#ffc260" stroke="#fff0c0" strokeWidth={4} />
        <ellipse cy={-12} rx={9} ry={17} fill="#fffbe8" />
      </g>
    </g>
  );
};

/** Casa con familia en la ventana; base en (0,0), ancho ≈ 340, alto ≈ 390. off 0→1 apaga la ventana de arriba. */
const House: React.FC<{off: number}> = ({off}) => {
  const t = useT();
  const lit = '#ffc978';
  return (
    <g>
      <ellipse cy={-170} rx={260} ry={260} fill="url(#S07halo)" opacity={0.75} />
      <ellipse cy={2} rx={200} ry={18} fill="#000" opacity={0.45} />
      <path d="M80 -300 L80 -374 L122 -374 L122 -262Z" fill="#2d2040" stroke={C.glow} strokeWidth={3} />
      <path d="M-150 0 L-150 -224 L0 -340 L150 -224 L150 0Z" fill="#33244a" />
      <path d="M-176 -206 L0 -352 L176 -206 L158 -190 L0 -318 L-158 -190Z" fill="#150f24" stroke={C.glow} strokeWidth={4} strokeLinejoin="round" />
      {/* ventana del desván */}
      <circle cy={-242} r={36} fill="#1a1430" />
      <circle cy={-242} r={36} fill={lit} opacity={1 - off} />
      <path d="M-36 -242 H36 M0 -278 V-206" stroke="#150f24" strokeWidth={6} />
      {/* ventanal con familia */}
      <rect x={-124} y={-170} width={248} height={136} rx={8} fill={lit} opacity={0.94 + 0.06 * Math.sin(t * 2)} />
      <g fill={C.ink}>
        <circle cx={-66} cy={-128} r={23} /><path d="M-106 -34 C-104 -92 -90 -103 -66 -103 C-40 -103 -28 -88 -26 -34Z" />
        <circle cx={62} cy={-118} r={21} /><path d="M24 -34 C28 -82 38 -94 62 -94 C90 -94 98 -80 102 -34Z" />
        <path d="M42 -128 C38 -152 86 -152 84 -116 L92 -90 L70 -108 C56 -130 50 -122 42 -128Z" />
        <circle cx={0} cy={-90} r={17} /><path d="M-24 -34 C-22 -66 -14 -73 0 -73 C16 -73 24 -64 25 -34Z" />
      </g>
      <path d="M-124 -170 h248 v136 h-248Z M-42 -170 v136 M42 -170 v136" fill="none" stroke="#150f24" strokeWidth={6} />
      <rect x={-136} y={-36} width={272} height={14} rx={5} fill="#150f24" />
    </g>
  );
};

export const S07 = () => {
  const t = useT();
  const step = ramp(t, 41.1, 41.9);
  // tensión: sube en 41.1, se mantiene y vuelve a la calma
  const tense = ramp(t, 41.1, 41.7) * (1 - ramp(t, 42.55, 43.15));
  const sh = tense * Math.sin(t * 47);
  const fig: FigProps = {x: lerp(490, 550, step) - ramp(t, 42.6, 43.3) * 14, y: GROUND + 14, scale: 1.06, kind: 'a', walk: step > 0 && step < 1 ? step * Math.PI * 2 : undefined};
  const chest = chestOf(fig);
  const k1 = ramp(t, 37.15, 37.65, back), k2 = ramp(t, 38.05, 38.55, back), k3 = ramp(t, 39.15, 39.65, back);
  const fl = (i: number) => Math.sin(t * 1.5 + i * 2) * 7;
  const ring: P = [226 + tense * 30, 846 + fl(0)];
  const church: P = [424 + tense * 26, 512 + fl(1) * 0.6];
  const house: P = [850 - tense * 10, GROUND + 6];
  const pulse = 1 + 0.5 * ramp(t, 35.7, 36.0) * (1 - ramp(t, 36.1, 36.8));
  // hilo rojo: del pecho hacia arriba a la derecha, fuera de cuadro
  const sag = lerp(90, 4, tense);
  const red = curve(chest, [1140, 300], sag + Math.sin(t * 1.3) * 10 * (1 - tense), tense * 9, t);
  const cam = 1 + 0.045 * ramp(t, 34.4, 43.6, (x) => x);
  return (
    <>
      <Backdrop mood="night" glowX={540} glowY={900} glow={1} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs>
          <radialGradient id="S07halo"><stop offset="0" stopColor={C.glow} stopOpacity="0.5" /><stop offset="0.5" stopColor={C.ember} stopOpacity="0.16" /><stop offset="1" stopColor={C.ember} stopOpacity="0" /></radialGradient>
          <linearGradient id="S07gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffeeb8" /><stop offset="0.45" stopColor="#e9a94a" /><stop offset="0.7" stopColor="#ffdc8c" /><stop offset="1" stopColor="#a8682c" /></linearGradient>
          <linearGradient id="S07wax" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#b9a58c" /><stop offset="0.5" stopColor={C.bone} /><stop offset="1" stopColor="#d9b98c" /></linearGradient>
        </defs>
        <g transform={`translate(540 800) scale(${cam}) translate(-540 -800)`}>
          <circle cx={chest[0]} cy={chest[1] + 40} r={300} fill="url(#S07halo)" opacity={0.75 + 0.1 * Math.sin(t * 2)} />
          {Array.from({length: 24}, (_, i) => <circle key={i} cx={80 + rnd(i, 2) * 920} cy={1200 - ((rnd(i, 3) * 1000 + t * (12 + rnd(i) * 20)) % 1000)} r={1.5 + rnd(i, 4) * 2.5} fill={C.glow} opacity={0.2 + 0.3 * Math.sin(t * 2 + i) ** 2} />)}
          {k1 > 0 && <g transform={`translate(${ring[0] + sh * 6} ${ring[1]}) rotate(${tense * 11 + sh * 3}) scale(${k1 * 0.88})`}><Ring /></g>}
          {k2 > 0 && <g transform={`translate(${church[0] + sh * 5} ${church[1]}) rotate(${tense * 7 - sh * 2}) scale(${k2 * 0.88})`}><Chapel /></g>}
          {k3 > 0 && <g transform={`translate(${house[0] + sh * 5} ${house[1]}) rotate(${-tense * 4 + sh * 1.2}) scale(${k3 * 0.92})`}><House off={ramp(t, 41.75, 41.85)} /></g>}
          <Gold a={[chest[0] - 30, chest[1] + 22]} b={[ring[0] + 118, ring[1] + 4]} sag={lerp(75, 0, tense)} buzz={tense * 7} draw={ramp(t, 37.35, 37.9)} tense={tense} />
          <Gold a={[chest[0] - 52, chest[1] - 34]} b={[church[0] - 70, church[1] + 14]} sag={lerp(40, 0, tense)} buzz={tense * 7} draw={ramp(t, 38.25, 38.8)} tense={tense} />
          <Gold a={[chest[0] - 6, chest[1] + 86]} b={[house[0] - 146, house[1] - 120]} sag={lerp(80, 0, tense)} buzz={tense * 7} draw={ramp(t, 39.35, 39.9)} tense={tense} />
          <ellipse cx={fig.x} cy={GROUND + 14} rx={120} ry={14} fill="#000" opacity={0.5} />
          <Figure {...fig} />
          <ThreadPath d={red} width={8 * pulse} />
          <circle cx={chest[0]} cy={chest[1]} r={12 * pulse + Math.sin(t * 5) * 1.5} fill={C.thread} />
        </g>
      </svg>
    </>
  );
};
