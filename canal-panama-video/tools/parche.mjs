import {bundle} from '@remotion/bundler';
import {openBrowser, renderMedia, selectComposition} from '@remotion/renderer';
import path from 'node:path';
import {mkdirSync, writeFileSync} from 'node:fs';
import {CAPTIONS as C, FPS, palabras} from './_timing.mjs';
const P = path.resolve('out/parches'); mkdirSync(P, {recursive: true}); const R = [];
for (let i = 1; i < C.length; i++) {const a = C[i].a + palabras(C[i].id)[0], f = C[i - 1].b + 0.25; if (f > a + 0.001) R.push({id: C[i].id, a: Math.floor(a * FPS) - 1, b: Math.ceil(f * FPS) + 8});}
writeFileSync(`${P}/r.json`, JSON.stringify(R)); console.log(JSON.stringify(R));
const chromiumOptions = {gl: 'swangle'}, browserExecutable = '/opt/pw-browsers/chromium_headless_shell', to = 240000;
const serveUrl = await bundle({entryPoint: path.resolve('src/index.tsx')}), q = [...R];
await Promise.all([0, 1, 2].map(async () => {for (let s; (s = q.shift()); ) {const browser = await openBrowser('chrome', {browserExecutable, chromiumOptions}); const composition = await selectComposition({serveUrl, id: 'Canal', puppeteerInstance: browser, chromiumOptions, timeoutInMilliseconds: to});
  await renderMedia({serveUrl, composition, codec: 'h264', crf: 12, muted: true, frameRange: [s.a, s.b], outputLocation: `${P}/${s.id}.mp4`, concurrency: 1, imageFormat: 'jpeg', jpegQuality: 95, puppeteerInstance: browser, chromiumOptions, timeoutInMilliseconds: to, logLevel: 'error'}); await browser.close({silent: true}); console.log(s.id, 'ok');}}));
