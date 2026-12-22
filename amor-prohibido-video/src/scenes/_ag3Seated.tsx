import React from 'react';
import {C} from '../theme';

/** Persona sentada de perfil, mirando a la derecha; (0,0) = cadera sobre el asiento. hand: dónde apoya la mano. */
export const Seated: React.FC<{kind: 'a' | 'b'; hand: [number, number]; elbow: [number, number]; bow?: number; rim?: string}> = ({kind, hand, elbow, bow = 0, rim = C.glow}) => {
  const s = {stroke: C.ink, fill: 'none', strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const};
  return (
    <g>
      <path d="M0 -26 L132 -20 L146 128" {...s} strokeWidth={46} />
      <path d="M146 144 h34" {...s} strokeWidth={28} />
      <path d="M-50 10 C-68 -60 -66 -150 -48 -200 C-36 -230 14 -232 30 -204 C46 -160 34 -90 46 -36 C52 -4 30 16 0 16Z" fill={C.ink} />
      <path d="M-50 -4 C-68 -70 -66 -150 -48 -200" stroke={rim} strokeWidth={4} fill="none" opacity={0.7} strokeLinecap="round" />
      <path d="M8 -46 L134 -42" stroke={rim} strokeWidth={3} opacity={0.6} fill="none" strokeLinecap="round" />
      <g transform={`translate(-4 262) rotate(${bow} -4 -470)`}>
        <path d="M-26 -450 L-22 -496 L14 -496 L22 -450Z" fill={C.ink} />
        <path d="M-40 -524 C-42 -562 -14 -584 12 -580 C34 -577 42 -560 41 -543 C41 -536 50 -526 50 -521 C50 -517 43 -516 43 -513 C44 -508 43 -500 40 -496 C36 -488 22 -486 12 -487 C0 -486 -8 -484 -14 -478 L-30 -484 C-36 -496 -39 -508 -40 -524 Z" fill={C.ink} />
        {kind === 'a'
          ? <path d="M-43 -532 C-48 -572 -18 -600 14 -597 C38 -595 50 -580 43 -562 C24 -568 8 -562 2 -548 C-2 -536 -8 -526 -16 -516 L-34 -506 C-40 -512 -42 -522 -43 -532 Z" fill={C.ink} />
          : <path d="M40 -562 C30 -592 -14 -602 -40 -574 C-62 -548 -54 -500 -66 -462 C-70 -442 -62 -424 -44 -420 C-22 -416 -14 -440 -14 -470 C-12 -500 -6 -540 40 -562 Z" fill={C.ink} />}
        <path d="M14 -581 C34 -577 42 -560 41 -543 C41 -536 50 -526 50 -521 C50 -517 43 -516 43 -513 C44 -508 43 -500 40 -496" stroke={rim} strokeWidth={3.4} fill="none" opacity={0.85} strokeLinecap="round" />
      </g>
      <path d={`M-6 -180 L${elbow[0]} ${elbow[1]} L${hand[0]} ${hand[1]}`} {...s} strokeWidth={28} />
      <path d={`M${elbow[0]} ${elbow[1] - 14} L${hand[0]} ${hand[1] - 14}`} stroke={rim} strokeWidth={3} opacity={0.6} strokeLinecap="round" />
    </g>
  );
};
