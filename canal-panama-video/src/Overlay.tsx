import React from 'react';
import {CAPTIONS, DURATION, S, T, word} from './timing';
import {easeOut, ramp, useT} from './engine';
const SH = '0 4px 10px rgba(6,30,50,.55), 0 0 46px rgba(6,30,50,.55)', Y = '#ffd34a', CR = '#fffaf0';
const back = (k: number) => 1 + 2.9 * (k - 1) ** 3 + 1.9 * (k - 1) ** 2;
/** Rótulo que entra con rebote en `a` y sale en `b`. */
const Pop: React.FC<{a: number; b: number; top: number; rot?: number; children: React.ReactNode}> = ({a, b, top, rot = 0, children}) => {const t = useT(); if (t < a || t > b + 0.2) return null; const k = ramp(t, a, a + 0.32, back); return <div style={{position: 'absolute', left: 60, right: 60, top, textAlign: 'center', fontFamily: 'FrauncesV', color: CR, textShadow: SH, opacity: Math.min(1, (t - a) * 12) * (1 - ramp(t, b, b + 0.18)), transform: `scale(${0.6 + 0.4 * k}) rotate(${rot}deg)`}}>{children}</div>;};
const Num: React.FC<{n: string; u: string; color?: string; size?: number}> = ({n, u, color = Y, size = 250}) => <div style={{lineHeight: 0.95, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums'}}><span style={{fontWeight: 850, fontSize: size, color, letterSpacing: '-0.03em'}}>{n}</span><span style={{fontWeight: 600, fontSize: size * 0.38, marginLeft: 18}}>{u}</span></div>;
const Sub: React.FC<{children: React.ReactNode}> = ({children}) => <div style={{fontWeight: 600, fontSize: 60, letterSpacing: '0.02em', marginTop: 6}}>{children}</div>;
const Titles: React.FC = () => {
  const t = useT(), e = (s: string) => S(s).to - 0.16; const m26 = Math.round(26 * ramp(t, T('h3').a, T('h4').b - 0.05)); const km = Math.round((13000 * ramp(t, word('c3', 'rodear'), word('c4', 'kilómetros') + 0.3)) / 100) * 100; const m6 = 6 * ramp(t, word('o5', 'Pacífico') + 0.1, word('o5', 'seis') + 0.27, (k) => 1 - (1 - k) ** 1.7); const st = word('b2', 'bombas') + 0.05;
  return <>
    <Pop a={T('h3').a} b={T('h5').a - 0.1} top={215}><Num n={String(m26)} u="metros" /></Pop>
    <Pop a={T('h5').a} b={e('S02')} top={260} rot={-4}><div style={{fontWeight: 850, fontSize: 170, color: Y, fontStyle: 'italic', transform: `translateY(${Math.sin(t * 5) * 10}px) rotate(${Math.sin(t * 3.4) * 2}deg)`}}>¡flotando!</div></Pop>
    <Pop a={word('l1', 'lago') - 0.05} b={e('S04')} top={215}><div style={{fontWeight: 850, fontSize: 164, lineHeight: 1, letterSpacing: '-0.02em'}}>Lago <span style={{color: Y, opacity: ramp(t, T('l2').a - 0.05, T('l2').a + 0.15)}}>Gatún</span></div></Pop>
    <Pop a={word('l4', 'no pasas') - 0.02} b={e('S05')} top={300} rot={-5}><div style={{display: 'inline-block', fontWeight: 850, fontSize: 130, lineHeight: 1, padding: '18px 46px 28px', background: '#d8342a', borderRadius: 22, border: `10px solid ${CR}`, textShadow: 'none', boxShadow: '0 14px 40px rgba(6,30,50,.45)'}}>NO PASAS</div></Pop>
    <Pop a={word('e1', 'tú') - 0.05} b={e('S06')} top={215}><div style={{fontWeight: 850, fontSize: 230, lineHeight: 0.9, color: Y}}>Tú</div><svg width="90" height="110" viewBox="0 0 90 110" style={{marginTop: 14, transform: `translateY(${Math.sin(t * 9) * 8}px)`}}><path d="M45 6v84M14 62l31 34 31-34" fill="none" stroke={Y} strokeWidth="15" strokeLinecap="round" strokeLinejoin="round" /></svg></Pop>
    <Pop a={word('e3', 'esclusa') - 0.05} b={e('S07')} top={225}><div style={{fontWeight: 850, fontSize: 200, lineHeight: 1, letterSpacing: '-0.02em', color: Y}}>Esclusa</div></Pop>
    <Pop a={st} b={e('S13')} top={250} rot={-7}><div style={{display: 'inline-block', fontWeight: 850, fontSize: 122, whiteSpace: 'nowrap', lineHeight: 1, color: '#e2392c', padding: '20px 44px 30px', border: '14px solid #e2392c', borderRadius: 26, background: 'rgba(255,250,240,.95)', textShadow: 'none', boxShadow: '0 14px 40px rgba(6,30,50,.35)'}}>SIN BOMBAS</div></Pop>
    <Pop a={T('b4').a} b={e('S14')} top={235}><div style={{fontWeight: 850, fontSize: 170, lineHeight: 1, letterSpacing: '-0.02em', color: Y}}>Gravedad</div></Pop>
    <Pop a={word('o2', '20') - 0.08} b={e('S17')} top={215}><Num n="+20" u="cm" /><Sub>en promedio</Sub></Pop>
    <Pop a={word('o4', 'menos') - 0.05} b={e('S18')} top={215}><Sub>Atlántico</Sub><Num n="< 50" u="cm" /></Pop>
    <Pop a={word('o5', 'Pacífico')} b={e('S19')} top={215}><Sub>Pacífico</Sub><Num n={m6.toFixed(m6 > 5.95 ? 0 : 1).replace('.', ',')} u="metros" size={270} /></Pop>
    <Pop a={word('c1', '8') - 0.05} b={T('c2').a - 0.15} top={205}><Num n="8–10" u="horas" /></Pop>
    <Pop a={word('c3', 'rodear')} b={e('S21')} top={205}><Num n={`+${km >= 1000 ? `${Math.floor(km / 1000)} ${String(km % 1000).padStart(3, '0')}` : km}`} u="km" color="#ff6a52" size={205} /></Pop>
    <Directo />
  </>;
};
/** Globo de pensamiento: cómo creíamos que pasaban los barcos. */
const Directo: React.FC = () => {
  const t = useT(), a = word('c6', 'creías') - 0.05, b = DURATION; if (t < a) return null; const k = ramp(t, a, a + 0.35, back), go = ramp(t, word('c6', 'pasaban'), T('c6').b + 0.25, (x) => x), x = ramp(t, T('c6').b + 0.3, T('c6').b + 0.5, back);
  return <div style={{position: 'absolute', left: 150, top: 165, width: 780, height: 470, transform: `scale(${k})`, transformOrigin: '50% 100%', opacity: Math.min(1, (t - a) * 10) * (1 - ramp(t, b - 0.12, b))}}><svg width="780" height="470" viewBox="0 0 780 470" style={{filter: 'drop-shadow(0 12px 24px rgba(6,30,50,.35))'}}>
    <g fill="#fffaf0"><rect x="40" y="36" width="700" height="320" rx="120" /><circle cx="180" cy="80" r="76" /><circle cx="390" cy="66" r="66" /><circle cx="590" cy="82" r="78" /><circle cx="390" cy="400" r="26" /><circle cx="396" cy="446" r="14" /></g>
    <clipPath id="c"><rect x="96" y="96" width="588" height="206" rx="34" /></clipPath><g clipPath="url(#c)"><rect x="96" y="96" width="588" height="206" fill="#6fb44a" /><rect x="96" y="96" width="120" height="206" fill="#1fa3c4" /><rect x="564" y="96" width="120" height="206" fill="#1c6fb0" /><rect x="200" y="172" width="380" height="54" fill="#35b9d6" />{[250, 330, 420, 500, 540].map((q, i) => <circle key={q} cx={q} cy={i % 2 ? 130 : 270} r={22 + (i % 3) * 5} fill={i % 2 ? '#3f8a3a' : '#4f9d3f'} />)}
      <g transform={`translate(${130 + go * 480} 199)`}><path d="M-52 -16H36L58 0 36 16H-52Z" fill="#134a78" stroke="#fffaf0" strokeWidth="5" />{[-30, -8, 14].map((q, i) => <rect key={q} x={q} y={-10} width="18" height="20" fill={['#e2452f', '#f2a92c', '#2aa38a'][i]} />)}</g></g>
    <g transform={`translate(390 199) scale(${x})`} stroke="#e2392c" strokeWidth="34" strokeLinecap="round"><path d="M-95 -80 95 80M95 -80-95 80" stroke="#fffaf0" strokeWidth="52" /><path d="M-95 -80 95 80M95 -80-95 80" /></g>
  </svg></div>;
};
/** Subtítulos palabra a palabra. */
const Subs: React.FC = () => {
  const t = useT(); let i = -1; CAPTIONS.forEach((c, k) => {if (t >= c.a - 0.05) i = k;}); if (i < 0) return null; const {a, b, text} = CAPTIONS[i]; const end = Math.min(b + 0.45, (CAPTIONS[i + 1]?.a ?? DURATION - 0.2) - 0.06); if (t > end + 0.15) return null;
  let hl = false; const w = text.split(' ').map((x) => {if (/^[¿¡«]?\*/.test(x)) hl = true; const r = {w: x.replace(/\*/g, ''), hl}; if (/\*[».,:?!]*$/.test(x)) hl = false; return r;}); const tot = w.reduce((s, x) => s + x.w.length + 1, 0) - 1; let acc = 0;
  return <div style={{position: 'absolute', left: 70, right: 70, top: 1330, height: 260, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: 1 - ramp(t, end, end + 0.14)}}><div style={{textAlign: 'center', fontFamily: 'FrauncesV', fontWeight: 720, fontSize: 80, lineHeight: 1.12, letterSpacing: '-0.012em', color: CR, textWrap: 'balance' as never, WebkitTextStroke: '12px rgba(9,34,54,.82)', paintOrder: 'stroke fill', textShadow: '0 6px 18px rgba(6,30,50,.5)'}}>{w.map((x, k) => {const s = a + ((b - a) * acc) / tot; acc += x.w.length + 1; const p = ramp(t, s - 0.05, s + 0.12, easeOut); return <React.Fragment key={k}><span style={{display: 'inline-block', opacity: p, transform: `translateY(${(1 - p) * 14}px) scale(${0.92 + 0.08 * p})`, color: x.hl ? Y : undefined}}>{x.w}</span>{' '}</React.Fragment>;})}</div></div>;
};
export const Overlay: React.FC = () => <><Titles /><Subs /></>;
