// node tools/stills.mjs <salida.png> <seg> <seg> ...   → hoja de contactos (4 por fila) con fotogramas en esos segundos
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import {execFileSync} from 'node:child_process';
import {mkdtempSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import path from 'node:path';
const [outFile, ...times] = process.argv.slice(2);
const dir = mkdtempSync(path.join(tmpdir(), 'stills-'));
const browserExecutable = '/opt/pw-browsers/chromium_headless_shell';
const serveUrl = await bundle({entryPoint: path.resolve('src/index.tsx'), outDir: path.join(dir, 'b')});
const browser = await openBrowser('chrome', {browserExecutable, chromiumOptions: {gl: 'swangle'}});
const composition = await selectComposition({serveUrl, id: 'Parte3', puppeteerInstance: browser, chromiumOptions: {gl: 'swangle'}, timeoutInMilliseconds: 120000});
const q = times.map((s, i) => [i, Number(s)]);
await Promise.all([0, 1, 2].map(async () => {
  while (q.length) {
    const [i, s] = q.shift();
    const T0 = Date.now(); await renderStill({serveUrl, composition, frame: Math.min(composition.durationInFrames - 1, Math.round(s * composition.fps)), output: path.join(dir, `${String(i).padStart(3, '0')}.jpg`), imageFormat: 'jpeg', scale: Number(process.env.ESC ?? 0.33), puppeteerInstance: browser, chromiumOptions: {gl: 'swangle'}, timeoutInMilliseconds: 120000});
    console.log(s, ((Date.now() - T0) / 1000).toFixed(1) + ' s');
  }
}));
await browser.close({silent: true});
execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', '1', '-i', path.join(dir, '%03d.jpg'), '-vf', `tile=${Math.min(6, times.length)}x${Math.ceil(times.length / 6)}:padding=8`, '-frames:v', '1', outFile]);
rmSync(dir, {recursive: true});
