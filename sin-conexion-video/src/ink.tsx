import React, {createContext, useContext} from 'react';

// Trazo a mano: polilíneas con esquinas redondeadas y un temblor mínimo que cambia cada pocos fotogramas.
export type P = [number, number];
export const Boil = createContext(0);
/** Deformación que se aplica después del temblor (para doblar los pulgares). */
export const Doblez = createContext<(p: P) => P>((p) => p);

const hash = (x: number, y: number, s: number) => {
  const n = Math.sin(x * 12.9898 + y * 78.233 + s * 37.719) * 43758.5453;
  return (n - Math.floor(n)) * 2 - 1;
};
const AMP = 0.9;
const jit = ([x, y]: P, s: number): P => [x + hash(x, y, s) * AMP, y + hash(y, x, s + 9) * AMP];

export const d = (pts: P[], s: number, close = false, r = 9, dob: (p: P) => P = (p) => p) => {
  const q = pts.map((p) => dob(jit(p, s)));
  const n = q.length;
  const f = (p: P) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`;
  const toward = (a: P, b: P, k: number): P => {
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const m = Math.min(k, L * 0.45) / L;
    return [a[0] + (b[0] - a[0]) * m, a[1] + (b[1] - a[1]) * m];
  };
  let out = close ? `M${f(toward(q[0], q[1], r))}` : `M${f(q[0])}`;
  const last = close ? n : n - 1;
  for (let i = 1; i <= last; i++) {
    const c = q[i % n];
    if (!close && i === n - 1) { out += `L${f(c)}`; break; }
    out += `L${f(toward(c, q[(i - 1) % n], r))}Q${f(c)} ${f(toward(c, q[(i + 1) % n], r))}`;
  }
  return out + (close ? 'Z' : '');
};

export const INK = '#0d0909';
export const Fill: React.FC<{p: P[]; c: string; r?: number; op?: number}> = ({p, c, r, op}) => (
  <path d={d(p, useContext(Boil), true, r, useContext(Doblez))} fill={c} opacity={op} />
);
export const Line: React.FC<{p: P[]; w?: number; r?: number; close?: boolean; c?: string; op?: number}> = ({p, w = 4.4, r, close, c = INK, op}) => (
  <path d={d(p, useContext(Boil), close, r, useContext(Doblez))} fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" opacity={op} />
);
export const Shape: React.FC<{p: P[]; c: string; w?: number; r?: number}> = ({p, c, w, r}) => (
  <><Fill p={p} c={c} r={r} /><Line p={p} close w={w} r={r} /></>
);
/** Rayitas sueltas: cada elemento es una línea. */
export const Marks: React.FC<{l: P[][]; w?: number; c?: string; op?: number}> = ({l, w = 4, c, op}) => (
  <>{l.map((p, i) => <Line key={i} p={p} w={w} c={c} op={op} />)}</>
);
