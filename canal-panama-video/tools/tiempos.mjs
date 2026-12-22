// node tools/tiempos.mjs → lista escenas y frases con sus segundos
import {execFileSync} from 'node:child_process';
const js = execFileSync('npx', ['esbuild', 'src/timing.ts', '--format=esm']).toString();
const m = await import('data:text/javascript,' + encodeURIComponent(js));
for (const s of m.SCENES) {console.log(`${s.id}  ${s.from.toFixed(2)} → ${s.to.toFixed(2)}`); for (const c of m.CAPTIONS.filter((c) => c.scene === s.id)) console.log(`      ${c.id.padEnd(4)} ${c.a.toFixed(2)}–${c.b.toFixed(2)}  ${c.text.replace(/\*/g, '')}`);}
console.log('duración', m.DURATION);
