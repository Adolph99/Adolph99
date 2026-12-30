import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, Composition, continueRender, delayRender, registerRoot, staticFile} from 'remotion';
import {fontsReady} from './fonts';
import {datosListos} from './datos';
import {Stage} from './engine';
import {build} from './scenes/toma';
import {DURATION, FPS} from './timing';
import {Overlay} from './Overlay';
const Video: React.FC<{mudo: boolean}> = ({mudo}) => {
  const [ok, setOk] = useState(false); const [h] = useState(() => delayRender('fuentes y datos'));
  useEffect(() => {Promise.all([fontsReady, datosListos()]).then(() => setOk(true));}, []);
  useEffect(() => {if (ok) continueRender(h);}, [ok, h]);
  if (!ok) return null;
  return (
    <AbsoluteFill style={{background: '#04101c'}}>
      <Stage id="toma" build={build} />
      <Overlay />
      {mudo ? null : <Audio src={staticFile('mezcla.wav')} />}
    </AbsoluteFill>
  );
};
registerRoot(() => <Composition id="Plana" component={Video} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(DURATION * FPS)} defaultProps={{mudo: false}} />);
