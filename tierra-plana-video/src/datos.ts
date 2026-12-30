// Carga de texturas y tablas antes de pintar.
import * as THREE from 'three';
import {staticFile} from 'remotion';
export const D = {} as {mundo: THREE.Texture; seco: THREE.Texture; masc: THREE.Texture; peru: THREE.Texture; mimas: THREE.Texture; alt: THREE.DataTexture; frontera: [number, number][]; tierra: (lon: number, lat: number) => boolean};
const tex = async (f: string, srgb = true) => {const t = await new THREE.TextureLoader().loadAsync(staticFile('datos/' + f)); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = THREE.RepeatWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t;};
let p: Promise<void> | null = null;
export const datosListos = () => (p ??= (async () => {
  [D.mundo, D.seco, D.masc, D.peru, D.mimas] = await Promise.all([tex('mundo8.jpg'), tex('seco.jpg'), tex('masc.png', false), tex('peru.jpg'), tex('mimas.png', false)]);
  D.peru.wrapS = THREE.ClampToEdgeWrapping;
  const h = new Int16Array(await (await fetch(staticFile('datos/alturas.bin'))).arrayBuffer()); D.alt = new THREE.DataTexture(Float32Array.from(h), 1024, 512, THREE.RedFormat, THREE.FloatType); D.alt.flipY = false; D.alt.wrapS = THREE.RepeatWrapping; D.alt.minFilter = D.alt.magFilter = THREE.NearestFilter; D.alt.needsUpdate = true;
  D.frontera = await (await fetch(staticFile('datos/peru.json'))).json();
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const x = c.getContext('2d', {willReadFrequently: true})!; x.drawImage(D.masc.image as HTMLImageElement, 0, 0, 1024, 512); const px = x.getImageData(0, 0, 1024, 512).data;
  D.tierra = (lon, lat) => px[(Math.floor(((90 - lat) / 180) * 512) * 1024 + Math.floor((((lon + 180) / 360) % 1) * 1024)) * 4] > 200;
})());
