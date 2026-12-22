import React from 'react';
import {CAPTIONS, cue, span} from './timing';
import {clamp, easeOut, ramp, useT} from './engine';
const sombra = '0 3px 8px rgba(0,8,18,.75), 0 0 34px rgba(0,8,18,.6)';
/** Subtítulos normales: blanco limpio, trozos cortos. Capa aparte: cambiar tamaño o posición no toca la animación. */
const Subs: React.FC = () => {
  const t = useT(); let i = -1; CAPTIONS.forEach((c, k) => {if (t >= c.a - 0.06) i = k;}); if (i < 0) return null;
  const c = CAPTIONS[i], end = Math.min(c.b + 0.35, (CAPTIONS[i + 1]?.a ?? 1e9) - 0.06); if (t > end + 0.08) return null; const p = ramp(t, c.a - 0.06, c.a + 0.08, easeOut);
  return <div style={{position: 'absolute', left: 60, right: 60, top: 1375, height: 130, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: p * (1 - ramp(t, end, end + 0.08)), transform: `scale(${0.95 + 0.05 * p})`}}><div style={{fontFamily: 'JostV', fontWeight: 600, fontSize: 76, lineHeight: 1.08, color: '#fff', textAlign: 'center', textShadow: sombra, whiteSpace: 'nowrap'}}>{c.w.map((x) => x.w).join(' ')}</div></div>;
};
/** Profundímetro del gancho: de 0 a −106 m. */
const Medidor: React.FC = () => {
  const t = useT(), a = cue('S01', 'bajando') - 0.15, b = cue('S01', 'metros', 0, true); const fin = span('S01')[1]; if (t < a - 0.3 || t > fin) return null;
  const k = ramp(t, a, b), o = ramp(t, a - 0.3, a) * (1 - ramp(t, fin - 0.25, fin)), m = Math.round(106 * k);
  return <div style={{position: 'absolute', left: 0, right: 0, top: 235, textAlign: 'center', opacity: o, fontFamily: 'JostV', color: '#fff8ea', textShadow: sombra}}>
    <div style={{fontWeight: 700, fontSize: 215, lineHeight: 1, letterSpacing: '-0.03em', fontVariantNumeric: 'tabular-nums', transform: `scale(${1 + 0.05 * ramp(t, b - 0.1, b + 0.05) * (1 - ramp(t, b + 0.05, b + 0.4))})`}}>{m ? '−' : ''}{m}<span style={{fontSize: 104, fontWeight: 500, marginLeft: 14, color: '#5ff0e4'}}>m</span></div>
  </div>;
};
/** Nota pequeña y honesta donde el relieve está exagerado o el dibujo es un esquema. */
const Nota: React.FC<{id: string; text: string; desde?: number}> = ({id, text, desde = 0.4}) => {const t = useT(), [a, b] = span(id); if (t < a || t > b) return null; return <div style={{position: 'absolute', left: 0, right: 0, top: 1530, textAlign: 'center', fontFamily: 'JostV', fontWeight: 500, fontSize: 30, letterSpacing: '0.04em', color: '#cfeaf2', opacity: 0.72 * clamp(ramp(t, a + desde, a + desde + 0.4) - ramp(t, b - 0.25, b)), textShadow: sombra}}>{text}</div>;};
export const Overlay: React.FC = () => <><Medidor /><Subs />
  <Nota id="S03" text="Datos reales EGM96 · relieve exagerado" /><Nota id="S05" text="Altura exagerada" /><Nota id="S08" text="Esquema · altura exagerada" /><Nota id="S06" text="Esquema · diferencia exagerada" /><Nota id="S07" text="Altura exagerada" /><Nota id="S09" text="Pal y Ghosh, 2023 · reconstrucción simplificada" /><Nota id="S10" text="Esquema, no a escala" /><Nota id="S12" text="Esquema · altura exagerada" /></>;
