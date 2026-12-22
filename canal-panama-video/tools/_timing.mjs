// Lee src/timing.ts desde Node. Con --json lo imprime (para mezcla.py).
import {execFileSync} from 'node:child_process';
const m = await import('data:text/javascript,' + encodeURIComponent(execFileSync('npx', ['esbuild', 'src/timing.ts', '--format=esm']).toString()));
export const {SCENES, CAPTIONS, DURATION, FPS, VOZ, EN_GUION, palabras} = m;
if (process.argv.includes('--json')) console.log(JSON.stringify({SCENES, CAPTIONS, DURATION, VOZ, EN_GUION}));
