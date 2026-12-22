// Datos reales: geoide EGM96, costas y relieve. Se cargan una vez antes de renderizar.
import {staticFile} from 'remotion';
import * as THREE from 'three';
export type Ring = [number, number][];
export const D = {} as {geoide: Int16Array; geoTex: THREE.DataTexture; mapa: THREE.Texture; mapaImg: HTMLImageElement; istmo: Ring[]; tierra: Ring[]; india: Ring[]};
const NX = 720, NY = 360;
let p: Promise<void> | null = null;
export const datosListos = () => (p ??= (async () => {
  const [b, j, im] = await Promise.all([
    fetch(staticFile('datos/geoide.bin')).then((r) => r.arrayBuffer()), fetch(staticFile('datos/contornos.json')).then((r) => r.json()),
    new Promise<HTMLImageElement>((ok, no) => {const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = staticFile('datos/mapa.jpg');}),
  ]);
  D.geoide = new Int16Array(b); const h = new Uint16Array(NX * NY); for (let i = 0; i < h.length; i++) h[i] = THREE.DataUtils.toHalfFloat(D.geoide[i] / 100);
  const t = (D.geoTex = new THREE.DataTexture(h, NX, NY, THREE.RedFormat, THREE.HalfFloatType)); t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = THREE.RepeatWrapping; t.needsUpdate = true;
  D.mapaImg = im; D.istmo = j.istmo; D.tierra = j.tierra; D.india = j.india;
})());
/** Textura del mapa (nueva por escena: el motor libera las texturas al cambiar de escena). */
export const mapaTex = () => {const m = new THREE.Texture(D.mapaImg); m.flipY = false; m.wrapS = THREE.RepeatWrapping; m.minFilter = THREE.LinearMipmapLinearFilter; m.anisotropy = 8; m.needsUpdate = true; return m;};
/** Altura real del mar (m) respecto al elipsoide en lat/lon. */
export const geoide = (lat: number, lon: number) => {
  const x = (((lon + 180) / 360) * NX - 0.5 + NX) % NX, y = Math.min(NY - 1.001, Math.max(0, ((90 - lat) / 180) * NY - 0.5)); const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, g = (a: number, b: number) => D.geoide[b * NX + (a % NX)] / 100;
  return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v;
};
