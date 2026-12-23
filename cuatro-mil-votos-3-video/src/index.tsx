import React from 'react';
import {AbsoluteFill, Audio, Composition, continueRender, delayRender, Img, registerRoot, staticFile, useCurrentFrame} from 'remotion';
import {A, cl, DUR_VOZ, FPS, PAL, Pal, R, TOTAL} from './tiempo';
import {ESCENAS} from './escenas';
import {Defs, Ilum, LC, Motas} from './volumen';
const carga = (n: string, f: string, d: object) => new FontFace(n, `url(${staticFile('fonts/' + f)})`, d);
const h = delayRender('fuentes');
Promise.all([carga('MontserratV', 'montserrat.woff2', {weight: '100 900'}), carga('CormorantV', 'cormorant.woff2', {weight: '700'}), carga('CaveatV', 'caveat.woff2', {weight: '400 700'})].map((f) => f.load())).then((l) => { l.forEach((f) => (document.fonts as unknown as Set<FontFace>).add(f)); continueRender(h); });
const FU = 0.3;
const FIN = DUR_VOZ + 3.0;

/* subtítulos: hasta 4 palabras, sin mezclar frases ni escenas */
const CLAVE = /^(cerradura|cerrados|reja|botas|helada|musgo|círculo|torre|sello|izquierda|óxido|necesitas|dique|vinagre|diente|encajó|silbato|silbido|bruno|latido|campana|verdad|perfecto|alcaide|puerta|manivela|norte|levantaron)$/i;
type Bl = {p: Pal[]; t: number; e: number};
const BLOQUES: Bl[] = (() => {
  const cortes = ESCENAS.filter((q) => q.en).map((q) => A(q.en)), frases: Pal[][] = [[]];
  PAL.forEach((p) => { if (cortes.includes(p.t) && frases[frases.length - 1].length) frases.push([]); frases[frases.length - 1].push(p); if (p.fin) frases.push([]); });
  const FLOJA = /^(de|la|el|en|a|y|un|una|mi|lo|los|las|que|se|me|su|del|al|por|con|te|para|hace|tu|le)$/i, o: Pal[][] = [];
  frases.filter((f) => f.length).forEach((f) => { // reparto óptimo: bloques parejos, sin acabar en palabra floja
    const n = f.length, c = [0], de = [0];
    for (let j = 1; j <= n; j++) { c[j] = 1e9; for (let i = Math.max(0, j - 5); i < j; i++) { const g = f.slice(i, j), L = g.reduce((q, p) => q + p.w.length + 1, -1); if (L > 27 && g.length > 1) continue; const k = c[i] + 1 + ((L - 17) / 9) ** 2 + (j < n && FLOJA.test(g[g.length - 1].w) ? 3 : 0); if (k < c[j]) { c[j] = k; de[j] = i; } } }
    const r: Pal[][] = []; for (let j = n; j > 0; j = de[j]) r.unshift(f.slice(de[j], j)); o.push(...r);
  });
  return o.map((p, i) => ({p, t: p[0].t, e: Math.min(o[i + 1]?.[0].t ?? 1e4, p[p.length - 1].e + 0.35)}));
})();
export const LISTA = BLOQUES.map((b) => b.p.map((p) => p.w).join(' '));
const Subs: React.FC<{T: number}> = ({T}) => { const b = BLOQUES.find((q) => T >= q.t - 0.04 && T < q.e); if (!b) return null; const y = [...ESCENAS].reverse().find((s) => b.t >= s.t0 - 0.02)?.subs ?? 1330, k = cl((T - b.t + 0.04) / 0.14); return <div style={{position: 'absolute', left: 90, right: 90, top: y, transform: `translateY(-50%) scale(${0.94 + 0.06 * k})`, opacity: 0.3 + 0.7 * k, textAlign: 'center', fontFamily: 'MontserratV', fontWeight: 800, fontSize: 67, lineHeight: 1.14, letterSpacing: 0.4, textTransform: 'uppercase', textWrap: 'balance' as never}}>{b.p.map((p, i) => { const d = T >= p.t - 0.05, c = CLAVE.test(p.w.replace(/[¿?¡!]/g, '')); return <span key={i} style={{color: d ? (c ? '#f0ac38' : '#fff') : 'rgba(255,255,255,.62)', textShadow: '0 3px 5px rgba(10,12,28,.85), 0 0 22px rgba(10,12,28,.6)', WebkitTextStroke: '6px rgba(20,24,46,.55)', paintOrder: 'stroke fill'}}>{p.w}{i < b.p.length - 1 ? ' ' : ''}</span>; })}</div>; };

