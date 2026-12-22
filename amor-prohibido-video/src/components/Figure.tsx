import React from 'react';
import {C, lerp, useT} from '../theme';

/** Silueta de persona (dentro de un <svg>). x,y = centro de los pies. Altura ≈ 595·scale. Mira a la derecha; flip = mira a la izquierda.
 *  kind 'a' pelo corto y sobretodo · 'b' melena y abrigo entallado. arm 0 (caída) → 1 (extendida al frente).
 *  walk = fase en radianes (undefined = quieto). bow 0→1 cabeza agachada. rim = color de la luz de contorno.
 *  Pecho (nudo del hilo): usar chestOf(); mano extendida: handOf(). */
export type FigProps = {x: number; y: number; scale?: number; flip?: boolean; kind?: 'a' | 'b'; arm?: number; walk?: number; bow?: number; fill?: string; rim?: string; opacity?: number};
type P = [number, number];

const HIP = -212, THIGH = 100, SHIN = 100, ANKLE = 13;
const legPose = (phase: number | undefined, side: number) => {
  const th = phase === undefined ? side * 0.045 : 0.44 * Math.sin(phase) + 0.05;
  const kn = phase === undefined ? 0.03 : 0.1 + 0.8 * Math.max(0, Math.cos(phase)) ** 1.5;
  const h: P = [side * 5, HIP];
  const k: P = [h[0] + Math.sin(th) * THIGH, h[1] + Math.cos(th) * THIGH];
  const sh = th - kn;
  const a: P = [k[0] + Math.sin(sh) * SHIN, k[1] + Math.cos(sh) * SHIN];
  const pitch = phase === undefined ? 0 : sh < 0 ? -sh * 0.75 : -sh * 0.5; // punta abajo atrás, talón delante
  return {h, k, a, pitch};
};
const legs = (walk?: number) => [legPose(walk === undefined ? undefined : walk + Math.PI, -1), legPose(walk, 1)];
/** Desplazamiento vertical para que el pie de apoyo pise siempre el suelo. */
const bobOf = (walk?: number) => (walk === undefined ? 0 : -(Math.max(...legs(walk).map((l) => l.a[1])) + ANKLE));
const armAngle = (arm: number, walk?: number) => lerp(1.42, 0.02, arm) - (walk === undefined ? 0 : (1 - arm) * 0.36 * Math.sin(walk + Math.PI));
const hand = (g: number): P => [4 + Math.cos(g) * 168, -424 + Math.sin(g) * 178];
export const chestOf = (f: FigProps): P => {const s = f.scale ?? 1; return [f.x + (f.flip ? -1 : 1) * 16 * s, f.y + (bobOf(f.walk) - 392) * s];};
export const handOf = (f: FigProps): P => {const s = f.scale ?? 1; const [hx, hy] = hand(armAngle(f.arm ?? 0, f.walk)); return [f.x + (f.flip ? -1 : 1) * hx * s, f.y + (hy + bobOf(f.walk)) * s];};

/** Segmento cónico entre dos articulaciones, con extremos redondos. */
const limb = (p: P, q: P, r1: number, r2: number) => {
  const a = Math.atan2(q[1] - p[1], q[0] - p[0]); const nx = -Math.sin(a), ny = Math.cos(a);
  const f = (n: number) => n.toFixed(1);
  return `M${f(p[0] + nx * r1)} ${f(p[1] + ny * r1)}L${f(q[0] + nx * r2)} ${f(q[1] + ny * r2)}A${r2} ${r2} 0 0 0 ${f(q[0] - nx * r2)} ${f(q[1] - ny * r2)}L${f(p[0] - nx * r1)} ${f(p[1] - ny * r1)}A${r1} ${r1} 0 0 0 ${f(p[0] + nx * r1)} ${f(p[1] + ny * r1)}Z`;
};
/** Línea de luz sobre el borde superior/delantero de un segmento. */
const edge = (p: P, q: P, r1: number, r2: number, side: number) => {
  const a = Math.atan2(q[1] - p[1], q[0] - p[0]); const nx = Math.sin(a) * side, ny = -Math.cos(a) * side;
  return `M${p[0] + nx * r1} ${p[1] + ny * r1}L${q[0] + nx * r2} ${q[1] + ny * r2}`;
};

