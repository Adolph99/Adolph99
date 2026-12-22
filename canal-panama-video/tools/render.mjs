// node tools/render.mjs [S01 S05 …]  → rinde cada escena en out/partes/ (sin nombres: las que falten) y monta out/canal.mp4 con public/mezcla.wav
import {bundle} from '@remotion/bundler';
import {openBrowser, renderMedia, selectComposition} from '@remotion/renderer';
import {execFileSync} from 'node:child_process';
import {existsSync, mkdirSync, renameSync, rmSync, writeFileSync} from 'node:fs';
import path from 'node:path';
import {SCENES, FPS, DURATION} from './_timing.mjs';
const pide = process.argv.slice(2), P = path.resolve('out/partes'); mkdirSync(P, {recursive: true}); const chromiumOptions = {gl: 'swangle'}, browserExecutable = '/opt/pw-browsers/chromium_headless_shell', to = 240000;
const ini = SCENES.map((s) => Math.round(s.from * FPS)); ini.push(Math.round(DURATION * FPS));
const toca = SCENES.map((s, i) => ({id: s.id, a: ini[i], b: ini[i + 1] - 1})).filter((s) => pide.includes(s.id) || !existsSync(`${P}/${s.id}.mp4`));
if (toca.length) {
  const serveUrl = await bundle({entryPoint: path.resolve('src/index.tsx')});
  await Promise.all(Array.from({length: Number(process.env.EN ?? 4)}, async () => {for (let s; (s = toca.shift()); ) {const t = Date.now(), browser = await openBrowser('chrome', {browserExecutable, chromiumOptions}); const composition = await selectComposition({serveUrl, id: 'Canal', puppeteerInstance: browser, chromiumOptions, timeoutInMilliseconds: to});
    await renderMedia({serveUrl, composition, codec: 'h264', crf: 15, muted: true, frameRange: [s.a, s.b], outputLocation: `${P}/_${s.id}.mp4`, concurrency: toca.length ? 1 : 3, imageFormat: 'jpeg', jpegQuality: 95, puppeteerInstance: browser, chromiumOptions, timeoutInMilliseconds: to, logLevel: 'error', x264Preset: 'medium'}); renameSync(`${P}/_${s.id}.mp4`, `${P}/${s.id}.mp4`); await browser.close({silent: true}); console.log(s.id, s.b - s.a + 1, 'fotogramas', ((Date.now() - t) / 1000).toFixed(0) + ' s');}}));
  rmSync(serveUrl, {recursive: true, force: true});
}
const faltan = SCENES.filter((s) => !existsSync(`${P}/${s.id}.mp4`)).map((s) => s.id); if (faltan.length) {console.log('faltan', faltan.join(' ')); process.exit(0);}
writeFileSync(`${P}/l.txt`, SCENES.map((s) => `file '${P}/${s.id}.mp4'`).join('\n')); const au = existsSync('public/mezcla.wav') ? ['-i', 'public/mezcla.wav', '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k'] : [];
execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', `${P}/l.txt`, ...au, '-c:v', 'copy', '-movflags', '+faststart', '-t', String(DURATION), 'out/canal.mp4']); console.log('out/canal.mp4');
