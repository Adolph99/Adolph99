// Modelos y escenarios de three.js -> GLB. node herramientas/exporta_escenas.mjs [filtro]
import {writeFile, mkdir} from 'node:fs/promises'; import path from 'node:path'; import {RAIZ, abrir} from './navegador.mjs';
const {p, cerrar} = await abrir('herramientas/escenas.js'), L = await p.evaluate(() => window.lista()), fil = process.argv[2] ?? '';
for (const [q, carpeta] of [['MODELOS', 'modelos'], ['ESCENARIOS', 'escenarios']]) for (const n of L[q].filter(x => x.includes(fil))) {
  try {const r = await p.evaluate(([a, b]) => window.exporta(a, b), [q, n]), f = path.join(RAIZ, carpeta, n + '.glb'), d = Buffer.from(r.b64, 'base64'); await mkdir(path.dirname(f), {recursive: true}); await writeFile(f, d); console.log(`${carpeta}/${n}.glb ${(d.length / 1024).toFixed(0)} KB, ${r.tri} triángulos, ${r.mallas} mallas, ${r.tam.join('×')}`, Object.keys(r.quitado).length ? JSON.stringify(r.quitado) : '');} catch (e) {console.log(`FALLO ${q}/${n}: ${String(e.message).slice(0, 500)}`); process.exitCode = 1;}
}
await cerrar();
