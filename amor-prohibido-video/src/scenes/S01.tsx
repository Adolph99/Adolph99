import React from 'react';
import {Easing} from 'remotion';
import {Backdrop} from '../components/Backdrop';
import {ThreadPath} from '../components/Thread';
import {C, H, W, inn, lerp, out, ramp, rnd, useT} from '../theme';
import {Cajita, coilPoint} from './_Cajita';

const BX = 540, BY = 1180, Y = 510, BS = 0.85;

/** Puño que pellizca el hilo. Origen = punto donde sale el hilo; la mano apunta a +x y el brazo se va a -x. */
const Mano: React.FC = () => {
  const rim = (d: string, w = 4, o = 0.9) => <path d={d} fill="none" stroke={C.glow} strokeWidth={w} opacity={o} strokeLinecap="round" />;
  const skin = 'url(#S01skin)';
  return (
    <g>
      {/* manga y puño de la camisa */}
      <path d="M-226 -28 C-330 -48 -470 -44 -760 -30 L-760 290 C-520 236 -360 196 -228 158 Z" fill="url(#S01manga)" />
      {rim('M-236 -30 C-336 -48 -470 -44 -700 -32', 5, 0.75)}
      <path d="M-300 -10 C-330 40 -322 100 -296 150 M-390 -6 C-372 30 -372 60 -386 92" fill="none" stroke="#05030a" strokeWidth={6} opacity={0.7} strokeLinecap="round" />
      {/* muñeca y dorso */}
      <path d="M-236 -6 C-190 -22 -150 -62 -96 -58 C-70 -56 -52 -30 -58 0 L-52 150 C-70 184 -120 190 -150 170 C-178 150 -200 138 -236 136 Z" fill={skin} />
      {rim('M-228 -9 C-188 -24 -150 -62 -96 -58', 4)}
      <path d="M-236 -34 C-222 -38 -208 -36 -204 -26 C-190 30 -192 110 -206 158 C-212 168 -226 168 -240 164 C-220 100 -218 30 -236 -34 Z" fill="#b9aeb0" />
      <path d="M-218 -30 C-204 30 -206 110 -220 162" fill="none" stroke="#f5ecdc" strokeWidth={4} opacity={0.8} />
      {/* meñique, anular, corazón: de atrás hacia delante */}
      <path d="M-128 138 C-90 130 -54 132 -40 146 C-28 160 -36 182 -60 186 C-90 190 -122 182 -140 168 Z" fill={skin} />
      {rim('M-100 133 C-72 130 -48 135 -38 148 C-32 158 -34 172 -44 180', 3.5)}
      <path d="M-136 92 C-90 82 -30 84 -12 100 C4 118 -6 142 -34 144 C-72 146 -112 142 -144 134 Z" fill={skin} />
      {rim('M-96 85 C-60 82 -26 87 -12 100 C-2 112 -2 126 -14 137', 3.5)}
      <path d="M-140 44 C-90 32 -16 32 8 50 C26 68 16 94 -14 97 C-60 101 -110 96 -146 88 Z" fill={skin} />
      {rim('M-100 36 C-54 32 -10 35 8 50 C20 62 20 78 8 90')}
      {/* índice doblado */}
      <path d="M-142 -4 C-96 -20 -20 -14 14 4 C36 20 28 46 0 50 C-46 54 -104 48 -148 40 Z" fill={skin} />
      {rim('M-6 -8 C14 0 30 12 28 28 C27 40 16 48 2 49', 4.5)}
      {rim('M-118 45 C-80 50 -40 52 0 50', 2.5, 0.45)}
      {/* pulgar apretando el hilo */}
      <path d="M-186 -20 C-158 -66 -112 -92 -70 -84 C-46 -80 -34 -62 -12 -48 C14 -36 36 -22 30 -6 C24 10 0 8 -18 0 C-40 -10 -56 -16 -78 -12 C-104 -6 -118 16 -142 30 C-170 30 -194 8 -186 -20 Z" fill={skin} />
      {rim('M-180 -28 C-152 -68 -112 -90 -70 -83 C-46 -79 -34 -61 -12 -48 C12 -36 32 -24 31 -10', 5)}
      {rim('M29 -3 C22 9 0 8 -18 0 C-40 -10 -56 -16 -78 -12 C-102 -6 -116 12 -134 25', 3, 0.7)}
      <path d="M-4 -34 C10 -30 22 -22 24 -15 C14 -16 2 -21 -8 -28 Z" fill={C.glow} opacity={0.55} />
    </g>
  );
};

