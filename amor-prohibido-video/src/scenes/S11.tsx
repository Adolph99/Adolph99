import React from 'react';
import {Backdrop} from '../components/Backdrop';
import {Figure} from '../components/Figure';
import {ThreadPath} from '../components/Thread';
import {C, GROUND, H, W, lerp, ramp, rnd, useT} from '../theme';
import {Seated} from './_ag3Seated';

const FLOOR = GROUND + 14;

/** Dos velas: una intacta con mecha de hilo rojo, otra consumida. */
const Candles: React.FC = () => {
  const t = useT();
  const shine = ramp(t, 66.25, 66.95);
  const body = 'M575 1100 L575 500 Q575 472 668 470 Q760 472 760 500 L760 1100 Q668 1126 575 1100Z';
  const wick = `M668 486 C668 440 640 420 652 385 C664 350 712 362 700 396 C688 428 650 398 676 350 C720 ${275 + Math.sin(t * 2) * 8} 880 330 1140 ${235 + Math.sin(t * 1.4) * 14}`;
  return (
    <g>
      <ellipse cx={668} cy={640} rx={360} ry={520} fill="url(#S11warm)" opacity={0.75 + 0.08 * Math.sin(t * 2) + shine * (1 - shine)} />
      <ellipse cx={540} cy={1118} rx={470} ry={52} fill="#3a2a46" />
      <path d="M70 1118 Q80 1170 540 1172 Q1000 1170 1010 1118 Q990 1158 540 1160 Q90 1158 70 1118Z" fill="#241a30" />
      <path d="M70 1118 A470 52 0 0 1 1010 1118" stroke={C.glow} strokeWidth={3} fill="none" opacity={0.5} />
      <ellipse cx={680} cy={1110} rx={150} ry={20} fill="#000" opacity={0.4} />
      <path d={body} fill="url(#S11wax)" />
      <ellipse cx={668} cy={492} rx={92} ry={21} fill="#fff6e2" />
      <ellipse cx={668} cy={492} rx={64} ry={12} fill="#e8d6b6" />
      <path d="M756 512 V1094" stroke={C.glow} strokeWidth={5} strokeLinecap="round" />
      <clipPath id="S11body"><path d={body} /></clipPath>
      <g clipPath="url(#S11body)"><path d={`M540 ${lerp(1250, 420, shine)} l260 -130`} stroke="#fff" strokeWidth={34} opacity={0.38 * Math.sin(Math.PI * shine)} /></g>
      {/* vela consumida */}
      <path d="M190 1128 C200 1098 236 1104 246 1080 C262 1050 240 990 262 955 C270 930 290 958 304 944 C318 922 336 966 356 950 C374 930 396 940 396 968 C392 1000 420 1010 412 1040 C404 1064 394 1044 396 1076 C410 1104 456 1096 474 1124 C440 1148 230 1150 190 1128Z" fill="url(#S11old)" />
      <ellipse cx={328} cy={962} rx={52} ry={13} fill="#6d5648" />
      <path d="M270 968 q-6 60 8 84 q14 8 14 -14 q-6 -28 2 -62 M372 970 q10 40 -2 58" stroke="#e6d3b0" strokeWidth={13} fill="none" strokeLinecap="round" />
      <path d="M328 962 q-2 -22 12 -34" stroke={C.ink} strokeWidth={7} fill="none" strokeLinecap="round" />
      <path d={`M340 922 C${300 + Math.sin(t * 2) * 26} 860 ${382 + Math.sin(t * 2.6) * 22} 820 ${336 + Math.sin(t * 1.7) * 30} 730`} stroke={C.boneDim} strokeWidth={6} fill="none" strokeLinecap="round" opacity={0.35} />
      <ThreadPath d={wick} width={8} />
    </g>
  );
};

/** Discusión. k = segundos desde que entra. */
const Fight: React.FC<{k: number}> = ({k}) => {
  const shake = (i: number) => Math.sin(k * 26 + i * 2) * Math.max(0.25, 1 - k);
  const j = Math.floor(k * 10);
  const scribble = (cx: number, cy: number, s: number) => 'M' + Array.from({length: 24}, (_, i) => {
    const a = i * 2.4, r = i % 2 ? 1 : 0.45 + rnd(i, s + j) * 0.3;
    return `${(cx + Math.cos(a) * 130 * r).toFixed(0)},${(cy + Math.sin(a) * 82 * r).toFixed(0)}`;
  }).join('L');
  return (
    <g>
      <g transform={`rotate(${6 + shake(0) * 2} 250 ${FLOOR})`}><Figure x={250} y={FLOOR} scale={1.14} kind="a" arm={1.32 + shake(1) * 0.12} /></g>
      <g transform={`rotate(${-6 - shake(1) * 2} 830 ${FLOOR})`}><Figure x={830} y={FLOOR} scale={1.1} kind="b" flip arm={0.5 + shake(2) * 0.2} /></g>
      {[[285, 375, 1], [795, 395, 9]].map(([x, y, s], i) => (
        <path key={i} d={scribble(x + shake(i) * 8, y, s)} fill="none" stroke={i ? '#ffd29a' : '#ff8a4c'} strokeWidth={10} strokeLinejoin="round" strokeLinecap="round" />
      ))}
      <path d={`M556 ${440 + shake(3) * 10} L510 545 L556 535 L520 640`} fill="none" stroke="#fff0c4" strokeWidth={13} strokeLinejoin="miter" />
    </g>
  );
};

