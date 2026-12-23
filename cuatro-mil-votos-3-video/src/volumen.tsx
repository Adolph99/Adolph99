/* Luz 2.5D: volumen, contorno iluminado, sombras proyectadas, profundidad de campo y rayos. */
import React, {createContext, useContext, useMemo} from 'react';
import {azar} from './tiempo';
export type Ilum = {k: string; d: 1 | -1; c: string; o?: number; s?: string; f?: number}; // clave, lado de la luz (1 derecha), color y fuerza del contorno, color y fuerza de la sombra
export const LC = createContext<Ilum>({k: 'x', d: 1, c: '#ffe2b4'});
const EnSombra = createContext(false); // dentro de la silueta proyectada no hace falta volumen
/** Filtro de volumen: sombra propia + contorno de luz + sombra arrojada sobre lo que hay detrás. */
const Vol: React.FC<{id: string; q: number; L: Ilum; s: number; prop: [number, number, number, number]; borde: [number, number, number]; cae: [number, number, number, number]}> = ({id, q, L, s, prop, borde, cae}) => <filter id={id} x="-25%" y="-20%" width="150%" height="145%" colorInterpolationFilters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation={prop[0] * q} result="b" /><feOffset in="b" dx={prop[1] * q * s} dy={-prop[2] * q} result="o" /><feComposite in="SourceAlpha" in2="o" operator="out" result="m" /><feFlood floodColor={L.s ?? '#161b44'} floodOpacity={prop[3] * (L.f ?? 1)} /><feComposite in2="m" operator="in" result="som" />
  <feGaussianBlur in="SourceAlpha" stdDeviation={borde[0] * q} result="b2" /><feOffset in="b2" dx={-borde[1] * q * s} dy={borde[1] * 0.7 * q} result="o2" /><feComposite in="SourceAlpha" in2="o2" operator="out" result="m2" /><feFlood floodColor={L.c} floodOpacity={borde[2] * (L.o ?? 1)} /><feComposite in2="m2" operator="in" result="luz" />
  <feGaussianBlur in="SourceAlpha" stdDeviation={cae[0] * q} /><feOffset dx={-cae[1] * q * s} dy={cae[2] * q} result="c0" /><feFlood floodColor="#090c22" floodOpacity={cae[3]} /><feComposite in2="c0" operator="in" result="cae" />
  <feMerge><feMergeNode in="cae" /><feMergeNode in="SourceGraphic" /><feMergeNode in="som" /><feMergeNode in="luz" /></feMerge></filter>;
export const Defs: React.FC<{L: Ilum}> = ({L}) => <defs>
  {([1, -1] as const).map((s) => <React.Fragment key={s}>
    <Vol id={`P${s}${L.k}`} q={1} L={L} s={s} prop={[24, 40, 16, 0.6]} borde={[3, 8, 0.8]} cae={[13, 24, 14, 0.4]} />
    <Vol id={`O${s}${L.k}`} q={1} L={L} s={s} prop={[15, 22, 18, 0.55]} borde={[2.6, 6.5, 0.75]} cae={[15, 24, 28, 0.5]} />
    <Vol id={`C${s}${L.k}`} q={1} L={L} s={s} prop={[26, 20, 24, 0.42]} borde={[14, 16, 0.2]} cae={[9, 6, 16, 0.42]} /></React.Fragment>)}
  <filter id={`N${L.k}`} x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur in="SourceAlpha" stdDeviation="7" /></filter>
  <filter id={`D${L.k}`} x="0" y="0" width="1080" height="1920" filterUnits="userSpaceOnUse"><feGaussianBlur stdDeviation="6.5" /></filter>
  <filter id={`F${L.k}`} filterUnits="userSpaceOnUse" x="-60" y="-60" width="1200" height="2040" colorInterpolationFilters="sRGB"><feGaussianBlur stdDeviation="15" /></filter>
  <filter id={`Y${L.k}`} filterUnits="userSpaceOnUse" x="-700" y="-400" width="2500" height="2700" colorInterpolationFilters="sRGB"><feGaussianBlur stdDeviation="22" /></filter>
  <radialGradient id={`S${L.k}`}><stop offset="0" stopColor="#080b1e" stopOpacity=".62" /><stop offset=".55" stopColor="#080b1e" stopOpacity=".34" /><stop offset="1" stopColor="#080b1e" stopOpacity="0" /></radialGradient>
  <linearGradient id={`R${L.k}`} x1={L.d > 0 ? 0.9 : 0.1} y1="0" x2={L.d > 0 ? 0.25 : 0.75} y2="1"><stop offset="0" stopColor={L.c} stopOpacity=".5" /><stop offset=".3" stopColor={L.c} stopOpacity=".08" /><stop offset=".55" stopColor="#0c1030" stopOpacity=".06" /><stop offset="1" stopColor="#0c1030" stopOpacity=".5" /></linearGradient>
