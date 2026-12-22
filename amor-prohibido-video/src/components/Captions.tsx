import React from 'react';
import {CAPTIONS} from '../timing';
import {C, SERIF, out, ramp, useT} from '../theme';

export const Captions: React.FC = () => {
  const t = useT();
  let i = -1;
  CAPTIONS.forEach((c, k) => {if (t >= c[0] - 0.06) i = k;});
  if (i < 0) return null;
  const [a, b, text] = CAPTIONS[i];
  const next = CAPTIONS[i + 1]?.[0] ?? 87.2;
  const end = Math.min(b + 0.55, next - 0.08);
  if (t > end + 0.2) return null;
  const o = 1 - ramp(t, end, end + 0.18);
  let hl = false;
  const words = text.split(' ').map((w) => {
    const on = w.startsWith('*'); if (on) hl = true;
    const r = {w: w.replace(/\*/g, ''), hl}; if (w.endsWith('*')) hl = false; return r;
  });
  const total = words.reduce((s, w) => s + w.w.length + 1.5, 0);
  let acc = 0;
  return (
    <div style={{position: 'absolute', left: 80, right: 80, top: 1300, height: 260, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: o}}>
      <div style={{textAlign: 'center', fontFamily: SERIF, fontWeight: 560, fontSize: 76, lineHeight: 1.16, letterSpacing: '-0.012em', color: C.bone, textWrap: 'balance' as never, textShadow: '0 2px 22px rgba(8,6,16,.75)'}}>
        {words.map((w, k) => {
          const s = a + ((b - a) * acc) / total; acc += w.w.length + 1.5;
          const p = ramp(t, s - 0.06, s + 0.16, out);
          return <React.Fragment key={k}><span style={{display: 'inline-block', opacity: p, transform: `translateY(${(1 - p) * 16}px)`, color: w.hl ? '#ff7a6b' : undefined, fontStyle: w.hl ? 'italic' : undefined}}>{w.w}</span>{' '}</React.Fragment>;
        })}
      </div>
    </div>
  );
};