/** Sofá, espaldas, aburrimiento y luz de pantalla. */
const Bored: React.FC = () => {
  const t = useT();
  const fl = 0.7 + 0.3 * rnd(Math.floor(t * 9), 5);
  return (
    <g>
      <path d="M1080 540 L660 730 L660 930 L1080 1150Z" fill="url(#S11tv)" opacity={fl} />
      <ellipse cx={540} cy={1192} rx={480} ry={22} fill="#000" opacity={0.45} />
      <path d="M130 1000 V760 Q130 700 200 700 H880 Q950 700 950 760 V1000Z" fill="#6c4670" />
      <path d="M160 760 Q160 728 200 728 H880 Q920 728 920 760" stroke={C.glow} strokeWidth={4} fill="none" opacity={0.5} />
      <path d="M540 730 V980" stroke="#4d3055" strokeWidth={6} />
      <rect x={110} y={975} width={860} height={140} rx={34} fill="#573760" />
      <path d="M150 978 H930" stroke="#9a6b98" strokeWidth={6} strokeLinecap="round" />
      {[78, 892].map((x) => <rect key={x} x={x} y={880} width={110} height={265} rx={48} fill="#7a5080" />)}
      <path d="M200 1112 v70 M880 1112 v70" stroke="#2a1a30" strokeWidth={26} />
      {/* móvil */}
      <g transform="translate(425 978) scale(-1.28 1.28)">
        <Seated kind="a" elbow={[20, -90]} hand={[88, -112]} bow={17} rim="#bfe0ff" />
        <path d="M84 -116 L112 -160" stroke="#dff0ff" strokeWidth={13} strokeLinecap="round" />
        <circle cx={90} cy={-160} r={80} fill="url(#S11phone)" opacity={fl} />
      </g>
      {/* mentón en la mano, mirando la tele */}
      <g transform={`translate(655 978) scale(1.24 ${1.24 + 0.012 * Math.sin(t * 2)})`}>
        <Seated kind="b" elbow={[84, -68]} hand={[36, -218]} bow={9} rim="#bfe0ff" />
      </g>
    </g>
  );
};

/** Taza rota entre dos figuras cabizbajas. */
const Broken: React.FC<{k: number}> = ({k}) => {
  const fall = 1 - ramp(k, 0, 0.2);
  const piece = {fill: 'url(#S11cup)', stroke: C.ink, strokeWidth: 5, strokeLinejoin: 'round' as const};
  return (
    <g>
      <Figure x={180} y={FLOOR - 40} scale={1.02} kind="a" bow={0.9} />
      <Figure x={900} y={FLOOR - 40} scale={0.98} kind="b" flip bow={0.9} />
      <path d="M270 1150 C300 1105 420 1128 520 1118 C640 1096 760 1110 800 1146 C860 1172 700 1196 620 1186 C520 1212 300 1192 270 1150Z" fill="#7a4632" />
      <g transform={`translate(0 ${-fall * 190})`}>
        {/* mitad izquierda, volcada */}
        <g transform={`translate(415 1040) rotate(${-38 - fall * 20})`}>
          <path d="M-105 -120 L45 -120 L10 -62 L58 -30 L14 20 L44 108 L-42 108 C-96 80 -112 0 -105 -120Z" {...piece} />
          <path d="M-105 -120 Q-30 -146 45 -120 Q-30 -98 -105 -120Z" fill="#5a3428" stroke={C.bone} strokeWidth={8} />
          <path d="M-90 -64 Q-50 -48 -6 -54" stroke={C.thread} strokeWidth={14} fill="none" />
        </g>
        {/* mitad derecha con asa */}
        <g transform={`translate(678 1076) rotate(${34 + fall * 25})`}>
          <path d="M82 -68 C160 -82 162 34 66 44" stroke={C.bone} strokeWidth={28} fill="none" />
          <path d="M-42 -112 L96 -112 C100 -4 80 66 30 96 L-52 96 L-20 30 L-62 -6 L-18 -50Z" {...piece} />
          <path d="M-20 -58 Q30 -44 94 -52" stroke={C.thread} strokeWidth={14} fill="none" />
        </g>
        <path d="M520 1120 L556 1052 L590 1128Z M338 1162 L372 1136 L392 1174Z M756 1178 L786 1146 L816 1170Z M548 1180 L574 1158 L596 1186Z" {...piece} strokeWidth={4} />
      </g>
      <path d="M540 1000 L540 945 M488 1010 L456 962 M596 1008 L630 958" stroke={C.glow} strokeWidth={9} strokeLinecap="round" opacity={ramp(k, 0.15, 0.25) * (1 - ramp(k, 0.5, 0.8))} />
    </g>
  );
};

