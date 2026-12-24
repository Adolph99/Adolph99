import React from 'react';
import {AbsoluteFill, Audio, Composition, interpolate, registerRoot, staticFile, useCurrentFrame, continueRender, delayRender} from 'remotion';
import fuente from '@fontsource/patrick-hand/files/patrick-hand-latin-400-normal.woff2';
import {Boil} from './ink';
import {Lado} from './Lado';
import {ManosAtras, ManosDelante, ManosGiradas, ManosVacias, Mensaje, Movil} from './Manos';
import {Despertar} from './Despertar';

export const FPS = 30, DUR = 926;
// Tandas de vibración y avisos: los mismos tiempos que usa tools/mezcla.py
export const VIB = [11.76, 13.77, 15.79, 17.80, 19.82, 21.76, 23.83, 25.85, 27.86, 29.88];
const AVISOS = [6.52, 8.72];

const h = delayRender('fuente');
new FontFace('Patrick Hand', `url(${fuente})`).load().then((f) => { document.fonts.add(f); continueRender(h); });

const lin = (t: number, a: number[], b: number[]) => interpolate(t, a, b, {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
const suave = (t: number, a: number, b: number) => { const k = lin(t, [a, b], [0, 1]); return k * k * (3 - 2 * k); };

const Capa: React.FC<{op: number; blur?: number; esc: number; dx: number; dy: number; children: React.ReactNode}> = ({op, blur = 0, esc, dx, dy, children}) =>
  op <= 0.001 ? null : (
    <AbsoluteFill style={{opacity: op, filter: blur > 0.15 ? `blur(${blur}px)` : undefined}}>
      <svg viewBox="-60 -60 1200 2040" width={1200} height={2040} style={{position: 'absolute', left: -60, top: -60}}><g transform={`translate(${dx} ${dy}) scale(${esc})`}>{children}</g></svg>
    </AbsoluteFill>
  );

const CHAT1: Mensaje[] = [{en: -9, mia: true, w: 170}, {en: -9, w: 224}, {en: -9, mia: true, w: 172}, {en: -9, w: 152, h: 28}, {en: -9, w: 78, h: 28}, {en: -9, mia: true, w: 176}, {en: -9, mia: true, w: 134, h: 28}, {en: 0, w: 230}, {en: 5.35, mia: true, w: 168}];
const CHAT2: Mensaje[] = [...CHAT1.slice(2).map((m) => ({...m, en: -9})), {en: -9, w: 120, h: 28}, {en: -9, w: 196}];
// teclas que pulsa: [segundo, tecla, pulgar]
const TECLAS: [number, string, number][] = [[4.28, 'y', 1], [4.44, 'a', 0], [4.62, ' ', 1], [4.78, 'v', 0], [4.94, 'o', 1], [5.1, 'y', 1], [10.72, 't', 0], [10.88, 'e', 0], [11.04, ' ', 1], [11.2, 'q', 0], [11.36, 'u', 1], [11.5, 'i', 1]];

const Escena: React.FC = () => {
  const f = useCurrentFrame(), t = f / FPS;
  const boil = Math.floor(f / 7) % 3;
  const flotX = Math.sin(t * 0.9) * 4, flotY = Math.sin(t * 1.25 + 1) * 5;
  const enVib = VIB.some((v) => t >= v && t < v + 0.98);
  const tiembla = enVib ? Math.sin(f * 2.4) * 2.2 : 0;

  // plano de lado
  const lado = lin(t, [0, 1], [0, 1]) * (t < 3.95 ? 1 : 0) + (t >= 6.2 && t < 10.4 ? lin(t, [6.25, 7], [0, 1]) : 0);
  const escL = 1.03 + (t < 5 ? t * 0.006 : (t - 6) * 0.006);
  const luz = AVISOS.reduce((m, a) => Math.max(m, lin(t, [a, a + 0.08, a + 1.3], [0, 1, 0])), 0);
  const sonrisa = suave(t, 8.95, 9.3);

  // manos con móvil
  const movil = (t >= 3.95 && t < 6.6 ? 1 - lin(t, [6, 6.45], [0, 1]) : 0) + (t >= 10.4 && t < 15.4 ? 1 : 0);
  const soloMovil = 1 - suave(t, 14.7, 15.25);
  const pul = [0, 0]; let tecla = '', n = 0;
  for (const [s, c, p] of TECLAS) {
    pul[p] = Math.max(pul[p], lin(t, [s - 0.09, s, s + 0.03, s + 0.13], [0, 1, 1, 0]));
    if (t >= s && t < s + 0.1) tecla = c;
    if (t >= s && (t < 6.6) === (s < 6.6)) n++;
  }
  const enviado = t > 5.35 && t < 7;
  const llamada = suave(t, 11.7, 11.95);
  const blurM = lin(t, [13.7, 14.7, 15.4, 16, 17.3], [0, 5.5, 8, 6.5, 0]);

  // manos vacías y giradas
  const giro = suave(t, 17.38, 17.78) * (1 - suave(t, 18.32, 18.68)) + suave(t, 19.15, 19.65);
  const vacias = t >= 14.55 && t < 20.5 ? 1 : 0;
  const blurV = t < 17.4 ? blurM : lin(t, [18.3, 18.45, 18.85, 18.97], [0, 7, 7, 0]);

  // despertar
  const D = t >= 20.7;
  const pulso = 0.5 + 0.5 * Math.cos(((t - 25) / 3.05) * Math.PI * 2);
  const mez = (a: number, b: number) => Math.round(a + (b - a) * pulso);
  const pared = `rgb(${mez(176, 208)},0,${mez(58, 82)})`;
  const blurD = Math.max(lin(t, [22.35, 22.55, 22.85], [0, 9, 0]), lin(t, [22.95, 23.12, 23.3], [0, 7, 0]), lin(t, [23.4, 23.48, 23.58], [0, 3, 0]), lin(t, [28.85, 29.02, 29.35], [0, 9, 0]), lin(t, [29.45, 29.68, 29.8], [0, 6, 0]), lin(t, [20.8, 22], [7, 0]));

  const negro = Math.max(
    lin(t, [3.72, 3.92, 3.97, 4.25], [0, 1, 1, 0]), lin(t, [10.15, 10.36, 10.42, 10.68], [0, 1, 1, 0]),
    lin(t, [19.25, 20.4, 20.8, 22.3], [0, 1, 1, 0]), lin(t, [30, 30.86], [0, 1]));

  const E = 1.22, dx = 540 - 552 * E + flotX, dy = 800 - 467 * E + flotY;
  const acerca = 1 + lin(t, [10.4, 20], [0, 0.05]);
  const eM = E * (t > 10 ? acerca : 1), dxM = dx - 552 * (eM - E), dyM = dy - 560 * (eM - E);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Boil.Provider value={boil}>
        {!D ? (
          <>
            <AbsoluteFill style={{background: '#a10030'}} />
            <Capa op={lado} esc={escL} dx={540 - 540 * escL + flotX * 0.8} dy={410 - 500 * (escL - 1) + flotY * 0.8}><Lado sonrisa={sonrisa} luz={luz} dedo={Math.sin(t * 9) * (Math.sin(t * 1.7) > 0 ? 1 : 0.15)} resp={Math.sin(t * 2)} /></Capa>
            <Capa op={vacias * (1 - giro)} blur={blurV} esc={eM} dx={dxM} dy={dyM}><ManosVacias /></Capa>
            <Capa op={vacias * giro} esc={eM} dx={dxM} dy={dyM}>
              <ManosGiradas b1={t < 19 ? lin(t, [17.4, 17.85, 18.15, 18.35], [5, 0, 0, 6]) : lin(t, [19.2, 19.7], [2, 9])} b2={t < 19 ? lin(t, [17.4, 17.85, 18, 18.15], [5, 0, 0, 7]) : lin(t, [19.2, 19.6], [2, 9])} />
            </Capa>
            {movil > 0 && soloMovil > 0 && (
              <Capa op={movil * soloMovil} blur={blurM} esc={eM} dx={dxM + tiembla} dy={dyM}>
                <ManosAtras />
                <Movil hora="21:10" t={t} mensajes={t < 7 ? CHAT1 : CHAT2} scroll={0} llamada={llamada} tecla={tecla} escribe={enviado ? 0 : n / 6} />
                <ManosDelante a={pul[0] * 9} b={pul[1] * -9} />
              </Capa>
            )}
            <AbsoluteFill style={{background: 'radial-gradient(ellipse 88% 66% at 50% 46%, rgba(0,0,0,0) 38%, rgba(0,0,0,.42) 72%, rgba(0,0,0,.9) 118%)'}} />
          </>
        ) : (
          <Capa op={1} blur={blurD} esc={1.03 + (t - 21) * 0.004} dx={-540 * (0.03 + (t - 21) * 0.004)} dy={-780 * (0.03 + (t - 21) * 0.004)}>
            <Despertar pared={pared} vib={enVib ? f : 0} resp={Math.sin((t - 21) * 1.7)} boca={suave(t, 25.9, 26.3) * 5} brillo={enVib ? 1 : 0.2} />
          </Capa>
        )}
      </Boil.Provider>
      <AbsoluteFill style={{background: '#000', opacity: negro}} />
      <Audio src={staticFile('mezcla.wav')} />
    </AbsoluteFill>
  );
};

registerRoot(() => <Composition id="SinConexion" component={Escena} durationInFrames={DUR} fps={FPS} width={1080} height={1920} />);
