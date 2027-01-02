// Abre cada GLB/VRM y le hace una foto en miniaturas/; apunta tamaño y triángulos en miniaturas/datos.json. node herramientas/miniaturas.mjs [filtro] [parte/partes]
import {readdir, writeFile, mkdir, stat} from 'node:fs/promises'; import path from 'node:path'; import {RAIZ, abrir} from './navegador.mjs';
export const VISTA = {}; // ajustes por modelo: giro, alza, zoom, k (desplaza el centro), anim
try {Object.assign(VISTA, (await import('./vistas.mjs')).default);} catch {}
const fil = process.argv[2] ?? '', [a, n] = (process.argv[3] ?? '0/1').split('/').map(Number), L = [];
for (const c of ['modelos', 'personajes', 'escenarios']) for (const f of (await readdir(path.join(RAIZ, c), {recursive: true})).sort()) if (/\.(glb|vrm)$/.test(f) && !/mixamo/.test(f)) L.push(c + '/' + f);
const {p, cerrar} = await abrir('herramientas/visor.js', {ancho: 520, alto: 520}), D = {};
for (const f of L.filter(x => x.includes(fil)).filter((_, i) => i % n === a)) {
  const nom = f.replace(/\.\w+$/, ''), v = VISTA[path.basename(nom)] ?? {}; try {const r = await p.evaluate(([u, o]) => window.dibuja(u, o), ['/' + f, {w: 520, h: 520, escena: f.startsWith('esc'), ...v}]), s = path.join(RAIZ, 'miniaturas', nom + '.jpg'); await mkdir(path.dirname(s), {recursive: true}); await writeFile(s, Buffer.from(r.u.split(',')[1], 'base64')); delete r.u; r.kb = Math.round((await stat(path.join(RAIZ, f))).size / 1024); D[f] = r; console.log(f, JSON.stringify(r));} catch (e) {console.log('FALLO', f, String(e.message).slice(0, 300)); process.exitCode = 1;}
}
await writeFile(path.join(RAIZ, 'out', `datos_${a}.json`), JSON.stringify(D)); await cerrar();
