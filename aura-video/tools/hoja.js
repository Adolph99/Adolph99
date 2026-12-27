// Hoja de contacto: node tools/hoja.js salida.jpg página ancho columnas t t t…
const {abrir} = require('./servidor'), fs = require('fs'), {execFileSync} = require('child_process'), os = require('os'), path = require('path');
(async () => {const [, , sal, p, W, C, ...T] = process.argv, H = Math.round(W * 16 / 9), {page, cerrar} = await abrir(+W, H, 'p=' + p + '&ss=' + (process.env.SS || 1) + (process.env.MARCO ? '&marco=1' : '')), d = fs.mkdtempSync(path.join(os.tmpdir(), 'hoja')); let i = 0, t0 = Date.now();
  for (const t of T) {const u = await page.evaluate(t => window.foto(t), +t); fs.writeFileSync(`${d}/${String(i++).padStart(3, 0)}.jpg`, Buffer.from(u.split(',')[1], 'base64'));} console.log(((Date.now() - t0) / T.length).toFixed(0), 'ms/cuadro'); await cerrar();
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', `${d}/%03d.jpg`, '-vf', `tile=${C}x${Math.ceil(T.length / C)}:padding=4`, '-frames:v', '1', '-q:v', '3', sal]); fs.rmSync(d, {recursive: true});})();
