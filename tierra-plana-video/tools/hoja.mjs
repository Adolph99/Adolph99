// node tools/hoja.mjs salida.png [escala] seg seg ...   → hoja de contactos con fotogramas en esos segundos (sin sonido)
// «S03» = 6 fotogramas repartidos por esa escena
const _l = console.warn; console.warn = (...a) => /memory/i.test(String(a[0])) ? 0 : _l(...a); console.log = ((f) => (...a) => /memory/i.test(String(a[0])) ? 0 : f(...a))(console.log);
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import {execFileSync} from 'node:child_process';
import {mkdtempSync, readFileSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import path from 'node:path';
const [out, esc, ...arg] = process.argv.slice(2); const T = JSON.parse(readFileSync('src/tiempos.json')).escenas, N = Number(process.env.N ?? 5);
const times = arg.flatMap((s) => {if (!/^S/.test(s)) return [Number(s)]; const w = T[s], a = w[0][1], b = w[w.length - 1][2]; return Array.from({length: N}, (_, i) => a + ((b - a) * (i + 0.35)) / N);});
const FPS = Number(process.env.FPS ?? 30), dir = mkdtempSync(path.join(tmpdir(), 'hoja-')), gl = {chromiumOptions: {gl: 'swangle'}, timeoutInMilliseconds: 120000}, inputProps = {mudo: true, borrador: !!process.env.BOR, fps: FPS, nativo: !!process.env.NAT}; // BOR=1 → 3D a menor resolución, más rápido
const serveUrl = await bundle({entryPoint: path.resolve('src/index.tsx'), outDir: path.join(dir, 'b')});
const bs = await Promise.all([0, 1, 2].map(() => openBrowser('chrome', {browserExecutable: '/opt/pw-browsers/chromium_headless_shell', chromiumOptions: gl.chromiumOptions})));
const composition = await selectComposition({serveUrl, id: 'Plana', inputProps, puppeteerInstance: bs[0], ...gl}); const q = times.map((s, i) => [i, s]);
await Promise.all(bs.map(async (puppeteerInstance) => {while (q.length) {const [i, s] = q.shift(), t0 = Date.now(); try {await renderStill({serveUrl, composition, inputProps, frame: Math.min(composition.durationInFrames - 1, Math.round(s * FPS)), output: path.join(dir, `${String(i).padStart(3, '0')}.png`), scale: Number(esc), puppeteerInstance, onBrowserLog: (l) => /error/i.test(l.type) && console.log(l.text.slice(0, 900)), ...gl}); console.log(s.toFixed(2), ((Date.now() - t0) / 1000).toFixed(1) + 's');} catch (e) {console.log('FALLO', s, String(e.message).slice(0, 600)); process.exitCode = 1;}}}));
await Promise.all(bs.map((b) => b.close({silent: true}))); const cols = Number(process.env.COLS ?? Math.min(N * 2, times.length));
execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', '1', '-i', path.join(dir, '%03d.png'), '-vf', `tile=${cols}x${Math.ceil(times.length / cols)}:padding=6`, '-frames:v', '1', out]); rmSync(dir, {recursive: true}); process.exit();
