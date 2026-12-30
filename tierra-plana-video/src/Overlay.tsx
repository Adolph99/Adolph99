import React from 'react';
import {CAPTIONS, cue} from './timing';
import {easeOut, ramp, useT} from './engine';
// Zona segura vertical: x 86–918, y 346–1344. Todo el texto cae dentro.
const sombra = '0 3px 8px rgba(0,8,18,.8), 0 0 34px rgba(0,8,18,.65)', letra = {fontFamily: 'Rotulo', fontWeight: 600} as const;
const Subs: React.FC = () => {
  const t = useT(); let i = -1; CAPTIONS.forEach((c, k) => {if (t >= c.a - 0.06) i = k;}); if (i < 0) return null;
  const c = CAPTIONS[i], end = Math.min(c.b + 0.35, (CAPTIONS[i + 1]?.a ?? 1e9) - 0.06); if (t > end + 0.08) return null; const p = ramp(t, c.a - 0.06, c.a + 0.08, easeOut);
  const boom = cue('S09', 'mismo') + 0.3, velo = (1 - ramp(t, boom - 0.1, boom) + ramp(t, boom + 0.35, boom + 0.8)) * p * (1 - ramp(t, end, end + 0.08)); return <><div style={{position: 'absolute', left: 0, width: 1004, top: 1150, height: 264, opacity: 0.62 * velo, background: 'radial-gradient(closest-side, rgba(2,7,18,.9) 0%, rgba(2,7,18,.72) 45%, rgba(2,7,18,.25) 78%, rgba(2,7,18,0) 100%)'}} /><div style={{position: 'absolute', left: 86, width: 832, top: 1234, height: 96, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: p * (1 - ramp(t, end, end + 0.08))}}><div style={{...letra, fontSize: 70, lineHeight: 1.05, color: '#fff', textAlign: 'center', textShadow: sombra, whiteSpace: 'nowrap'}}>{c.w.map((x) => x.w).join(' ')}</div></div></>;
};
export const Overlay: React.FC = () => <Subs />;