</defs>;
/** Volumen para objetos (se aplica por fuera de giros, para que la luz no gire con ellos). */
export const Obj: React.FC<React.PropsWithChildren<{d?: 1 | -1}>> = ({children, d}) => { const L = useContext(LC), som = useContext(EnSombra); return som ? <>{children}</> : <g filter={`url(#O${d ?? L.d}${L.k})`}>{children}</g>; };
export const Cab: React.FC<React.PropsWithChildren<{v?: boolean}>> = ({children, v}) => { const L = useContext(LC), som = useContext(EnSombra); return som ? <>{children}</> : <g filter={`url(#C${v ? -L.d : L.d}${L.k})`}>{children}</g>; };
export const Cuerpo: React.FC<React.PropsWithChildren<{v?: boolean; suelo: boolean; largo?: number}>> = ({children, v, suelo, largo = 0.24}) => { const L = useContext(LC), s = v ? -L.d : L.d; return <>
  {suelo && <><ellipse cx={-14 * s} cy="2" rx="128" ry="30" fill={`url(#S${L.k})`} /><g transform={`matrix(1 0 ${(0.62 * s).toFixed(2)} ${-largo} 0 -4)`} opacity=".36" filter={`url(#N${L.k})`}><EnSombra.Provider value={true}>{children}</EnSombra.Provider></g></>}
  <g filter={`url(#P${s}${L.k})`}>{children}</g></>; };
/** Fondo desenfocado de los primeros planos. */
export const Lejos: React.FC<React.PropsWithChildren> = ({children}) => { const L = useContext(LC); return <g filter={`url(#D${L.k})`}>{children}</g>; };
export const useRelieve = () => `url(#R${useContext(LC).k})`;
export const sombraSuelo = () => `url(#S${useContext(LC).k})`;
/** Rayos de sol suaves y polvo en suspensión. */
export const Rayos: React.FC<{t: number; o?: number; c?: string; d?: 1 | -1}> = ({t, o = 0.5, c = '#ffe1ad', d}) => { const L = useContext(LC), s = d ?? L.d; return <g transform={s > 0 ? undefined : 'translate(1080 0) scale(-1 1)'} style={{mixBlendMode: 'screen'}} opacity={o}><defs><linearGradient id={'ry' + L.k} gradientUnits="userSpaceOnUse" x1="1150" y1="-100" x2="250" y2="1500"><stop offset="0" stopColor={c} stopOpacity=".75" /><stop offset=".5" stopColor={c} stopOpacity=".24" /><stop offset="1" stopColor={c} stopOpacity="0" /></linearGradient></defs><g filter={`url(#Y${L.k})`} fill={`url(#ry${L.k})`}>{[[760, 90, 130], [940, 380, 210], [1120, 760, 120]].map(([x, b, w], i) => <path key={i} opacity={0.62 + 0.3 * Math.sin(t * 0.55 + i * 2.1)} d={`M${x} -120L${x + w * 0.55} -120L${b + w * 1.5 - 330} 1650L${b - 480} 1650Z`} />)}</g></g>; };
export const Motas: React.FC<{t: number; o?: number; c?: string}> = ({t, o = 0.6, c = '#ffe9c4'}) => { const N = useMemo(() => { const z = azar(4); return Array.from({length: 26}, () => [z() * 1200 - 60, z() * 2000, 2 + z() * z() * 11, z() * 6.28, 0.5 + z()]); }, []); return <g fill={c} opacity={o}>{N.map((m, i) => <circle key={i} cx={m[0] + Math.sin(t * 0.4 * m[4] + m[3]) * 46} cy={((m[1] - t * 13 * m[4] * (1 + m[2] / 6)) % 2000 + 2000) % 2000 - 40} r={m[2]} opacity={(m[2] > 7 ? 0.16 : 0.5) * (0.55 + 0.45 * Math.sin(t * 0.9 + m[3]))} />)}</g>; };
/** Hojas y hierba fuera de foco, pegadas a la cámara: dan el primer término. */
export const Primer: React.FC<{t: number; k?: number; c?: string; arriba?: boolean}> = ({t, k = 0, c = '#1d4a35', arriba = true}) => { const L = useContext(LC), H = useMemo(() => { const z = azar(15); return Array.from({length: 22}, (_, i) => { const izq = i % 2; return [izq ? -70 + z() * 270 : 880 + z() * 270, 300 + z() * 330, (z() - 0.5) * 120, 26 + z() * 26]; }); }, []); return <g transform={`translate(540 960) scale(${(1 + k * 0.32).toFixed(4)}) translate(-540 -960)`} filter={`url(#F${L.k})`} fill={c} opacity=".9">{H.map((h, i) => { const v = Math.sin(t * 0.9 + i) * 16; return <path key={i} d={`M${h[0] - h[3]} 2010Q${h[0] + h[2] * 0.3} ${2010 - h[1] * 0.7} ${h[0] + h[2] + v} ${1990 - h[1]}Q${h[0] + h[3]} ${2010 - h[1] * 0.5} ${h[0] + h[3]} 2010Z`} />; })}{arriba && [[-40, 60, 150, 60, 24], [70, -20, 170, 56, 8], [-30, 190, 110, 48, 50]].map((q, i) => <ellipse key={i} transform={`translate(${q[0]} ${q[1]}) rotate(${q[4] + Math.sin(t * 0.8 + i) * 4})`} rx={q[2]} ry={q[3]} />)}</g>; };
