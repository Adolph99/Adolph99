// Ametralladora (objeto 3D que sigue las manos del monigote) y casquillos con física determinista.
import * as THREE from 'three';
import {clamp, rnd} from '../engine';
import {cyl, machineGun, mat} from '../kit';

export const makeMG = () => {
  const g = machineGun(); const s = mat('#3a3d42', 0.38, {metalness: 0.75});
  g.add(cyl(0.052, 0.052, 0.5, s, [0.66, 1.32, 0], [0, 0, Math.PI / 2], 10));
  const hole = mat('#08080a', 1);
  for (let i = 0; i < 7; i++) for (const a of [-0.9, 0, 0.9]) g.add(cyl(0.012, 0.012, 0.006, hole, [0.47 + i * 0.065, 1.32 + Math.sin(a) * 0.052, Math.cos(a) * 0.052], [Math.PI / 2 - a, 0, 0], 6));
  const hot = mat('#1a1a1c', 0.5, {metalness: 0.6, emissive: '#ff5a1a', emissiveIntensity: 0});
  g.add(cyl(0.034, 0.034, 0.1, hot, [0.96, 1.32, 0], [0, 0, Math.PI / 2], 10));
  return {g, hot};
};
const X = new THREE.Vector3(1, 0, 0), GRIP = new THREE.Vector3(-0.1, 1.24, 0);
/** Coloca el arma para que su empuñadura quede en `hand` apuntando en `dir`. Devuelve la boca y la ventana de expulsión (mundo). */
export const holdMG = (g: THREE.Object3D, hand: THREE.Vector3, dir: THREE.Vector3) => {
  const d = dir.clone().normalize(); const yaw = Math.atan2(-d.z, d.x), pitch = Math.asin(d.y);
  g.quaternion.setFromEuler(new THREE.Euler(0, yaw, pitch, 'YZX')); void X;
  g.position.copy(hand).sub(GRIP.clone().applyQuaternion(g.quaternion));
  const at = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z).applyQuaternion(g.quaternion).add(g.position);
  return {muzzle: at(1.14, 1.32, 0), port: at(0.12, 1.34, 0.08)};
};
/** Punto (x,y) de la lámina de un monigote → mundo, para una cámara dada. */
export const onStick = (feet: THREE.Vector3, cam: THREE.Camera, x: number, y: number, back = 0) => {
  const a = Math.atan2(cam.position.x - feet.x, cam.position.z - feet.z);
  return new THREE.Vector3(feet.x + Math.cos(a) * x - Math.sin(a) * back, feet.y + y, feet.z - Math.sin(a) * x - Math.cos(a) * back);
};

