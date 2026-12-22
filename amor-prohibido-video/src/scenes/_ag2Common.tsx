import React from 'react';

/** Perfil humano mirando a la derecha, en unidades (coronilla y=0, mentón y=100, punta de nariz x≈102). */
export const FACE = 'M50 0 C74 -1 89 13 90 32 C90.5 39 93 43 92 46.5 C91 49 89 49 89 51.5 C92 56.5 97 61 101.5 65.5 C104 68.5 101.5 70.8 97 71 C94.5 71.2 92 71.3 91.5 73 C91.3 75 92 75.8 93.8 77.2 C95.2 78.8 93 80 90.2 80.6 C93 81.2 94 83 92.6 84.8 C91.2 86.8 88 86.6 88 89 C88.4 91 91.8 92.6 90.6 96.2 C89 100.6 83.5 101.8 77 101.2 C70 100.6 63.5 100.4 60 104.5 C56.5 110 56.5 122 60 132';
export const BUST = `${FACE} C64 141 82 146 96 154 C110 162 114 172 114 182 L-18 182 C-14 160 4 150 14 139 C20 130 20.5 112 19.5 93 C18.5 84 9 79 4.5 69 C-2.5 55 -3 39 3.5 27 C12 9 29 0 50 0 Z`;

/** Corazón centrado en (0,0), semiancho 1. */
export const HEART = 'M0 -0.45 C0.14 -0.86 0.62 -0.98 0.88 -0.68 C1.16 -0.34 0.98 0.12 0.68 0.42 C0.45 0.65 0.18 0.82 0 1 C-0.18 0.82 -0.45 0.65 -0.68 0.42 C-0.98 0.12 -1.16 -0.34 -0.88 -0.68 C-0.62 -0.98 -0.14 -0.86 0 -0.45 Z';

export const Sparkle: React.FC<{x: number; y: number; r: number; fill: string; opacity?: number}> = ({x, y, r, fill, opacity = 1}) => (
  <path d={`M${x} ${y - r} Q${x + r * 0.12} ${y - r * 0.12} ${x + r} ${y} Q${x + r * 0.12} ${y + r * 0.12} ${x} ${y + r} Q${x - r * 0.12} ${y + r * 0.12} ${x - r} ${y} Q${x - r * 0.12} ${y - r * 0.12} ${x} ${y - r} Z`} fill={fill} opacity={opacity} />
);
