// Papel de carta y «manos de monigote» para primeros planos cenitales.
import * as THREE from 'three';
import {rnd} from '../engine';

export const paperBase = (w: number, h: number, seed = 0, lines = true) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d')!;
  x.fillStyle = '#efe3c4'; x.fillRect(0, 0, w, h);
  for (let i = 0; i < 2600; i++) {x.fillStyle = `rgba(${120 + rnd(i, seed) * 80},${90 + rnd(i, seed + 1) * 60},50,${0.03 + rnd(i, seed + 2) * 0.07})`; x.fillRect(rnd(i, seed + 3) * w, rnd(i, seed + 4) * h, 1 + rnd(i, seed + 5) * 3, 1 + rnd(i, seed + 6) * 2);}
  if (lines) {x.strokeStyle = 'rgba(90,110,140,.22)'; x.lineWidth = 2; for (let y = h * 0.335; y < h - 40; y += h * 0.082) {x.beginPath(); x.moveTo(w * 0.07, y); x.lineTo(w * 0.93, y); x.stroke();}}
  const g = x.createRadialGradient(w / 2, h / 2, h * 0.2, w / 2, h / 2, h * 0.72); g.addColorStop(0, 'rgba(120,80,30,0)'); g.addColorStop(1, 'rgba(120,80,30,.28)'); x.fillStyle = g; x.fillRect(0, 0, w, h);
  return c;
};

/** Mano + manga tumbadas sobre la mesa. El punto de anclaje es la punta de la pluma (o los dedos). size = lado en metros. */
export const handCard = (coat: string, {pen = true, flip = false} = {}) => {
  const c = document.createElement('canvas'); c.width = c.height = 1440; const x = c.getContext('2d')!; x.lineCap = 'round'; x.lineJoin = 'round';
  if (flip) {x.translate(1440, 0); x.scale(-1, 1);}
  const ln = (p: [number, number][], w: number, col: string) => {x.strokeStyle = col; x.lineWidth = w; x.beginPath(); p.forEach((q, i) => (i ? x.lineTo(...q) : x.moveTo(...q))); x.stroke();};
  ln([[325, 318], [480, 470], [1520, 1101]], 118, '#17120f'); ln([[325, 318], [480, 470], [1520, 1101]], 90, coat); ln([[345, 318], [485, 452], [1520, 1076]], 18, 'rgba(255,220,170,.22)');
  ln([[316, 304], [338, 328]], 112, '#17120f'); ln([[318, 306], [336, 326]], 88, '#463627');
  if (pen) {ln([[200, 200], [236, 232]], 9, '#c9a04a'); ln([[232, 228], [390, 372]], 34, '#17120f'); ln([[234, 230], [388, 370]], 22, '#1b2b55'); ln([[260, 250], [370, 350]], 6, '#6f86c8');}
  x.fillStyle = '#f4ead8'; x.strokeStyle = '#17120f'; x.lineWidth = 14; x.beginPath(); x.arc(290, 280, 52, 0, 7); x.fill(); x.stroke();
  if (pen) {ln([[282, 262], [262, 246]], 38, '#17120f'); ln([[282, 262], [262, 246]], 18, '#f4ead8');}
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshStandardMaterial({map: tex, alphaTest: 0.4, alphaToCoverage: true, roughness: 0.9, emissive: '#ffffff', emissiveMap: tex, emissiveIntensity: 0.14}));
  mesh.rotation.x = -Math.PI / 2; mesh.castShadow = true;
  return {mesh, at(px: number, y: number, pz: number, size: number) {mesh.scale.setScalar(size * 2); mesh.position.set(px + ((flip ? -1 : 1) * size * (720 - 200)) / 720, y, pz + (size * (720 - 200)) / 720);}};
};