export const S01: React.FC = () => {
  const t = useT();
  const tug = ramp(t, 0.95, 1.3, out) * (1 - ramp(t, 1.62, 2.0));
  const rel = ramp(t, 2.0, 2.5, inn);           // las manos sueltan y salen
  const shake = tug * Math.sin(t * 71) * 3 + Math.max(0, 1 - t / 0.9) * Math.sin(t * 55) * 4;
  const spread = 14 * ramp(t, 0, 0.9) + 40 * tug + 460 * rel;
  const Lx = 336 - spread, Rx = 744 + spread;
  const buzz = lerp(6, 3, ramp(t, 0, 1.0, out)) + tug * 2;
  const flash = ramp(t, 1.05, 1.28, out) * (1 - ramp(t, 1.3, 1.85));
  const open = 1 - ramp(t, 2.68, 3.18, Easing.in(Easing.quad));
  const thud = Math.sin(ramp(t, 3.18, 3.42, n => n) * Math.PI) * 6;
  const glow = 0.18 + 0.3 * ramp(t, 2.3, 2.7) + 0.5 * ramp(t, 3.12, 3.4) + 0.05 * Math.sin(t * 4);

  // hilo: de tenso (entre las manos) a enrollado dentro de la caja
  const n = 150; const pts: string[] = [];
  const release = ramp(t, 2.0, 2.12);
  for (let i = 0; i <= n; i++) {
    const k = i / n; const env = 4 * k * (1 - k);
    const x0 = lerp(Lx + 460 * rel - 8, Rx - 460 * rel + 8, k);
    const y0 = Y + buzz * env * Math.sin(k * 46 + t * 107) * 0.45 * (1 - release) + buzz * env * Math.sin(t * 89) * 0.7 * (1 - release);
    const d = Math.abs(k - 0.5) * 2; // los extremos caen un poco después
    const f = ramp(t, 2.03 + (1 - d) * 0.05 + k * 0.1, 2.52 + k * 0.16, n2 => n2);
    const [cx, cy] = coilPoint(i, n);
    const x = lerp(x0, BX + cx * BS, Easing.out(Easing.quad)(f)) + Math.sin(k * 17 + t * 9) * 46 * Math.sin(f * Math.PI);
    const y = lerp(y0, BY + cy * BS, Easing.in(Easing.quad)(f)) + Math.sin(k * 25) * 26 * Math.sin(f * Math.PI);
    pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
  }
  const d = 'M' + pts.join('L');
  const width = 8.5 - 2.5 * tug;
  const tail = (x: number, s: number) => `M${x - s * 30} ${Y + 4} C${x - s * 70} ${Y + 90} ${x - s * 10} ${Y + 190} ${x - s * 44 + Math.sin(t * 3 + s) * 16} ${Y + 300}`;
  const cam = 1 + 0.05 * ramp(t, 0, 4.1, n2 => n2);

  const hand = (x: number, s: number) => (
    <g transform={`translate(${x} ${Y + shake * s + rel * 90}) scale(${s * 1.12} 1.12) rotate(${-7 + 16 * rel + tug * 2})`}><Mano /></g>
  );
  return (
    <>
      <Backdrop mood="night" glowY={620} glow={0.9 + flash * 0.5} />
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0}}>
        <defs>
          <linearGradient id="S01skin" x1="0" y1="0" x2="0.2" y2="1"><stop offset="0" stopColor="#8a4c52" /><stop offset="0.35" stopColor="#47263a" /><stop offset="1" stopColor="#160c1a" /></linearGradient>
          <linearGradient id="S01manga" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2c2341" /><stop offset="0.3" stopColor="#151022" /><stop offset="1" stopColor="#0b0914" /></linearGradient>
          <radialGradient id="S01halo"><stop offset="0" stopColor="#fff1d6" stopOpacity="0.95" /><stop offset="0.18" stopColor={C.glow} stopOpacity="0.55" /><stop offset="0.5" stopColor={C.thread} stopOpacity="0.2" /><stop offset="1" stopColor={C.thread} stopOpacity="0" /></radialGradient>
        </defs>
        <g transform={`translate(540 800) scale(${cam}) translate(-540 -800)`}>
          <ellipse cx={540} cy={Y} rx={430} ry={260} fill="url(#S01halo)" opacity={(0.2 + 0.06 * Math.sin(t * 6)) * (1 - ramp(t, 2.0, 2.6))} />
          <g transform={`translate(0 ${thud})`}>
            <Cajita x={BX} y={BY} scale={BS} open={open} glow={glow}>
              <g transform={`scale(${1 / BS}) translate(${-BX} ${-BY})`}><ThreadPath d={d} width={lerp(width, 6, ramp(t, 2.0, 2.6))} opacity={1 - ramp(t, 3.0, 3.18)} /></g>
            </Cajita>
          </g>
          {release < 1 && [-1, 1].map(v => <path key={v} d={`M${Lx} ${Y} Q540 ${Y + v * (buzz * 3 + 4)} ${Rx} ${Y}`} stroke={C.thread} strokeWidth={2.5} fill="none" opacity={0.45 * (1 - release)} />)}
          {rel < 1 && <ThreadPath d={tail(Lx, 1)} width={6} opacity={1 - release} />}
          {rel < 1 && <ThreadPath d={tail(Rx, -1)} width={6} opacity={1 - release} />}
          {rel < 1 && hand(Lx, 1)}
          {rel < 1 && hand(Rx, -1)}
          {/* el hilo sigue entero sobre el destello */}
          {flash > 0 && <ThreadPath d={d} width={width} />}
          {/* fibras que saltan: parece que se rompe */}
          {tug > 0.05 && Array.from({length: 12}, (_, i) => {
            const x = 540 + (rnd(i, 1) - 0.5) * 120, s = i % 2 ? 1 : -1, len = (26 + rnd(i, 2) * 52) * tug;
            const j = Math.sin(t * 40 + i) * 6;
            return <path key={i} d={`M${x} ${Y} q${len * 0.3} ${s * len * 0.2} ${len * (rnd(i, 3) - 0.3) + j} ${s * len}`} stroke={i % 3 ? C.thread : '#ffb3a0'} strokeWidth={2.6} fill="none" strokeLinecap="round" opacity={tug} />;
          })}
          {flash > 0 && (
            <g opacity={flash}>
              <ellipse cx={540} cy={Y} rx={170} ry={170} fill="url(#S01halo)" />
              <ellipse cx={540} cy={Y} rx={216 * flash} ry={3} fill="#fff1d6" opacity={0.6} />
              <ellipse cx={540} cy={Y} rx={4} ry={114 * flash} fill="#fff1d6" opacity={0.8} />
              {Array.from({length: 16}, (_, i) => {
                const a = (i / 16) * Math.PI * 2 + 0.2, r0 = 36 + ramp(t, 1.1, 1.8, out) * 76, r1 = r0 + 18 + rnd(i) * 36;
                return <line key={i} x1={540 + Math.cos(a) * r0} y1={Y + Math.sin(a) * r0} x2={540 + Math.cos(a) * r1} y2={Y + Math.sin(a) * r1} stroke={C.glow} strokeWidth={4} strokeLinecap="round" />;
              })}
            </g>
          )}
        </g>
      </svg>
    </>
  );
};
