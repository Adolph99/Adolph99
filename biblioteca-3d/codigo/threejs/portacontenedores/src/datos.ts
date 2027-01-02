// Datos reales: geoide EGM96, satélite, relieve y fondo marino. Se cargan una vez antes de renderizar.
import {staticFile} from 'remotion';
import * as THREE from 'three';
export type Ring = [number, number][];
export type Reg = 'indico' | 'ny' | 'monte' | 'mundo' | 'placas';
/** Límites de cada mapa: lon0, lon1, lat0, lat1. */
export const REG: Record<Reg, [number, number, number, number]> = {indico: [44, 156, -36, 36], ny: [-90, -58, 30, 50], monte: [157, 180, 30, 52], mundo: [-180, 180, -85, 85], placas: [-20, 156, -62, 62]};
export const D = {} as {geoide: Int16Array; suave: Int16Array; suaveTex: THREE.DataTexture; geoTex: THREE.DataTexture; map: Record<string, THREE.Texture>; img: Record<string, HTMLImageElement>; h: Record<string, Int16Array>; hT: Record<string, THREE.DataTexture>; tierra: Ring[]; india: Ring[]; IND: Ring[]; PAN: Ring[]};
const NX = 720, NY = 360, HX = 1000; let p: Promise<void> | null = null;
export const hy = (r: Reg) => Math.round((HX * Math.round((ANCHO[r] * (REG[r][3] - REG[r][2])) / (REG[r][1] - REG[r][0]))) / ANCHO[r]);
const ANCHO: Record<Reg, number> = {indico: 8192, ny: 6144, monte: 4096, mundo: 8192, placas: 3520};
const buf = (f: string) => fetch(staticFile('datos/' + f)).then((r) => r.arrayBuffer()), js = (f: string) => fetch(staticFile('datos/' + f)).then((r) => r.json());
const foto = (f: string) => new Promise<HTMLImageElement>((ok, no) => {const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = staticFile('datos/' + f);});
const half = (a: Int16Array, w: number, h: number, k: number) => {const o = new Uint16Array(w * h); for (let i = 0; i < o.length; i++) o[i] = THREE.DataUtils.toHalfFloat(a[i] * k); const t = new THREE.DataTexture(o, w, h, THREE.RedFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;};
export const datosListos = () => (p ??= (async () => {
  D.map = {}; D.img = {}; D.h = {}; D.hT = {};
  const tex = async (k: string, f: string, srgb: boolean) => {const i = (D.img[k] = await foto(f)), t = new THREE.Texture(i); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 8; if (k.startsWith('mundo')) t.wrapS = THREE.RepeatWrapping; t.needsUpdate = true; D.map[k] = t;};
  const [b, c, q] = await Promise.all([buf('geoide.bin'), js('contornos.json'), js('paises.json'), ...(['indico', 'ny', 'monte', 'mundo'] as Reg[]).flatMap((r) => [tex(r, r + '.jpg', true), buf(r + '_h.bin').then((x) => {D.h[r] = new Int16Array(x); D.hT[r] = half(D.h[r], HX, hy(r), 0.001);})]), tex('indico_m', 'indico_m.png', false), tex('mundo_m', 'mundo_m.png', false)]);
  D.hT.mundo.wrapS = THREE.RepeatWrapping; D.hT.mundo.needsUpdate = true; D.geoide = new Int16Array(b as ArrayBuffer); D.geoTex = half(D.geoide, NX, NY, 0.01); D.geoTex.wrapS = THREE.RepeatWrapping; D.suave = alisa(D.geoide); D.suaveTex = half(D.suave, NX, NY, 0.01); D.suaveTex.wrapS = THREE.RepeatWrapping; D.tierra = c.tierra; D.india = c.india; D.IND = q.IND; D.PAN = q.PAN;
})());
/** Forma del mar para las escenas del barco: el mismo geoide sin los bultos pequeños (media gaussiana de 6°) y, alrededor del hueco, una sola pendiente recta hasta −106 m: el barco baja sin lomos ni baches. */
const alisa = (g: Int16Array) => {
  const s = 12, n = 36, k = Array.from({length: 2 * n + 1}, (_, i) => Math.exp(-((i - n) ** 2) / (2 * s * s))), S = k.reduce((a, b) => a + b), a = new Float32Array(g.length), o = new Float32Array(g.length);
  for (let y = 0; y < NY; y++) for (let x = 0; x < NX; x++) {let v = 0; for (let i = -n; i <= n; i++) v += k[i + n] * g[y * NX + ((x + i + NX) % NX)]; a[y * NX + x] = v / S;}
  for (let y = 0; y < NY; y++) for (let x = 0; x < NX; x++) {let v = 0; for (let i = -n; i <= n; i++) v += k[i + n] * a[Math.min(NY - 1, Math.max(0, y + i)) * NX + x]; o[y * NX + x] = v / S;}
  const m = -10600 / o.reduce((p, q) => Math.min(p, q), 0);
  // alrededor del hueco, un cono de punta redonda: la misma pendiente desde cualquier lado (≈2,7 m por grado, como la media real entre 64° y 79° E)
  return Int16Array.from(o, (v, i) => {const la = 90 - (Math.floor(i / NX) + 0.5) / 2, lo = ((i % NX) + 0.5) / 2 - 180, r = Math.hypot(la - 4.2, (lo - 79.2) * Math.cos((la * Math.PI) / 180)), c = -10600 + 270 * (Math.sqrt(r * r + 12) - Math.sqrt(12)), u = Math.min(1, Math.max(0, (r - 14) / 20)), k = u * u * u * (u * (u * 6 - 15) + 10); return Math.round(c + (v * m - c) * k);});
};
/** Qué superficie se dibuja: `true` = el geoide con todo su detalle (globo «Pues no» y papa), `false` = la suavizada. */
export const forma = {real: true};
/** Altura real del mar (m) respecto al elipsoide en lat/lon, o la suavizada según `forma.real`. */
export const geoide = (lat: number, lon: number, real = forma.real) => {const G = real ? D.geoide : D.suave;
  const x = (((lon + 180) / 360) * NX - 0.5 + NX) % NX, y = Math.min(NY - 1.001, Math.max(0, ((90 - lat) / 180) * NY - 0.5)); const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, g = (a: number, b: number) => G[b * NX + (a % NX)] / 100;
  return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v;
};
/** Altura del terreno (km; negativa bajo el mar). */
export const altura = (r: Reg, lat: number, lon: number) => {const [a, b, c, d] = REG[r], h = hy(r), i = Math.round(((lon - a) / (b - a)) * HX - 0.5), j = Math.round(((d - lat) / (d - c)) * h - 0.5); return D.h[r][Math.min(h - 1, Math.max(0, j)) * HX + Math.min(HX - 1, Math.max(0, i))] / 1000;};