const TIT: {a: string; b?: string; t: number; d: number; y: number; e?: number}[] = [
  {a: '20 veces', t: A('veinte veces Yo') + 0.05, d: 1.5, y: 360}, {a: 'El sello de', b: 'los Fundadores', t: A('El sello de los') - 0.05, d: 1.9, y: 300}, {a: '100 años', t: A('Cien años de barro'), d: 1.7, y: 330}, {a: 'Falta', b: 'un diente', t: A('le faltaba un diente') + 0.2, d: 1.5, y: 330}, {a: 'Intento', b: '12', t: A('A la número doce', 2), d: 1.7, y: 330}, {a: 'Izquierda', t: A('Izquierda Giró un poco') - 0.05, d: 1.6, y: 330}, {a: 'Dos llaves', b: 'a la vez', t: A('las dos llaves giran', 1), d: 2.0, y: 330}];
const Titulos: React.FC<{T: number}> = ({T}) => <>{TIT.map((q, i) => { const x = T - q.t; if (x < 0 || x > q.d) return null; const o = R(x, 0, 0.35) * (1 - R(x, q.d - 0.35, 0.35)), L = (s: string, c: string, k: number) => <div style={{color: c, transform: `translateY(${(1 - R(x, k, 0.5)) * 26}px)`, opacity: R(x, k, 0.4)}}>{s}</div>; return <div key={i} style={{position: 'absolute', left: 60, right: 60, top: q.y, transform: 'translateY(-50%)', opacity: o, textAlign: 'center', fontFamily: 'CormorantV', fontWeight: 700, fontSize: 132, lineHeight: 0.98, letterSpacing: 3, textTransform: 'uppercase', fontVariantNumeric: 'lining-nums', textShadow: '0 5px 10px rgba(12,14,32,.75), 0 0 46px rgba(12,14,32,.55)'}}>{L(q.a, q.b ? '#edf1f8' : '#eeb047', 0)}{q.b && L(q.b, '#eeb047', 0.14)}</div>; })}</>;

const Plano: React.FC<React.PropsWithChildren<{L: Ilum}>> = ({L, children}) => <LC.Provider value={L}><svg viewBox="0 0 1080 1920" width={1080} height={1920}><Defs L={L} />{children}</svg></LC.Provider>;
export const Parte3: React.FC<{voz?: boolean; base?: boolean}> = ({voz = false, base = false}) => {
  const T = useCurrentFrame() / FPS, s = [...ESCENAS].reverse().find((q) => T >= q.t0) ?? ESCENAS[0], t1 = s.t1 > 1e3 ? FIN : s.t1, ne = 1 - R(T, FIN - 1.05, 1.0);
  const i = ESCENAS.indexOf(s), p = ESCENAS[i - 1], q = s.q?.(), ant = p && T < s.t0 + FU ? {C: p.C, luz: p.luz, T, t0: p.t0, t1: p.t1, desde: s.t0} : q && T >= q && T < q + FU ? {C: s.C, luz: {...s.luz, k: s.luz.k + 'q'}, T: q - 0.002, t0: s.t0, t1, desde: q} : null;
  return <AbsoluteFill style={{backgroundColor: '#0c0f20'}}>
    <AbsoluteFill><Plano L={s.luz}><s.C T={T} t0={s.t0} t1={t1} /><Motas t={T} /></Plano></AbsoluteFill>
    {/* fundido corto con el plano anterior */}
    {ant && <AbsoluteFill style={{opacity: 1 - R(T, ant.desde, FU)}}><Plano L={ant.luz}><ant.C T={ant.T} t0={ant.t0} t1={ant.t1} /></Plano></AbsoluteFill>}
    {/* papel, grano y viñeta; con `base` se omiten y los pone tools/acabado.c, mucho más rápido */}
    {!base && <>
    <Img src={staticFile('acuarela.png')} style={{position: 'absolute', width: 1080, height: 1920, mixBlendMode: 'soft-light', opacity: 0.95}} />
    <AbsoluteFill style={{backgroundImage: `url(${staticFile('grano.png')})`, backgroundPosition: `${(Math.floor(T * 10) * 137) % 540}px ${(Math.floor(T * 10) * 211) % 540}px`, mixBlendMode: 'overlay', opacity: 0.28}} />
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 78% 66% at 50% 50%, rgba(14,18,42,0) 45%, rgba(14,18,42,.42) 100%)'}} />
    </>}
    <Titulos T={T} /><Subs T={T} />
    <div style={{position: 'absolute', top: 232, width: '100%', textAlign: 'center', fontFamily: 'CormorantV', fontWeight: 700, fontSize: 37, letterSpacing: 8, color: '#eef1f8', textShadow: '0 2px 6px rgba(12,14,32,.8)', opacity: 1 - R(T, 2.5, 0.5), textTransform: 'uppercase', fontVariantNumeric: 'lining-nums'}}>Cuatro mil votos · Parte 3</div>
    <AbsoluteFill style={{backgroundColor: '#05060d', opacity: 1 - ne}} />{voz && <Audio src={staticFile('voz.wav')} />}
  </AbsoluteFill>;
};
registerRoot(() => <Composition id="Parte3" component={Parte3 as never} width={1080} height={1920} fps={FPS} durationInFrames={TOTAL} defaultProps={{voz: false, base: false}} />);
