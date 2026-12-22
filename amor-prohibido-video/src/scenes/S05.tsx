import React from 'react';
import {Backdrop} from '../components/Backdrop';
import {Figure} from '../components/Figure';
import {ThreadPath} from '../components/Thread';
import {C, H, W, ramp, rnd, useT} from '../theme';
import {HEART} from './_ag2Common';

const PW = 286, PH = 440, IW = 256, IH = 344, CW = 272;
const ropeY = (x: number) => { const u = (((x % 1080) + 1080) % 1080) / 1080; return 450 + 4 * u * (1 - u) * 90; };

const Embrace = () => (
  <g>
    <rect width={CW} height={IH} fill="url(#S05dusk)" />
    <circle cx={136} cy={200} r={74} fill="#ffd29a" />
    <path d="M0 268 Q70 246 140 262 T272 254 V344 H0 Z" fill="#3a2038" />
    <Figure x={113} y={318} scale={0.47} kind="a" arm={0.45} rim="#ffd29a" />
    <Figure x={160} y={318} scale={0.45} kind="b" flip arm={0.5} rim="#ffd29a" />
    <path d={HEART} transform="translate(137 52) scale(17)" fill="#ff4b45" />
  </g>
);
const Coffee: React.FC<{t: number}> = ({t}) => (
  <g>
    <rect width={CW} height={IH} fill="#3b2440" />
    <rect x={28} y={24} width={216} height={188} rx={108} fill="url(#S05dusk)" />
    <path d="M136 24 V212 M28 128 H244" stroke="#2a1830" strokeWidth={9} />
    <ellipse cx={136} cy={300} rx={170} ry={62} fill="#1d1020" />
    <ellipse cx={136} cy={290} rx={170} ry={56} fill="#6b3f3a" />
    {[76, 196].map((x, i) => (
      <g key={x} transform={`translate(${x} 0)`}>
        <ellipse cy={300} rx={54} ry={13} fill="#d9c6b8" />
        <path d="M-36 244 C-34 290 -22 298 0 298 C22 298 34 290 36 244 Z" fill="#f5ecdc" />
        <path d={i ? 'M33 252 C62 250 60 282 28 282' : 'M-33 252 C-62 250 -60 282 -28 282'} stroke="#f5ecdc" strokeWidth={8} fill="none" />
        <ellipse cy={244} rx={36} ry={8} fill="#4a2420" />
        {[-12, 12].map((dx) => <path key={dx} d={`M${dx} 232 q${-12 + 6 * Math.sin(t * 2 + dx)} -22 0 -40 t${4 * Math.sin(t * 1.7 + i)} -40`} stroke="#ffe9cc" strokeWidth={5} fill="none" opacity={0.6} strokeLinecap="round" />)}
      </g>
    ))}
    <path d={HEART} transform={`translate(136 ${150 + 4 * Math.sin(t * 2)}) scale(19)`} fill="#ff4b45" />
  </g>
);
const Road: React.FC<{t: number}> = ({t}) => (
  <g>
    <rect width={CW} height={IH} fill="url(#S05dusk)" />
    <circle cx={136} cy={176} r={58} fill="#ffe0ac" />
    <path d="M0 196 L60 150 L112 192 L170 182 L220 138 L272 184 V344 H0 Z" fill="#5b3a66" />
    <path d="M0 194 H272 V344 H0 Z" fill="#2e1c38" />
    <path d="M122 194 L150 194 L270 344 L2 344 Z" fill="#17101f" />
    {[0, 1, 2].map((i) => { const k = ((t * 0.7 + i / 3) % 1) ** 2; return <path key={i} d={`M136 ${198 + k * 146} l0 ${5 + k * 30}`} stroke="#ffd29a" strokeWidth={2 + k * 7} />; })}
    <g transform={`translate(136 ${286 + Math.sin(t * 9) * 1.2})`}>
      <path d="M-54 -20 C-48 -68 -36 -78 0 -78 C36 -78 48 -68 54 -20 Z" fill="#a81f2d" />
      <path d="M-42 -26 C-38 -62 -28 -68 0 -68 C28 -68 38 -62 42 -26 Z" fill="#ffc58a" />
      <path d="M-30 -26 C-30 -40 -26 -42 -23 -44 C-34 -64 -4 -66 -12 -44 C-6 -42 -4 -36 -4 -26 Z M4 -26 C6 -36 8 -42 14 -44 C2 -52 8 -66 20 -64 C36 -62 34 -46 36 -26 Z" fill="#0b0914" />
      <rect x={-70} y={-26} width={140} height={48} rx={18} fill="#c92f3d" />
      <path d="M-60 -24 H60" stroke="#ff9d80" strokeWidth={4} />
      {[-48, 48].map((x) => <circle key={x} cx={x} cy={-4} r={9} fill="#ffd29a" />)}
      {[-58, 36].map((x) => <rect key={x} x={x} y={18} width={22} height={22} rx={7} fill="#0b0914" />)}
    </g>
  </g>
);
const House = () => <path d="M46 176 L136 92 L226 176 M66 160 V282 H206 V160 M118 282 V222 H154 V282 M82 190 H108 V216 H82 Z M164 190 H190 V216 H164 Z M180 134 V104 H200 V152" />;
const Rings = () => (
  <g>
    <circle cx={104} cy={206} r={58} /><circle cx={104} cy={206} r={44} />
    <circle cx={172} cy={206} r={58} /><circle cx={172} cy={206} r={44} />
    <path d="M90 148 L76 128 L90 112 H118 L132 128 L118 148 M76 128 H132" />
  </g>
);
const Family = () => (
  <g>
    <circle cx={70} cy={104} r={25} /><path d="M32 290 C32 190 40 142 70 140 C96 140 106 164 110 196 L124 214" />
    <circle cx={204} cy={112} r={24} /><path d="M240 290 C236 210 232 146 204 146 C178 146 168 170 164 196 L150 214" />
    <circle cx={137} cy={186} r={20} /><path d="M112 290 C114 232 122 212 137 212 C152 212 160 232 162 290 M124 228 L124 214 M150 228 L150 214" />
  </g>
);

