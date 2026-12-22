import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, Composition, Sequence, continueRender, delayRender, registerRoot} from 'remotion';
import {staticFile} from 'remotion';
import {fontsReady} from './fonts';
import {Built, FadeWrap, SceneStart, Stage} from './engine';
import {DURATION, FADE, FPS, SCENES} from './timing';
import {Overlay} from './Overlay';
const ctx = (require as unknown as {context: (d: string, r: boolean, x: RegExp) => {keys(): string[]; (k: string): {build: () => Built}}}).context('./scenes', false, /S\d\d\.tsx$/);
const MAP = Object.fromEntries(ctx.keys().map((k) => [k.slice(2, 5), ctx(k).build]));
const Video: React.FC = () => {
  const [ok, setOk] = useState(false); const [h] = useState(() => delayRender('fuentes'));
  useEffect(() => {fontsReady.then(() => {setOk(true);});}, []);
  useEffect(() => {if (ok) continueRender(h);}, [ok, h]);
  if (!ok) return null;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {SCENES.map(({id, from, to}) => {
        if (!MAP[id]) return null; const a = Math.round(from * FPS), b = Math.round(Math.min(DURATION, to + FADE) * FPS);
        return <Sequence key={id} name={id} from={a} durationInFrames={b - a}><SceneStart.Provider value={a / FPS}><FadeWrap from={from}><Stage id={id} build={MAP[id]} /></FadeWrap></SceneStart.Provider></Sequence>;
      })}
      <Overlay />
      <Audio src={staticFile('mezcla.wav')} />
    </AbsoluteFill>
  );
};
registerRoot(() => <Composition id="Granjero" component={Video} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(DURATION * FPS)} />);
