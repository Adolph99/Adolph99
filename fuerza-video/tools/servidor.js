// Sirve el proyecto y abre la página en Chromium. Devuelve {page, cerrar}.
const http = require('http'), fs = require('fs'), path = require('path'), {chromium} = require('playwright'), R = path.join(__dirname, '..'), TIPO = {'.js': 'text/javascript', '.html': 'text/html', '.ttf': 'font/ttf', '.png': 'image/png'};
exports.abrir = async (w, h, q = '') => {
  const s = http.createServer((a, b) => {const p = path.normalize(path.join(R, decodeURIComponent(a.url.split('?')[0]))); if (!p.startsWith(R) || !fs.existsSync(p)) {b.writeHead(404); return b.end();} b.writeHead(200, {'content-type': TIPO[path.extname(p)] || 'application/octet-stream'}); b.end(fs.readFileSync(p));}); await new Promise(r => s.listen(0, '127.0.0.1', r));
  const n = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']}), page = await n.newPage({viewport: {width: 400, height: 700}}); page.on('console', m => {if (m.type() === 'error' || process.env.VER) console.log('·', m.text().slice(0, 1500));}); page.on('pageerror', e => console.log('ERROR', e.stack || e.message));
  await page.goto(`http://127.0.0.1:${s.address().port}/index.html?w=${w}&h=${h}&${q}`); await page.waitForFunction('window.listo || window.fallo', null, {timeout: 60000}); return {page, cerrar: async () => {await n.close(); s.close();}};
};
