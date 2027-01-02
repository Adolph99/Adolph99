// node tools/muestra.mjs salida.png t1 t2 …  → hoja de contactos (ANCHO=540 por defecto)
import {abrir} from './servidor.mjs'; import {writeFileSync, mkdirSync, rmSync} from 'node:fs'; import {execFileSync} from 'node:child_process';
const [out, ...ts] = process.argv.slice(2), W = Number(process.env.ANCHO ?? 540), H = W * 16 / 9, d = `out/m${process.pid}`; mkdirSync(d, {recursive: true});
const {p, cerrar} = await abrir(W, H); let i = 0; for (const t of ts) { const a = Date.now(), u = await p.evaluate((f) => window.fotograma(f), Math.round(Number(t) * 30)); writeFileSync(`${d}/${String(i++).padStart(3, '0')}.jpg`, Buffer.from(u.split(',')[1], 'base64')); console.log(t, Date.now() - a, 'ms'); }
await cerrar(); const c = Math.min(ts.length, Number(process.env.COL ?? 5)); execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', `${d}/%03d.jpg`, '-vf', `format=rgb24,tile=${c}x${Math.ceil(ts.length / c)}:padding=4`, '-frames:v', '1', out]); rmSync(d, {recursive: true});