const FACE_LINE = 'M19 -581 C28 -577 33 -567 33 -558 C32 -554 30 -551 30.5 -548 C33 -543 40 -537 43 -533 C43.5 -530 39 -529 35 -528.5 C36 -526 39.5 -525 38.5 -522.5 C38 -521 35 -520.5 34.5 -520 C36 -519 38 -517 36.5 -515 C35 -513 32.5 -512.5 32.5 -510.5 C34.5 -507 34 -501 29 -498.5';
const HEAD = `${FACE_LINE} C23 -496 14 -498 8 -500 C7 -490 9 -480 15 -462 L-27 -458 C-22 -480 -19 -494 -21 -506 C-36 -520 -40 -545 -32 -565 C-22 -588 4 -590 19 -581 Z`;
const HAIR_A = 'M34 -562 C40 -573 37 -588 24 -596 C16 -602 6 -600 -2 -603 C-16 -603 -30 -594 -35 -582 C-43 -568 -42 -546 -35 -530 C-32 -521 -28 -513 -21 -506 C-17 -511 -13 -518 -12 -527 L-9 -540 C-4 -542 -4 -548 -6 -551 C-1 -561 8 -568 18 -570 C25 -571 31 -568 34 -562 Z';

export const Figure: React.FC<FigProps> = ({x, y, scale = 1, flip, kind = 'a', arm = 0, walk, bow = 0, fill = C.ink, rim = C.glow, opacity = 1}) => {
  const t = useT();
  const id = React.useId().replace(/:/g, '');
  const A = kind === 'a';
  const sw = walk === undefined ? 0 : Math.sin(walk);
  const br = Math.sin(t * 1.7 + (A ? 0 : 1.3)); // respiración
  const w = sw * 9; const hem = Math.sin(t * 1.2) * 1.5;
  const [back, front] = legs(walk);
  const g = armAngle(arm, walk); const H = hand(g);
  const sh: P = [-3, -438]; const el: P = [3 + Math.cos(g + 0.16) * 84, -430 + Math.sin(g + 0.16) * 88];
  const cuff: P = [H[0] - Math.cos(g) * 24, H[1] - Math.sin(g) * 24];
  const g2 = walk === undefined ? 1.5 : 1.5 - 0.4 * sw; // brazo de atrás, en contrafase
  const H2: P = [Math.cos(g2) * 165 - 4, -432 + Math.sin(g2) * 172]; const el2: P = [-6 + Math.cos(g2 + 0.18) * 84, -432 + Math.sin(g2 + 0.18) * 88];
  const coat = A
    ? `M-26 -472 C-48 -466 -58 -446 ${-58 - br * 0.6} -412 C-58 -372 -50 -334 -52 -292 C-54 -252 -60 -216 ${-65 - Math.abs(w) - hem} -176 Q-6 -160 ${54 + Math.abs(w) * 0.8} -178 C52 -224 46 -270 46 -310 C46 -350 ${53 + br} -385 ${49 + br} -420 C47 -446 34 -464 14 -472 Z`
    : `M-19 -470 C-39 -462 -46 -442 -44 -414 C-42 -386 -31 -366 -31 -342 C-33 -308 -58 -248 ${-76 - Math.abs(w) - hem} -160 Q-34 -146 -4 -150 Q34 -142 ${70 + Math.abs(w) * 0.8 + hem} -162 C56 -228 36 -300 31 -342 C33 -362 ${44 + br} -380 ${43 + br} -408 C41 -436 31 -460 12 -470 Z`;
  const front_ = A
    ? `M20 -468 C38 -462 47 -446 ${49 + br} -420 C${53 + br} -385 46 -350 46 -310 C46 -270 52 -224 ${54 + Math.abs(w) * 0.8} -180`
    : `M16 -467 C32 -460 41 -436 ${43 + br} -408 C${44 + br} -380 33 -362 31 -342 C36 -300 56 -228 ${70 + Math.abs(w) * 0.8 + hem} -164`;
  const folds = A
    ? ['M10 -462 C18 -430 20 -400 18 -360 L22 -176', 'M-28 -330 C-32 -280 -36 -230 -40 -180', 'M2 -300 C0 -260 -4 -220 -6 -172', 'M10 -462 L24 -424 L17 -408']
    : ['M-22 -330 C-32 -280 -44 -220 -54 -166', 'M-4 -330 C-8 -270 -14 -210 -20 -156', 'M13 -330 C20 -270 28 -210 36 -158', 'M8 -462 L20 -420 L12 -398 L14 -350'];
  const shoe = (l: typeof back, k: number) => (
    <g key={k} transform={`translate(${l.a[0]} ${l.a[1]}) rotate(${(l.pitch * 180) / Math.PI})`}>
      <path d={A ? 'M-13 -10 C-15 0 -16 8 -15 13 L35 13 C37 8 33 4 25 2 C16 0 12 -4 11 -12 Z' : 'M-9 -34 C-10 -14 -13 -2 -13 13 L-5 13 L-3 7 C6 9 12 13 18 13 L33 13 C35 8 29 4 21 2 C12 -2 9 -14 9 -34 Z'} fill={fill} />
      <path d={A ? 'M12 -8 C14 -2 18 0 26 2 C31 4 34 6 35 9' : 'M10 -26 C11 -12 14 -3 22 2 C28 4 32 6 33 9'} stroke={rim} strokeWidth={2.4} fill="none" opacity={0.6} strokeLinecap="round" />
    </g>
  );
  const leg = (l: typeof back, k: number) => (
    <g key={k}>
      <path d={limb(l.h, l.k, A ? 21 : 17, A ? 15 : 11.5) + limb(l.k, l.a, A ? 15 : 11.5, A ? 12.5 : 7.5)} fill={fill} />
      <path d={edge(l.k, l.a, A ? 14 : 10.5, A ? 11.5 : 6.5, 1)} stroke={rim} strokeWidth={2.4} opacity={k ? 0.5 : 0.25} fill="none" strokeLinecap="round" />
      {shoe(l, k)}
    </g>
  );
  const handShape = (p: P, ang: number, open: number, key: string) => (
    <g key={key} transform={`translate(${p[0]} ${p[1]}) rotate(${(ang * 180) / Math.PI})`}>
      <path d="M-6 -9 C2 -11 12 -11 20 -8 L22 7 C14 11 2 11 -6 9 Z" fill={fill} />
      {[-6.2, -2, 2.4, 6.4].map((yy, i) => <path key={i} d={`M17 ${yy} q${10 + (i === 1 || i === 2 ? 3 : 0)} ${lerp(3, (i - 1.6) * 1.2, open)} ${[21, 25, 24, 19][i]} ${lerp(7, (i - 1.8) * 3.2, open)}`} stroke={fill} strokeWidth={5.6} strokeLinecap="round" fill="none" />)}
      <path d={`M2 -7 q8 ${lerp(-2, -7, open)} 20 ${lerp(-1, -10, open)}`} stroke={fill} strokeWidth={6.4} strokeLinecap="round" fill="none" />
      {open > 0.3 && <path d="M2 -10 q8 -7 20 -13 M20 -10 q11 -2 22 -5" stroke={rim} strokeWidth={2} strokeLinecap="round" fill="none" opacity={0.7} />}
    </g>
  );
  return (
    <g transform={`translate(${x} ${y + bobOf(walk) * scale}) scale(${(flip ? -1 : 1) * scale} ${scale})`} opacity={opacity}>
      <defs>
        <linearGradient id={`${id}v`} x1="0" y1="0" x2="1" y2="0"><stop offset="0.3" stopColor={rim} stopOpacity="0" /><stop offset="0.8" stopColor={rim} stopOpacity="0.09" /><stop offset="1" stopColor={rim} stopOpacity="0.32" /></linearGradient>
      </defs>
      {/* brazo de atrás */}
      <path d={limb([-6, -436], el2, 20, 15) + limb(el2, H2, 15, 11)} fill={fill} />
      {handShape([H2[0], H2[1]], g2, 0, 'h2')}
      {leg(back, 0)}
      {leg(front, 1)}
      <path d={coat} fill={fill} />
      <path d={coat} fill={`url(#${id}v)`} />
      {folds.map((d, i) => <path key={i} d={d} stroke={rim} strokeWidth={2} fill="none" opacity={0.17} strokeLinecap="round" strokeLinejoin="round" />)}
      {A ? [-392, -352, -312].map((yy) => <circle key={yy} cx={33} cy={yy} r={3.2} fill={rim} opacity={0.35} />)
        : <path d="M-31 -347 Q0 -338 32 -347 M-31 -335 Q0 -326 32 -335 M14 -334 C20 -318 18 -302 24 -288" stroke={rim} strokeWidth={2.4} fill="none" opacity={0.4} strokeLinecap="round" />}
      <path d={front_} stroke={rim} strokeWidth={3.6} fill="none" opacity={0.8} strokeLinecap="round" />
      {/* cabeza */}
      <g transform={`rotate(${bow * 26 + br * 0.5} -4 -478)`}>
        <path d={HEAD} fill={fill} />
        {A
          ? <path d={HAIR_A} fill={fill} />
          : <path d={`M33 -563 C36 -590 12 -604 -12 -600 C-39 -596 -50 -573 -47 -548 C-45 -526 -57 -507 -59 -485 C${-61 - sw * 5 + br} -460 ${-51 - sw * 6 + br * 2} -440 ${-57 - sw * 8 + br * 2} -412 C-45 -404 -27 -409 -20 -426 C-13 -444 -19 -462 -12 -482 C-8 -500 -10 -524 -3 -541 C5 -555 20 -561 33 -563 Z`} fill={fill} />}
        {A
          ? <path d="M-30 -578 C-18 -594 4 -596 22 -588 M-34 -560 C-24 -580 -4 -586 14 -580 M-9 -540 C-12 -550 -4 -552 -3 -545 C-3 -540 -6 -536 -8 -533" stroke={rim} strokeWidth={1.8} fill="none" opacity={0.28} strokeLinecap="round" />
          : <path d="M22 -580 C0 -588 -28 -574 -30 -544 C-32 -514 -46 -500 -44 -468 M10 -572 C-10 -570 -20 -552 -20 -526 C-22 -500 -34 -480 -32 -446" stroke={rim} strokeWidth={1.8} fill="none" opacity={0.3} strokeLinecap="round" />}
        <path d={FACE_LINE} stroke={rim} strokeWidth={3} fill="none" opacity={0.9} strokeLinecap="round" strokeLinejoin="round" />
        <path d={A ? 'M20 -596 C35 -589 40 -574 34 -563' : 'M8 -600 C24 -596 35 -584 33 -565'} stroke={rim} strokeWidth={2.6} fill="none" opacity={0.6} strokeLinecap="round" />
        <path d="M19 -546 q5 2.5 9 0" stroke={rim} strokeWidth={1.8} fill="none" opacity={0.5} strokeLinecap="round" />
      </g>
      {/* cuello del abrigo, por encima del cuello */}
      <path d={A ? 'M-40 -456 C-40 -476 -34 -492 -25 -497 C-20 -484 -6 -474 6 -468 L17 -487 C27 -478 31 -464 27 -448 Z' : 'M-28 -456 C-28 -470 -24 -480 -19 -484 C-12 -474 -2 -468 8 -466 L16 -478 C23 -472 25 -462 21 -450 Z'} fill={fill} />
      <path d={A ? 'M6 -468 L17 -487 C27 -478 31 -466 28 -452' : 'M8 -466 L16 -478 C23 -472 25 -462 21 -452'} stroke={rim} strokeWidth={2.4} fill="none" opacity={0.6} strokeLinecap="round" strokeLinejoin="round" />
      {/* brazo de delante */}
      {handShape(cuff, g, arm, 'h1')}
      <path d={limb(sh, el, A ? 23 : 19, A ? 17 : 14) + limb(el, cuff, A ? 17 : 14, A ? 14 : 11.5)} fill={fill} />
      <path d={edge(sh, el, A ? 22 : 18, A ? 16 : 13, 1) + edge(el, cuff, A ? 16 : 13, A ? 13 : 10.5, 1)} stroke={rim} strokeWidth={lerp(2, 3.2, arm)} opacity={lerp(0.28, 0.8, arm)} fill="none" strokeLinecap="round" />
    </g>
  );
};
