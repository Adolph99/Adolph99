// Portacontenedores realista. Origen: centro del casco en la línea de flotación; proa hacia -z. Metros. Eslora 112, manga 20, calado 8.
import * as THREE from 'three';
import {clamp, lerp, rnd, smooth} from './engine';
import {V3, baranda, caja, cil, copias, mats} from './materiales';
export const ESL = 112, MANGA = 20, CAL = 8, CUB = 8.5;
const B = MANGA / 2;
/** Semimanga en u (0 popa → 1 proa) y altura y. */
const manga = (u: number, y: number) => {
  const v = clamp((y + CAL) / (CAL + CUB)), alto = smooth(clamp((y + 1) / (CUB + 4)));
  const pr = lerp(0.70, 0.80, alto), po = lerp(0.24, 0.04, smooth(clamp((v - 0.15) / 0.45)));
  let k = 1; if (u > pr) {const q = (u - pr) / (lerp(0.965, 1.0, alto) - pr); k = Math.pow(clamp(1 - Math.pow(q, lerp(1.7, 2.3, alto))), lerp(0.9, 0.62, alto));} else if (u < po) k = lerp(lerp(0.12, 0.86, smooth(clamp((v - 0.2) / 0.5))), 1, smooth(u / po));
  const pan = v < 0.13 ? Math.sqrt(1 - Math.pow(1 - v / 0.13, 2)) * 0.22 + 0.78 : 1; return B * k * pan;
};
const YS = [...Array.from({length: 14}, (_, i) => -CAL + Math.pow(i / 13, 1.5) * (CAL + 0.35)), 0.38, 0.42, 0.92, 0.96, 1.05]; // filas fijas hasta la franja blanca: queda recta en todo el casco
const LIB = ['#8e2f28', '#1f4f7a', '#2b6a4b', '#c9642a', '#d8d6cf', '#7a7f86', '#243a5e', '#a63d32', '#3f7f93', '#b8892f', '#5b2d3a', '#e3e1da'];
export type Barco = {g: THREE.Group; cubierta: number};
export const barco = (o: {semilla?: number; casco?: string; nombre?: string; pilas?: number; filas?: number} = {}): Barco => {
  const m = mats(), g = new THREE.Group(), sd = o.semilla ?? 1, NU = 128, NV = 30, P: number[] = [], U: number[] = [], Co: number[] = [], I: number[] = [];
  const borda = (u: number) => CUB + 3.6 * smooth(clamp((u - 0.8) / 0.12)) + 0.8 * smooth(clamp((0.1 - u) / 0.1)), zz = (u: number, y: number) => ESL / 2 - u * ESL - (u > 0.9 ? (u - 0.9) * 10 * clamp(y / CUB) * 3.2 : 0);
  const az = new THREE.Color(o.casco ?? '#15345a'), ro = new THREE.Color('#7e2a22'), bl = new THREE.Color('#e9e7e0');
  for (const s of [-1, 1]) for (let j = 0; j <= NV; j++) for (let i = 0; i <= NU; i++) {const u = i / NU, y = j <= 18 ? YS[j] : lerp(1.05, borda(u), (j - 18) / (NV - 18)), c = y < 0.4 ? ro : y < 0.94 ? bl : az; P.push(s * manga(u, y), y, zz(u, y)); U.push((u * ESL) / 40, (y + CAL) / 18); Co.push(c.r, c.g, c.b);}
  const n1 = (NU + 1) * (NV + 1); for (const s of [0, 1]) for (let j = 0; j < NV; j++) for (let i = 0; i < NU; i++) {const a = s * n1 + j * (NU + 1) + i, b = a + 1, c = a + NU + 1, d = c + 1; s ? I.push(a, c, b, b, c, d) : I.push(a, b, c, b, d, c);}
  // espejo de popa, fondo y cubierta
  const tapa = (f: (i: number, s: number) => V3, n: number, col: THREE.Color, inv = false) => {const b = P.length / 3; for (let i = 0; i <= n; i++) for (const s of [-1, 1]) {const p = f(i / n, s); P.push(...p); U.push(p[0] / 20, p[2] / 20); Co.push(col.r, col.g, col.b);} for (let i = 0; i < n; i++) {const q = b + i * 2; inv ? I.push(q, q + 2, q + 1, q + 1, q + 2, q + 3) : I.push(q, q + 1, q + 2, q + 1, q + 3, q + 2);}};
  tapa((k, s) => {const y = lerp(-CAL, borda(0), k); return [s * manga(0, y), y, zz(0, y)];}, 20, az); tapa((k, s) => [s * manga(k, -CAL), -CAL, zz(k, -CAL)], 60, ro, true); tapa((k, s) => [s * manga(k, CUB) * 0.995, CUB - 0.05, zz(k, CUB)], 90, new THREE.Color('#6b382e'));
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); G.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); G.setAttribute('color', new THREE.Float32BufferAttribute(Co, 3)); G.setIndex(I); G.computeVertexNormals();
  const h = new THREE.Mesh(G, m.casco); h.castShadow = h.receiveShadow = true; g.add(h);
  // regala blanca en la proa y barandas
  const reg = (u: number, s: number): V3 => {const y = borda(u); return [s * manga(u, y), y + 0.06, zz(u, y)];}; for (const s of [-1, 1]) {const c = new THREE.CatmullRomCurve3(Array.from({length: 26}, (_, i) => new THREE.Vector3(...reg(0.8 + 0.2 * (i / 25), s)))); g.add(new THREE.Mesh(new THREE.TubeGeometry(c, 50, 0.16, 6), m.blanco)); g.add(baranda(Array.from({length: 20}, (_, i) => reg(0.02 + 0.77 * (i / 19), s)), 1.15, m.blanco, 2.6));}
  // contenedores: bahías de 40 pies, 7 filas
  const LAR = 12.2, AN = 2.44, AL = 2.6, bays = 6, filas = o.filas ?? 7, L: {p: V3; c: string}[] = [], tr: {p: V3; s: V3}[] = [];
  for (let b = 0; b < bays; b++) {const z = ESL / 2 - 34 - b * (LAR + 1.15), nf = b === bays - 1 ? filas - 2 : filas, mx = (o.pilas ?? 5) - (b === bays - 1 ? 1 : 0); for (let f = 0; f < nf; f++) {const x = (f - (nf - 1) / 2) * (AN + 0.06), n = mx - Math.floor(rnd(b * 9 + f, sd) * 1.7); for (let k = 0; k < n; k++) L.push({p: [x, CUB + 1.7 + AL / 2 + k * (AL + 0.03), z], c: LIB[Math.floor(rnd(b * 97 + f * 13 + k, sd + 2) * LIB.length)]});}
    g.add(caja(nf * AN + 0.4, 1.5, LAR + 0.3, m.cubierta, [0, CUB + 0.85, z])); for (const s of [-1, 1]) for (let q = 0; q < 2; q++) tr.push({p: [s * (filas / 2) * AN * 0.98, CUB + 1.7 + 4.4, z - LAR / 2 - 0.55 + q * 0], s: [0.3, 8.8, 0.35]}); for (let q = 0; q < 4; q++) tr.push({p: [0, CUB + 1.8 + q * 2.65, z - LAR / 2 - 0.55], s: [filas * AN, 0.16, 0.5]});}
  const cg = new THREE.BoxGeometry(AN, AL, LAR); g.add(copias(cg, [m.cont, m.cont, m.contE, m.contE, m.contE, m.contE], L)); g.add(copias(new THREE.BoxGeometry(1, 1, 1), m.gris, tr));
  // castillo y maquinaria de proa
  const pz = zz(0.9, CUB); g.add(caja(9.5, 0.3, 6, m.cubierta, [0, CUB + 1.9, pz + 4])); for (const s of [-1, 1]) {const w = cil(0.9, 1.6, m.gris, [s * 2.6, CUB + 2.9, pz + 1]); w.rotation.z = Math.PI / 2; g.add(w); g.add(cil(0.32, 1, m.negro, [s * 4.6, CUB + 2.5, pz + 4]));}
  g.add(cil(0.28, 11, m.blanco, [0, CUB + 7.4, pz + 3.4], 0.16)); g.add(caja(0.5, 0.5, 0.5, m.luz, [0, CUB + 11.6, pz + 3.2], 16, false)); g.add(caja(13.5, 2.2, 0.25, m.blanco, [0, CUB + 1.4, pz + 7.6]));
  // superestructura
  const cz = ESL / 2 - 17.5; for (let k = 0; k < 6; k++) {const y = CUB + 1.4 + k * 2.75, w = k === 5 ? 15 : 14.6; g.add(caja(w, 2.6, 10 - (k > 3 ? 1.2 : 0), m.blanco, [0, y, cz])); g.add(caja(w + 1.2, 0.16, 11.6 - (k > 3 ? 1.2 : 0), m.blanco, [0, y + 1.36, cz])); if (k < 5) for (const s of [-1, 1]) {g.add(copias(new THREE.BoxGeometry(1, 1, 1), m.vidrio, Array.from({length: 7}, (_, i) => ({p: [(i - 3) * 1.9, y + 0.2, cz - s * (5 - (k > 3 ? 0.6 : 0)) - s * 0.02] as V3, s: [0.75, 0.85, 0.08] as V3})), false)); g.add(copias(new THREE.BoxGeometry(1, 1, 1), m.vidrio, Array.from({length: 4}, (_, i) => ({p: [s * 7.32, y + 0.2, cz + (i - 1.5) * 2] as V3, s: [0.08, 0.85, 0.75] as V3})), false));} if (k) g.add(baranda([[-7.8, y - 1.3, cz - 5.6], [7.8, y - 1.3, cz - 5.6], [7.8, y - 1.3, cz + 5.6], [-7.8, y - 1.3, cz + 5.6], [-7.8, y - 1.3, cz - 5.6]], 1.1, m.blanco, 2.6));}
  const py = CUB + 1.4 + 6 * 2.75; g.add(caja(20.5, 2.7, 6.4, m.blanco, [0, py, cz - 1.6])); g.add(caja(20.7, 1.15, 6.6, m.vidrio, [0, py + 0.35, cz - 1.6])); g.add(caja(21, 0.25, 7.2, m.blanco, [0, py + 1.45, cz - 1.6])); for (let i = 0; i < 11; i++) g.add(caja(0.16, 1.2, 0.12, m.blanco, [(i - 5) * 1.95, py + 0.35, cz - 4.93]));
  g.add(baranda([[-7, py + 1.55, cz - 4.6], [7, py + 1.55, cz - 4.6], [7, py + 1.55, cz + 1.4], [-7, py + 1.55, cz + 1.4], [-7, py + 1.55, cz - 4.6]], 1, m.blanco)); g.add(cil(0.35, 6.4, m.blanco, [0, py + 4.6, cz - 1], 0.2)); g.add(caja(4.2, 0.25, 0.4, m.blanco, [0, py + 5.4, cz - 1.3])); g.add(caja(2.6, 0.2, 0.35, m.blanco, [0, py + 7.2, cz - 1.3])); for (const s of [-1, 1]) {const d = new THREE.Mesh(new THREE.SphereGeometry(0.95, 18, 12), m.blanco); d.position.set(s * 4.6, py + 2.7, cz + 0.2); d.castShadow = true; g.add(d);
    const bote = new THREE.Mesh(new THREE.CapsuleGeometry(1.15, 4.6, 6, 14), m.naranja); bote.rotation.x = Math.PI / 2; bote.position.set(s * 8.9, CUB + 6.3, cz + 0.6); bote.castShadow = true; g.add(bote); for (const q of [-2.4, 2.4]) g.add(caja(1.8, 0.3, 0.3, m.blanco, [s * 8.4, CUB + 8, cz + 0.6 + q]));}
  const fz = ESL / 2 - 8.4; g.add(caja(6.4, 13, 5.6, m.blanco, [0, CUB + 6.6, fz])); g.add(caja(5, 5.2, 4.8, new THREE.MeshStandardMaterial({color: o.casco ?? '#15345a', roughness: 0.5}), [0, CUB + 15.6, fz])); g.add(caja(5.1, 1.1, 4.9, m.blanco, [0, CUB + 15.8, fz])); for (const s of [-1, 0, 1]) g.add(cil(0.42, 2, m.negro, [s * 1.3, CUB + 19, fz + 0.4]));
  if (o.nombre) for (const s of [-1, 1]) {const c = document.createElement('canvas'); c.width = 1024; c.height = 128; const x = c.getContext('2d')!; x.font = '800 92px Montserrat'; x.fillStyle = '#f2f0ea'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(o.nombre, 512, 68); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const pl = new THREE.Mesh(new THREE.PlaneGeometry(24, 3), new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -4})); pl.position.set(s * (B + 0.06), 5.4, -12); pl.rotation.y = (s * Math.PI) / 2; g.add(pl);}
  return {g, cubierta: CUB};
};