const Photo: React.FC<{x: number; i: number; t: number; blank?: number; children: React.ReactNode}> = ({x, i, t, blank = 0, children}) => {
  const y = ropeY(x) + (i === 1 ? 6 : 0);
  const rot = Math.sin(t * 1.4 + i * 0.5) * 1.5;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot})`}>
      <rect x={-PW / 2 + 12} y={34} width={PW} height={PH} rx={8} fill="#000" opacity={0.32} />
      <rect x={-PW / 2} y={18} width={PW} height={PH} rx={8} fill={C.bone} />
      <g transform={`translate(${-IW / 2} 34)`}>
        <svg width={IW} height={IH} viewBox={`${(CW - IW) / 2} 0 ${IW} ${IH}`} overflow="hidden">{children}</svg>
        <rect width={IW} height={IH} fill="#100c1c" opacity={blank} />
      </g>
      <path d={HEART} transform="translate(0 420) scale(15)" fill="none" stroke={C.threadDeep} strokeWidth={0.14} opacity={0.75 * (1 - blank)} />
      {/* pinza */}
      <path d="M-15 -28 C-15 -36 15 -36 15 -28 L11 50 C8 56 -8 56 -11 50 Z" fill="#b9814e" stroke="#ffd29a" strokeWidth={3} />
      <path d="M0 -30 V50" stroke="#6b4228" strokeWidth={3} />
      <circle cy={4} r={7} fill="#6b4228" />
    </g>
  );
};

export const S05: React.FC = () => {
  const t = useT();
  const pan = ramp(t, 22.8, 23.65);
  const cam = 1 + 0.012 * ramp(t, 19.9, 22.8, (x) => x) + 0.013 * ramp(t, 23.6, 28.2, (x) => x);
  const xs = [220, 540, 860];
  const rope = [0, 1].map((k) => `M${k * 1080} 450 Q${k * 1080 + 540} 630 ${k * 1080 + 1080} 450`).join(' ');
  const contents = [<Embrace key="e" />, <Coffee key="c" t={t} />, <Road key="r" t={t} />];
  const voids = [<House key="h" />, <Rings key="r" />, <Family key="f" />];
  return (
    <>
      <Backdrop mood="dusk" ground={false} glowY={900} glow={1 - 0.7 * pan} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs>
          <linearGradient id="S05dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#4a3468" /><stop offset="0.45" stopColor="#c25f68" /><stop offset="0.75" stopColor="#f4a064" /><stop offset="1" stopColor="#ffd29a" /></linearGradient>
          <linearGradient id="S05empty" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2b2548" /><stop offset="1" stopColor="#14101f" /></linearGradient>
          <linearGradient id="S05floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0e0a18" stopOpacity="0" /><stop offset="0.36" stopColor="#0e0a18" stopOpacity="0.92" /><stop offset="1" stopColor="#0e0a18" /></linearGradient>
          <linearGradient id="S05veil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0c0d1d" stopOpacity="0.7" /><stop offset="0.6" stopColor="#0c0d1d" stopOpacity="0.78" /><stop offset="1" stopColor="#0c0d1d" stopOpacity="0.97" /></linearGradient>
        </defs>
        <rect width={W} height={H} fill="url(#S05veil)" opacity={pan} />
        <rect y={900} width={W} height={1020} fill="url(#S05floor)" />
        <g transform={`translate(540 760) scale(${cam}) translate(-540 -760)`}>
          <g transform={`translate(${-1080 * pan} 0)`}>
            <ThreadPath d={`M-60 430 L0 450 ${rope.replace('M0 450 ', '')} L2220 430`.replace(' M1080 450', '')} width={7} />
            {pan < 1 && xs.map((x, i) => (
              <Photo key={x} x={x} i={i} t={t}>
                <g transform={`translate(136 172) scale(${1 + 0.06 * ramp(t, 20.2 + i * 0.6, 23.4)}) translate(-136 -172)`}>{contents[i]}</g>
              </Photo>
            ))}
            {pan > 0 && xs.map((x, i) => {
              const e = ramp(t, 25.15 + i * 0.4, 25.9 + i * 0.4);
              return (
                <Photo key={x} x={x + 1080} i={i} t={t}>
                  <rect width={CW} height={IH} fill="url(#S05empty)" />
                  <g fill="none" stroke="#cfc3e8" strokeWidth={4.5} strokeDasharray="3 11" strokeDashoffset={-t * 9} strokeLinecap="round" strokeLinejoin="round" opacity={0.85 * (1 - e)}>{voids[i]}</g>
                  <rect width={CW} height={IH} fill="#0b0914" opacity={e} />
                  {e > 0 && e < 1 && Array.from({length: 16}, (_, j) => (
                    <circle key={j} cx={50 + rnd(j, i) * 180 + e * 20} cy={100 + rnd(j, i + 9) * 180 - e * (40 + rnd(j) * 80)} r={2 + rnd(j, 3) * 3} fill="#cfc3e8" opacity={Math.sin(e * Math.PI)} />
                  ))}
                </Photo>
              );
            })}
          </g>
        </g>
        {Array.from({length: 22}, (_, i) => (
          <circle key={i} cx={60 + rnd(i, 1) * 960} cy={1000 + ((rnd(i, 2) * 240 - t * (8 + rnd(i) * 14)) % 240 + 240) % 240} r={1.5 + rnd(i, 3) * 3} fill={C.glow} opacity={(0.15 + 0.3 * Math.sin(t * 2 + i) ** 2) * (1 - 0.6 * pan)} />
        ))}
      </svg>
    </>
  );
};