/** Viñeta: entra con corte, el hilo la tacha y queda en contorno fantasma. */
const Vignette: React.FC<{from: number; to: number; children: React.ReactNode}> = ({from, to, children}) => {
  const t = useT();
  if (t < from || t >= to + 0.15) return null;
  const k = t - from;
  const inK = ramp(k, 0, 0.15);
  const ghost = ramp(k, 0.82, 1.12);
  const s = lerp(1.1, 1, inK) + k * 0.018;
  return (
    <g opacity={inK * (1 - ramp(t, to, to + 0.15))}>
      <ellipse cx={540} cy={760} rx={620} ry={600} fill="url(#S11back)" opacity={1 - ghost * 0.65} />
      <g transform={`translate(540 800) scale(${s}) translate(-540 -800)`}>
        <g opacity={1 - ghost * 0.93}>{children}</g>
        {ghost > 0 && <g opacity={ghost * 0.7} filter="url(#S11ghost)">{children}</g>}
      </g>
      <ThreadPath d="M80 1040 C260 1000 420 800 560 740 C720 670 860 520 1005 400" width={15} draw={ramp(k, 0.6, 0.82)} />
    </g>
  );
};

export const S11 = () => {
  const t = useT();
  return (
    <>
      <Backdrop mood="void" glow={0.7} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <defs>
          <radialGradient id="S11warm"><stop offset="0" stopColor={C.glow} stopOpacity="0.42" /><stop offset="0.55" stopColor={C.ember} stopOpacity="0.13" /><stop offset="1" stopColor={C.ember} stopOpacity="0" /></radialGradient>
          <radialGradient id="S11back"><stop offset="0" stopColor="#e9a27a" stopOpacity="0.9" /><stop offset="0.45" stopColor={C.rose} stopOpacity="0.55" /><stop offset="1" stopColor={C.plum} stopOpacity="0" /></radialGradient>
          <radialGradient id="S11phone"><stop offset="0" stopColor="#cfe8ff" stopOpacity="0.55" /><stop offset="1" stopColor="#cfe8ff" stopOpacity="0" /></radialGradient>
          <linearGradient id="S11tv" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stopColor="#bfe0ff" stopOpacity="0.75" /><stop offset="1" stopColor="#bfe0ff" stopOpacity="0.05" /></linearGradient>
          <linearGradient id="S11wax" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#8d7a78" /><stop offset="0.55" stopColor={C.bone} /><stop offset="1" stopColor="#d8b48e" /></linearGradient>
          <linearGradient id="S11old" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#6e5c60" /><stop offset="0.6" stopColor="#cdb99c" /><stop offset="1" stopColor="#a8856c" /></linearGradient>
          <linearGradient id="S11cup" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#fffaf0" /><stop offset="1" stopColor="#b89c94" /></linearGradient>
          <filter id="S11ghost" filterUnits="userSpaceOnUse" x="0" y="150" width="1080" height="1100">
            <feMorphology in="SourceAlpha" operator="dilate" radius="4" result="d" />
            <feComposite in="d" in2="SourceAlpha" operator="out" result="o" />
            <feFlood floodColor={C.boneDim} />
            <feComposite in2="o" operator="in" />
          </filter>
        </defs>
        {t < 67.55 && (
          <g opacity={1 - ramp(t, 67.4, 67.55)}>
            <g transform={`translate(540 800) scale(${1 + 0.05 * ramp(t, 65, 67.5, (x) => x)}) translate(-540 -800)`}><Candles /></g>
          </g>
        )}
        <Vignette from={67.4} to={69.4}><Fight k={t - 67.4} /></Vignette>
        <Vignette from={69.4} to={70.85}><Bored /></Vignette>
        <Vignette from={70.85} to={73}><Broken k={t - 70.85} /></Vignette>
      </svg>
    </>
  );
};
