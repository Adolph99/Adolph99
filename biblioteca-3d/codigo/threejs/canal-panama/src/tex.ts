// Carga previa de texturas (antes del primer fotograma).
import {staticFile} from 'remotion';
import * as THREE from 'three';
export const T: Record<string, THREE.Texture> = {}; export const IMG: Record<string, HTMLImageElement> = {}; const px: Record<string, ImageData> = {};
const N: [string, boolean][] = [['mundo.jpg', true], ['mundo_n.webp', false], ['region.jpg', true], ['region_n.webp', false], ['region_h.png', false], ['roca.jpg', true], ['suelo.jpg', true], ['hormigon.jpg', true], ['hierba.jpg', true], ['hojas.jpg', true], ['centro.jpg', true], ['centro_n.webp', false], ['centro_h.png', false], ['canal.jpg', true], ['canal_n.webp', false], ['canal_h.png', false], ['gatun.jpg', true], ['gatun_n.webp', false], ['gatun_h.png', false], ['miraflores.jpg', true], ['miraflores_n.webp', false], ['miraflores_h.png', false], ['waternormals.jpg', false]];
export const texReady = Promise.all(N.map(async ([f, srgb]) => {
  const im = new Image(); im.src = staticFile('tex/' + f); await im.decode(); const k = f.split('.')[0]; IMG[k] = im; const t = new THREE.Texture(im); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 8; if (/waternormals|roca|suelo|hormigon|hierba|hojas/.test(k)) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; T[k] = t;
}));
/** Píxeles de una textura (0–255). */
export const pixels = (k: string) => (px[k] ??= (() => {const i = IMG[k], c = document.createElement('canvas'); c.width = i.naturalWidth; c.height = i.naturalHeight; const x = c.getContext('2d', {willReadFrequently: true})!; x.drawImage(i, 0, 0); return x.getImageData(0, 0, c.width, c.height);})());
/** Altura en metros (bilineal), u→este v→sur. */
export const altura = (k: string, u: number, v: number) => {
  const d = pixels(k), W = d.width, H = d.height, x = Math.min(W - 1.001, Math.max(0, u * W - 0.5)), y = Math.min(H - 1.001, Math.max(0, v * H - 0.5)), i = x | 0, j = y | 0, f = x - i, g = y - j;
  const q = (a: number, b: number) => {const o = (b * W + a) * 4; return ((d.data[o] * 256 + d.data[o + 1]) / 65535) * 4000;}; return (q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - g) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * g;
};
