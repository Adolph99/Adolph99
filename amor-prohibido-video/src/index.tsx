import {Composition, registerRoot} from 'remotion';
import {Video} from './Video';
import {DURATION, FPS} from './timing';
registerRoot(() => <Composition id="AmorProhibido" component={Video} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(DURATION * FPS)} />);
