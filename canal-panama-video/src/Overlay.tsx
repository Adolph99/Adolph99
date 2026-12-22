// Subtítulos como en Geomad: Montserrat blanca, la palabra que aún no se ha dicho en gris.
import React from 'react';
import {clamp, ramp, useT} from './engine';
import {FAM} from './fonts';
import {CAPTIONS, palabras} from './timing';
const plain = (s: string) => s.replace(/\*/g, '');
/** Trozos de ≈ 3 palabras, con el instante de cada palabra (medido en la voz). */
const CH = CAPTIONS.flatMap((c, n) => {
  const sig = CAPTIONS[n + 1], fin = Math.min(c.b + 0.25, sig ? sig.a + palabras(sig.id)[0] : Infinity); // nunca tapa la frase siguiente
  const q = palabras(c.id), ws = plain(c.text).split(' ').map((w, i) => ({w, a: c.a + q[i]}));
  const out: {w: string; a: number}[][] = [[]]; for (const w of ws) {const l = out[out.length - 1]; if (l.length && l.map((x) => x.w).join(' ').length + w.w.length > 15) out.push([w]); else l.push(w);}
  if (out.length > 1 && out[out.length - 1].map((x) => x.w).join(' ').length < 4) out[out.length - 2].push(...out.pop()!);
  return out.map((g, j) => ({g, a: g[0].a, b: j + 1 < out.length ? out[j + 1][0].a : fin}));
});
export const Overlay: React.FC = () => {
  const t = useT(), c = CH.find((x) => t >= x.a && t < x.b); if (!c) return null; const s = c.g.map((x) => x.w).join(' '), size = Math.min(66, 1180 / (s.length * 0.6));
  return <div style={{position: 'absolute', left: 60, right: 60, top: 1370, textAlign: 'center', fontFamily: FAM, fontWeight: 800, fontSize: size, lineHeight: 1.15, whiteSpace: 'nowrap', transform: `scale(${0.96 + 0.04 * ramp(t, c.a, c.a + 0.1)})`}}>
    {c.g.map((x, i) => {const k = clamp((t - x.a + 0.03) / 0.08); return <span key={i} style={{color: `rgba(255,255,255,${0.5 + 0.5 * k})`, textShadow: '0 0 14px rgba(0,8,20,.85), 0 2px 5px rgba(0,8,20,.8), 0 0 34px rgba(0,8,20,.5)'}}>{x.w}{i < c.g.length - 1 ? ' ' : ''}</span>;})}
  </div>;
};
