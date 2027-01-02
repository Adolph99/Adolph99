// node tools/espia.mjs salida.png segundo quien hueso x,y,z distancia …(repetir)  → primeros planos para revisar manos y caras
import {abrir} from './servidor.mjs'; import {writeFileSync, mkdirSync, rmSync} from 'node:fs'; import {execFileSync} from 'node:child_process';
const [out, ...a] = process.argv.slice(2), d = `out/e${process.pid}`; mkdirSync(d, {recursive: true}); const {p, cerrar} = await abrir(540, 960); const n = a.length / 5;
for (let i = 0; i < n; i++) {const [t, q, h, v, r] = a.slice(i * 5, i * 5 + 5), u = await p.evaluate(x => window.espia(...x), [Math.round(t * 30), q, h, v.split(',').map(Number), Number(r)]); writeFileSync(`${d}/${i}.jpg`, Buffer.from(u.split(',')[1], 'base64'));}
await cerrar(); execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', `${d}/%d.jpg`, '-vf', `tile=${Math.min(n, 6)}x${Math.ceil(n / 6)}:padding=4`, '-frames:v', '1', out]); rmSync(d, {recursive: true});
