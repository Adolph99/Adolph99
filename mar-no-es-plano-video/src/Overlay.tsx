import React from 'react';
import {CAPTIONS, cue, span, tras} from './timing';
import {clamp, easeOut, ramp, useT} from './engine';
const sombra = '0 3px 8px rgba(0,8,18,.75), 0 0 34px rgba(0,8,18,.6)';
/** Subtítulos normales: blanco limpio, trozos cortos. Capa aparte: cambiar tamaño o posición no toca la animación. */
const Subs: React.FC = () => {
  const t = useT(); let i = -1; CAPTIONS.forEach((c, k) => {if (t >= c.a - 0.06) i = k;}); if (i < 0) return null;
  const c = CAPTIONS[i], end = Math.min(c.b + 0.35, (CAPTIONS[i + 1]?.a ?? 1e9) - 0.06); if (t > end + 0.08) return null; const p = ramp(t, c.a - 0.06, c.a + 0.08, easeOut);
  return <div style={{position: 'absolute', left: 60, right: 60, top: 1400, height: 100, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: p * (1 - ramp(t, end, end + 0.08)), transform: `scale(${0.95 + 0.05 * p})`}}><div style={{fontFamily: 'JostV', fontWeight: 500, fontSize: 58, lineHeight: 1.08, color: '#fff', textAlign: 'center', textShadow: sombra, whiteSpace: 'nowrap'}}>{c.w.map((x) => x.w).join(' ')}</div></div>;
};
/** Profundímetro del gancho: de 0 a −106 m. */
const Medidor: React.FC = () => {
  const t = useT(), a = cue('S00', 'acaba') - 0.1, b = cue('S00', 'metros', 0, true); const fin = cue('S00', 'bordo', 0, true); if (t < a - 0.3 || t > fin) return null;
  const k = ramp(t, a, b), o = ramp(t, a - 0.3, a) * (1 - ramp(t, fin - 0.25, fin)), m = Math.round(106 * k);
  return <div style={{position: 'absolute', left: 0, right: 0, top: 235, textAlign: 'center', opacity: o, fontFamily: 'JostV', color: '#fff8ea', textShadow: sombra}}>
    <div style={{fontFamily: 'Tiza', fontWeight: 700, fontSize: 210, lineHeight: 1, color: '#f6f1e4', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 22}}>{m ? <i style={{width: 74, height: 24, borderRadius: 5, background: '#f6f1e4', opacity: 0.93}} /> : null}{m}<span style={{fontSize: 130, alignSelf: 'flex-end', paddingBottom: 12}}>m</span></div>
  </div>;
};
/** Nota pequeña y honesta donde el relieve está exagerado o el dibujo es un esquema. */
const Nota: React.FC<{id: string; text: string; desde?: number; hasta?: number}> = ({id, text, desde = 0.4, hasta}) => {const t = useT(), [a, fin] = span(id), b = hasta ?? fin; if (t < a || t > b) return null; return <div style={{position: 'absolute', left: 0, right: 0, top: 1530, textAlign: 'center', fontFamily: 'Tiza', fontWeight: 700, fontSize: 32, letterSpacing: '0.03em', color: '#f3efe4', opacity: 0.7 * clamp(ramp(t, a + desde, a + desde + 0.4) - ramp(t, b - 0.25, b)), textShadow: sombra}}>{text}</div>;};
/** Nombre de la «papa»: el geoide. */
const Geoide: React.FC = () => {const t = useT(), a = cue('S04', 'no') + 2.5, b = cue('S05', 'en') - 0.9; if (t < a || t > b) return null; return <div style={{position: 'absolute', left: 0, right: 0, top: 232, textAlign: 'center', fontFamily: 'Tiza', fontWeight: 700, fontSize: 132, letterSpacing: '0.03em', color: '#f6f1e4', opacity: ramp(t, a, a + 0.6) - ramp(t, b - 0.25, b), textShadow: sombra}}>GEOIDE</div>;};
export const Overlay: React.FC = () => <><Medidor /><Geoide /><Subs />
  <Nota id="S00" text="esquema, no a escala" hasta={cue('S00', 'bordo')} /><Nota id="S03" text="relieve exagerado" /><Nota id="S04" text="relieve exagerado"  hasta={cue('S04', 'mar', 0, true) + 0.3} /><Nota id="S04" text="relieve exagerado" desde={cue('S04', 'no') + 0.3 - span('S04')[0]} hasta={cue('S04', 'no') + 1.85} /><Nota id="S04" text="exagerado 10.000 veces" desde={cue('S04', 'no') + 2.4 - span('S04')[0]} hasta={cue('S05', 'en') - 0.9} /><Nota id="S06" text="esquema, no a escala" desde={cue('S06', 'agua') - span('S06')[0]} /><Nota id="S07" text="relieve exagerado" desde={cue('S07', 'depresión') - span('S07')[0]} /><Nota id="S08" text="esquema, no a escala" /><Nota id="S12" text="esquema, no a escala" hasta={cue('S12', 'eso') + 0.3} /><Nota id="S10" text="esquema, no a escala" /></>;
