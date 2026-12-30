// node tools/render.mjs borrador|final   → out/plana_borrador.mp4 (540×960) u out/plana_final.mp4 (1080×1920 a 60 cuadros por segundo; FPS=30 para cambiarlo)
// HASTA=10 node tools/render.mjs final → solo los 10 primeros segundos, en out/plana_prueba.mp4
// Reparte el vídeo en trozos entre 4 navegadores. Si se corta, al relanzarlo reaprovecha los trozos ya hechos (salvo que cambie el código, los datos o los tiempos).
import {bundle} from '@remotion/bundler';
import {openBrowser, renderMedia, selectComposition} from '@remotion/renderer';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {existsSync, mkdirSync, readFileSync, readdirSync, renameSync, statSync, writeFileSync} from 'node:fs';
import path from 'node:path';
const _l = console.log; const callar = (f) => (...a) => (/memory/i.test(String(a[0])) ? 0 : f(...a)); console.log = callar(_l); console.warn = callar(console.warn);
const final = process.argv[2] === 'final', modo = final ? 'final' : 'borrador', FPS = Number(process.env.FPS ?? (final ? 60 : 30)), TR = final ? 60 : 90, inputProps = {mudo: true, borrador: !final, nativo: final, fps: FPS}, gl = {chromiumOptions: {gl: 'swangle'}, timeoutInMilliseconds: 180000};
const hash = createHash('sha1').update(modo + FPS + 'n'); const suma = (d) => readdirSync(d).sort().forEach((f) => {const p = path.join(d, f); statSync(p).isDirectory() ? suma(p) : hash.update(f).update(readFileSync(p));}); suma('src'); suma('public/datos');
const dir = path.resolve('out/trozos', `${modo}-${hash.digest('hex').slice(0, 10)}`); mkdirSync(dir, {recursive: true}); const t0 = Date.now();
const serveUrl = await bundle({entryPoint: path.resolve('src/index.tsx'), outDir: path.join(dir, 'web')});
const abrir = () => openBrowser('chrome', {browserExecutable: '/opt/pw-browsers/chromium_headless_shell', chromiumOptions: gl.chromiumOptions}); const bs = await Promise.all([0, 1, 2, 3].map(abrir));
const composition = await selectComposition({serveUrl, id: 'Plana', inputProps, puppeteerInstance: bs[0], ...gl}), F = Math.min(composition.durationInFrames, Math.round(Number(process.env.HASTA ?? 1e6) * FPS)); const trozos = []; for (let a = 0; a < F; a += TR) trozos.push([a, Math.min(F, a + TR) - 1]);
const nom = (a) => path.join(dir, `${String(a).padStart(5, '0')}.mp4`), cola = trozos.filter(([a]) => !existsSync(nom(a))); let hechos = trozos.length - cola.length; console.log(`${F} fotogramas, ${trozos.length} trozos (${hechos} ya hechos)`);
await Promise.all(bs.map(async (puppeteerInstance) => {while (cola.length) {const [a, b] = cola.shift(); for (let n = 0; ; n++) try {const tmp = nom(a).replace('.mp4', '.tmp.mp4'); await renderMedia({serveUrl, composition, inputProps, codec: 'h264', muted: true, frameRange: [a, b], outputLocation: tmp, scale: final ? 1 : 0.5, crf: final ? 17 : 22, imageFormat: 'jpeg', jpegQuality: 92, concurrency: 1, puppeteerInstance, logLevel: 'error', ...gl}); renameSync(tmp, nom(a)); console.log(`${++hechos}/${trozos.length}  ${((Date.now() - t0) / 1000).toFixed(0)} s`); break;} catch (e) {if (n) throw e; console.log('reintento', a, String(e.message).slice(0, 200));}}}));
await Promise.all(bs.map((b) => b.close({silent: true}))); const lista = path.join(dir, 'lista.txt'); writeFileSync(lista, trozos.map(([a]) => `file '${nom(a)}'`).join('\n')); const out = `out/plana_${process.env.HASTA ? 'prueba' : modo}.mp4`;
execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, '-i', 'public/mezcla.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', String(F / FPS), '-movflags', '+faststart', out]); console.log('listo', out, ((Date.now() - t0) / 1000).toFixed(0) + ' s'); process.exit();
