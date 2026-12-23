// node tools/render.mjs <escala> <salida.mp4> [desde s] [hasta s]   → vídeo sin audio
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';
import path from 'node:path';
const inputProps = {base: !!process.env.BASE};
const [esc, salida, a = '0', b = '1e9'] = process.argv.slice(2), o = {browserExecutable: '/opt/pw-browsers/chromium_headless_shell', chromiumOptions: {gl: process.env.GL === 'no' ? null : (process.env.GL ?? 'swangle')}, timeoutInMilliseconds: 180000};
const serveUrl = process.env.BUNDLE ?? (await bundle({entryPoint: path.resolve('src/index.tsx')})), composition = await selectComposition({...o, serveUrl, id: 'Parte3', inputProps}), T = Date.now();
await renderMedia({...o, inputProps, serveUrl, composition, codec: 'h264', crf: Number(process.env.CRF ?? 16), x264Preset: 'fast', pixelFormat: 'yuv420p', imageFormat: 'jpeg', jpegQuality: 95, muted: true, scale: Number(esc), frameRange: [Math.round(Number(a) * composition.fps), Math.min(composition.durationInFrames - 1, Math.round(Number(b) * composition.fps) - 1)], concurrency: Number(process.env.C ?? 4), outputLocation: salida});
console.log(salida, ((Date.now() - T) / 1000).toFixed(0) + ' s');
