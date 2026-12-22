import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile} from 'remotion';
import './fonts';
import {DURATION, FADE, FPS, SCENES} from './timing';
import {SceneStart, ramp, useT} from './theme';
import {Captions} from './components/Captions';
import {Finish} from './components/Backdrop';
import {S01} from './scenes/S01'; import {S02} from './scenes/S02'; import {S03} from './scenes/S03'; import {S04} from './scenes/S04';
import {S05} from './scenes/S05'; import {S06} from './scenes/S06'; import {S07} from './scenes/S07'; import {S08} from './scenes/S08';
import {S09} from './scenes/S09'; import {S10} from './scenes/S10'; import {S11} from './scenes/S11'; import {S12} from './scenes/S12'; import {S13} from './scenes/S13';

const MAP: Record<string, React.FC> = {S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12, S13};
const FadeIn: React.FC<{from: number; children: React.ReactNode}> = ({from, children}) => {
  const t = useT();
  return <AbsoluteFill style={{opacity: from === 0 ? 1 : ramp(t, from, from + FADE)}}>{children}</AbsoluteFill>;
};
export const Video: React.FC = () => (
  <AbsoluteFill style={{background: '#0a0812'}}>
    {SCENES.map(({id, from, to}) => {
      const S = MAP[id]; const f0 = Math.round(from * FPS); const f1 = Math.round(Math.min(DURATION, to + FADE + 0.04) * FPS);
      return (
        <Sequence key={id} name={id} from={f0} durationInFrames={f1 - f0}>
          <SceneStart.Provider value={f0 / FPS}><FadeIn from={f0 / FPS}><S /></FadeIn></SceneStart.Provider>
        </Sequence>
      );
    })}
    <Finish />
    <Captions />
    <Audio src={staticFile('mezcla.wav')} />
  </AbsoluteFill>
);
