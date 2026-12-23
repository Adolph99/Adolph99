// node tools/render.mjs D02 D04 …  → out/tramos/Dxx.mp4 (sin audio), un tramo por escena; Dxxh = sus 7 primeros fotogramas
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';
import {mkdirSync, readFileSync, renameSync} from 'node:fs';
import path from 'node:path';
const src = readFileSync('src/timing.ts', 'utf8'), DUR = Number(src.match(/DURATION\s*=\s*([\d.]+)/)[1]);
const SC = [...src.matchAll(/id: '(D\d\d)', from: ([\d.]+), to: ([\d.]+|DURATION)/g)].map((m) => [m[1], Number(m[2]), m[3] === 'DURATION' ? DUR : Number(m[3])]);
const C = Number(process.env.C ?? 2), dir = path.resolve('out/tramos'); mkdirSync(dir, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/index.tsx')}), o = {serveUrl, browserExecutable: '/opt/pw-browsers/chromium_headless_shell', chromiumOptions: {gl: 'swangle'}, timeoutInMilliseconds: 180000};
const composition = await selectComposition({...o, id: 'Doss'});
const F = (x) => Math.round(x * 30), HEAD = 7; // cada escena se funde 6 fotogramas con la anterior: «Dxxh» = arranque (depende de ambas), «Dxx» = cuerpo
for (const arg of process.argv.slice(2)) {
  const h = arg.endsWith('h'), [id, a, b] = SC.find((s) => s[0] === arg.slice(0, 3)), first = id === 'D01', f0 = h || first ? F(a) : F(a) + HEAD, f1 = h ? F(a) + HEAD - 1 : F(b) - 1, T = Date.now(), tmp = path.join(dir, `${arg}.tmp.mp4`);
  await renderMedia({...o, composition, codec: 'h264', crf: 12, x264Preset: 'veryfast', pixelFormat: 'yuv420p', imageFormat: 'jpeg', jpegQuality: 95, muted: true, frameRange: [f0, f1], concurrency: C, outputLocation: tmp});
  renameSync(tmp, path.join(dir, `${arg}.mp4`)); console.log(arg, f0, f1, `${((Date.now() - T) / 1000 / (f1 - f0 + 1)).toFixed(2)} s/fotograma`);
}
