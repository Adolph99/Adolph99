// Sirve el proyecto, compila src/ y abre la página en Chromium. Lo usan muestra.mjs y render.mjs.
import http from 'node:http'; import {readFile} from 'node:fs/promises'; import {createRequire} from 'node:module'; import path from 'node:path'; import {execSync} from 'node:child_process';
import {buildSync} from 'esbuild';
const require = createRequire(import.meta.url); let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const T = {'.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg'};
export async function abrir(ancho, alto, {compila = true, entrada = 'src/app.js'} = {}) {
  if (compila) buildSync({entryPoints: [entrada], bundle: true, outfile: 'out/app.js', format: 'iife', logLevel: 'error'});
  const s = http.createServer(async (q, r) => { try { const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(process.cwd(), u === '/' ? 'tools/pagina.html' : u), b = await readFile(f); r.writeHead(200, {'content-type': T[path.extname(f)] ?? 'application/octet-stream'}); r.end(b); } catch { r.writeHead(404); r.end(); } });
  await new Promise((k) => s.listen(0, k));
  const b = await pw.chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog', '--js-flags=--max-old-space-size=6000']});
  const p = await b.newPage({viewport: {width: 1080, height: 1920}}); p.setDefaultTimeout(0);
  p.on('console', (m) => ['error', 'log'].includes(m.type()) && console.log('[pág]', m.text().slice(0, 600))); p.on('pageerror', (e) => console.log('[error]', e.stack?.slice(0, 800)));
  await p.goto(`http://localhost:${s.address().port}/`); await p.evaluate(([w, h]) => window.iniciar(w, h), [ancho, alto]);
  return {p, cerrar: async () => { await b.close(); s.close(); }};
}
