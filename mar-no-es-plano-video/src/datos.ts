// Datos reales: geoide EGM96, satélite, relieve y fondo marino. Se cargan una vez antes de renderizar.
import {staticFile} from 'remotion';
import * as THREE from 'three';
export type Ring = [number, number][];
export type Reg = 'indico' | 'hueco' | 'panama' | 'mundo' | 'placas';
/** Límites de cada mapa: lon0, lon1, lat0, lat1. */
export const REG: Record<Reg, [number, number, number, number]> = {indico: [44, 156, -36, 36], hueco: [64, 96, -10, 26], panama: [-84.5, -75.5, 4.5, 12.5], mundo: [-180, 180, -85, 85], placas: [-20, 156, -62, 62]};
export const D = {} as {geoide: Int16Array; geoTex: THREE.DataTexture; map: Record<string, THREE.Texture>; img: Record<string, HTMLImageElement>; h: Record<string, Int16Array>; hT: Record<string, THREE.DataTexture>; tierra: Ring[]; india: Ring[]; IND: Ring[]; PAN: Ring[]};
const NX = 720, NY = 360, HX = 1000; let p: Promise<void> | null = null;
export const hy = (r: Reg) => Math.round((HX * Math.round((ANCHO[r] * (REG[r][3] - REG[r][2])) / (REG[r][1] - REG[r][0]))) / ANCHO[r]);
const ANCHO: Record<Reg, number> = {indico: 4096, hueco: 2816, panama: 3072, mundo: 4096, placas: 3520};
const buf = (f: string) => fetch(staticFile('datos/' + f)).then((r) => r.arrayBuffer()), js = (f: string) => fetch(staticFile('datos/' + f)).then((r) => r.json());
const foto = (f: string) => new Promise<HTMLImageElement>((ok, no) => {const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = staticFile('datos/' + f);});
const half = (a: Int16Array, w: number, h: number, k: number) => {const o = new Uint16Array(w * h); for (let i = 0; i < o.length; i++) o[i] = THREE.DataUtils.toHalfFloat(a[i] * k); const t = new THREE.DataTexture(o, w, h, THREE.RedFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;};
export const datosListos = () => (p ??= (async () => {
  D.map = {}; D.img = {}; D.h = {}; D.hT = {};
  const tex = async (k: string, f: string, srgb: boolean) => {const i = (D.img[k] = await foto(f)), t = new THREE.Texture(i); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 8; if (k.startsWith('mundo')) t.wrapS = THREE.RepeatWrapping; if (k === 'libre_f') t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping; t.needsUpdate = true; D.map[k] = t;};
  const [b, c, q] = await Promise.all([buf('geoide.bin'), js('contornos.json'), js('paises.json'), ...(['indico', 'hueco', 'panama', 'mundo'] as Reg[]).flatMap((r) => [tex(r, r + '.jpg', true), tex(r + '_f', r + '_f.jpg', false), buf(r + '_h.bin').then((x) => {D.h[r] = new Int16Array(x); D.hT[r] = half(D.h[r], HX, hy(r), 0.001);})]), tex('placas', 'placas.jpg', true), tex('mundo_n', 'mundo_n.jpg', false), tex('indico_n', 'indico_n.jpg', false), tex('panama_n', 'panama_n.jpg', false), tex('libre_f', 'libre_f.jpg', false), tex('panama_m', 'panama_m.png', false), tex('indico_m', 'indico_m.png', false), tex('mundo_m', 'mundo_m.png', false), tex('hueco_m', 'hueco_m.png', false)]);
  D.geoide = new Int16Array(b as ArrayBuffer); D.geoTex = half(D.geoide, NX, NY, 0.01); D.geoTex.wrapS = THREE.RepeatWrapping; D.tierra = c.tierra; D.india = c.india; D.IND = q.IND; D.PAN = q.PAN;
})());
/** Altura real del mar (m) respecto al elipsoide en lat/lon. */
export const geoide = (lat: number, lon: number) => {
  const x = (((lon + 180) / 360) * NX - 0.5 + NX) % NX, y = Math.min(NY - 1.001, Math.max(0, ((90 - lat) / 180) * NY - 0.5)); const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, g = (a: number, b: number) => D.geoide[b * NX + (a % NX)] / 100;
  return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v;
};
/** Altura del terreno (km; negativa bajo el mar). */
export const altura = (r: Reg, lat: number, lon: number) => {const [a, b, c, d] = REG[r], h = hy(r), i = Math.round(((lon - a) / (b - a)) * HX - 0.5), j = Math.round(((d - lat) / (d - c)) * h - 0.5); return D.h[r][Math.min(h - 1, Math.max(0, j)) * HX + Math.min(HX - 1, Math.max(0, i))] / 1000;};