export class Casings {
  mesh: THREE.InstancedMesh; private o = new THREE.Object3D();
  constructor(scene: THREE.Object3D, public n: number, s = 1) {
    const geo = new THREE.CylinderGeometry(0.014 * s, 0.017 * s, 0.085 * s, 7);
    this.mesh = new THREE.InstancedMesh(geo, mat('#e3ac48', 0.28, {metalness: 0.85, emissive: '#3a2204'}), n); this.mesh.frustumCulled = false; this.mesh.castShadow = true; this.mesh.receiveShadow = true; scene.add(this.mesh);
  }
  private put(i: number, x: number, y: number, z: number, rx: number, ry: number, rz: number, k = 1) {this.o.position.set(x, y, z); this.o.rotation.set(rx, ry, rz); this.o.scale.setScalar(k); this.o.updateMatrix(); this.mesh.setMatrixAt(i, this.o.matrix); this.mesh.instanceMatrix.needsUpdate = true;}
  /** Lluvia continua: ranuras [i0,i0+m) para disparos a `rate`/s entre a y b, desde port, cayendo al suelo y0. side = dirección horizontal de expulsión. */
  eject(t: number, i0: number, m: number, a: number, b: number, rate: number, port: (ti: number) => THREE.Vector3, side: [number, number], y0: number) {
    const last = Math.floor((Math.min(t, b) - a) * rate);
    for (let k = 0; k < m; k++) {
      const j = last - k; if (j < 0) {this.put(i0 + k, 0, -99, 0, 0, 0, 0, 0); continue;}
      const s = ((j % m) + m) % m, ti = a + j / rate, d = t - ti, P = port(ti); const r = rnd(j, 3), q = rnd(j, 4);
      const vx = side[0] * (0.5 + r * 1.1) + (q - 0.5) * 0.5, vz = side[1] * (0.5 + r * 1.1) + (rnd(j, 5) - 0.5) * 0.5, vy = 1.1 + q * 1.3, h = P.y - y0;
      const t1 = (vy + Math.sqrt(vy * vy + 19.6 * h)) / 9.8; let x: number, y: number, z: number, spin: number;
      if (d < t1) {x = P.x + vx * d; z = P.z + vz * d; y = P.y + vy * d - 4.9 * d * d; spin = d * (9 + r * 14);}
      else {const u = d - t1, vb = (-vy + 9.8 * t1) * 0.28, t2 = (2 * vb) / 9.8, w = clamp(u / t2); x = P.x + vx * t1 + vx * 0.4 * Math.min(u, t2); z = P.z + vz * t1 + vz * 0.4 * Math.min(u, t2); y = y0 + Math.max(0, vb * u - 4.9 * u * u); spin = t1 * (9 + r * 14) + w * 4;}
      const rest = d > t1 + 0.25;
      this.put(i0 + s, x, y + 0.016, z, rest ? Math.PI / 2 : spin, r * 6, rest ? q * 3 : spin * 0.6);
    }
  }
  /** Montón estático: el casquillo i en (x,y,z). */
  lay(i: number, x: number, y: number, z: number, k = 1) {this.put(i, x, y, z, Math.PI / 2 + (rnd(i, 9) - 0.5) * 0.7, rnd(i, 10) * 6.3, rnd(i, 11) * 6.3, k);}
}

/** Fogonazo propio (estrella cálida aditiva + luz). set(k 0..1, t, tamaño m). */
export const flashFx = (scene: THREE.Object3D) => {
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d')!; x.translate(128, 128);
  const g = x.createRadialGradient(0, 0, 3, 0, 0, 124); g.addColorStop(0, '#fff'); g.addColorStop(0.2, '#ffe9a8'); g.addColorStop(0.5, 'rgba(255,140,40,.75)'); g.addColorStop(1, 'rgba(255,80,0,0)'); x.fillStyle = g;
  for (let i = 0; i < 9; i++) {x.rotate((Math.PI * 2) / 9); x.beginPath(); x.moveTo(-17, 0); x.lineTo(0, 62 + 60 * rnd(i, 4)); x.lineTo(17, 0); x.fill();} x.beginPath(); x.arc(0, 0, 44, 0, 7); x.fill();
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({map, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, color: new THREE.Color(4, 3.1, 2.2)}));
  const light = new THREE.PointLight('#ffb05a', 0, 12, 1.6); const grp = new THREE.Group(); grp.add(s, light); scene.add(grp);
  return {g: grp, light, set: (k: number, t: number, size = 1) => {s.material.opacity = clamp(k); s.material.rotation = rnd(Math.floor(t * 30)) * 6; s.scale.setScalar(size * (0.55 + 0.45 * k) * (0.8 + 0.45 * rnd(Math.floor(t * 30), 2))); s.visible = k > 0.01; light.intensity = k * 16 * size;}};
};

/** Casco alemán echado hacia atrás, dibujado en `front` (con pose helmet:false) para que se vean los ojos en planos cortos. */
export const helmetUp = (img: HTMLCanvasElement, c: CanvasRenderingContext2D, head: [number, number], lift = 0.1, tilt = 0.1) => {
  c.save(); c.translate(head[0] - 0.022, head[1] + lift); c.rotate(tilt); c.scale(1, -1); c.drawImage(img, -0.35, -0.434, 0.7, 0.7); c.restore();
};
