import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {VRMLoaderPlugin, VRMUtils} from '@pixiv/three-vrm';
const V = THREE.Vector3, Q = THREE.Quaternion;
export const cargador = () => { const l = new GLTFLoader(); l.register((p) => new VRMLoaderPlugin(p)); return l; };
export async function cargaPersonaje(url) {
  const g = await cargador().loadAsync(url), vrm = g.userData.vrm;
  VRMUtils.rotateVRM0(vrm); // mira a +Z
  vrm.scene.traverse((o) => { o.frustumCulled = false; if (o.isMesh) { o.castShadow = true; } });
  return vrm;
}
// ---- animación de Mixamo (Xbot) → huesos normalizados de VRM
const MAPA = {Hips: 'hips', Spine: 'spine', Spine1: 'chest', Spine2: 'upperChest', Neck: 'neck', Head: 'head', LeftShoulder: 'leftShoulder', LeftArm: 'leftUpperArm', LeftForeArm: 'leftLowerArm', LeftHand: 'leftHand', RightShoulder: 'rightShoulder', RightArm: 'rightUpperArm', RightForeArm: 'rightLowerArm', RightHand: 'rightHand', LeftUpLeg: 'leftUpperLeg', LeftLeg: 'leftLowerLeg', LeftFoot: 'leftFoot', LeftToeBase: 'leftToes', RightUpLeg: 'rightUpperLeg', RightLeg: 'rightLowerLeg', RightFoot: 'rightFoot', RightToeBase: 'rightToes'};
export async function cargaMovimientos(url) {
  const g = await new GLTFLoader().loadAsync(url); g.scene.updateMatrixWorld(true);
  const rest = {}, prest = {}; let hy = 1;
  g.scene.traverse((o) => { const n = o.name.replace(/^mixamorig:?/, ''); if (MAPA[n]) { rest[n] = o.getWorldQuaternion(new Q()).invert(); prest[n] = o.parent.getWorldQuaternion(new Q()); if (n === 'Hips') hy = o.getWorldPosition(new V()).y; } });
  const out = {};
  for (const c of g.animations) {
    const tr = [];
    for (const t of c.tracks) {
      const [b, prop] = t.name.split('.'), n = b.replace(/^mixamorig:?/, ''); if (!MAPA[n]) continue;
      if (prop === 'quaternion') { const v = t.values.slice(), q = new Q(); for (let i = 0; i < v.length; i += 4) { q.fromArray(v, i).premultiply(prest[n]).multiply(rest[n]).toArray(v, i); } tr.push({b: MAPA[n], i: new THREE.QuaternionLinearInterpolant(t.times, v, 4)}); }
      else if (prop === 'position' && n === 'Hips') tr.push({b: 'hipsPos', i: new THREE.LinearInterpolant(t.times, t.values.map((x) => x / 100), 3)});
    }
    out[c.name] = {dur: c.duration, tr, hy};
  }
  return out;
}
export function aplicaMov(vrm, m, t, peso = 1, fil = null) {
  t = ((t % m.dur) + m.dur) % m.dur; const q = new Q();
  for (const {b, i} of m.tr) { if (b === 'hipsPos') { m.pos = Array.from(i.evaluate(t)); continue; } if (fil && !fil(b)) continue; const o = vrm.humanoid.getNormalizedBoneNode(b); if (!o) continue; q.fromArray(i.evaluate(t)); q.x *= -1; q.z *= -1; o.quaternion.slerp(q, peso); }
}
export const hueso = (vrm, n) => vrm.humanoid.getNormalizedBoneNode(n);
const E = new THREE.Euler(), q0 = new Q();
export const gira = (vrm, n, x = 0, y = 0, z = 0) => { const o = hueso(vrm, n); if (o) o.quaternion.multiply(q0.setFromEuler(E.set(-x, y, -z))); };
export const pon = (vrm, n, x = 0, y = 0, z = 0) => { const o = hueso(vrm, n); if (o) o.quaternion.setFromEuler(E.set(-x, y, -z)); };
// IK de dos huesos en espacio de mundo. lado: 'left'|'right'; destino y codo (dirección) en mundo; mano: cuaternión de mundo opcional
export function brazo(vrm, lado, destino, codo, peso = 1, mano = null) {
  const a = hueso(vrm, lado + 'UpperArm'), b = hueso(vrm, lado + 'LowerArm'), c = hueso(vrm, lado + 'Hand');
  const qa = a.quaternion.clone(), qb = b.quaternion.clone(), qc = c.quaternion.clone();
  a.updateWorldMatrix(true, true); const A = a.getWorldPosition(new V()), B = b.getWorldPosition(new V()), C = c.getWorldPosition(new V());
  const L1 = A.distanceTo(B), L2 = B.distanceTo(C), d = destino.clone().sub(A), D = Math.min(d.length(), (L1 + L2) * .999); d.normalize();
  const x = (L1 * L1 - L2 * L2 + D * D) / (2 * D), h = Math.sqrt(Math.max(0, L1 * L1 - x * x)), p = codo.clone().sub(d.clone().multiplyScalar(codo.dot(d))).normalize();
  const nB = A.clone().addScaledVector(d, x).addScaledVector(p, h), nC = A.clone().addScaledVector(d, D);
  const alinea = (o, hijo, meta) => { o.updateWorldMatrix(true, true); const P = o.getWorldPosition(new V()), u = hijo.getWorldPosition(new V()).sub(P).normalize(), v = meta.clone().sub(P).normalize(), r = new Q().setFromUnitVectors(u, v), w = o.getWorldQuaternion(new Q()).premultiply(r), pw = o.parent.getWorldQuaternion(new Q()).invert(); o.quaternion.copy(pw.multiply(w)); };
  alinea(a, b, nB); alinea(b, c, nC);
  if (mano) { c.updateWorldMatrix(true, false); c.quaternion.copy(c.parent.getWorldQuaternion(new Q()).invert().multiply(mano));
    // el giro de la mano lo reparte el antebrazo (radio y cúbito), si no el puño de la manga se retuerce
    const q = c.quaternion, e = c.position.clone().normalize(), pr = q.x * e.x + q.y * e.y + q.z * e.z, s = q.w < 0 ? -1 : 1, g = 2 * Math.atan2(pr * s, q.w * s) * .65, T = new Q().setFromAxisAngle(e, g);
    b.quaternion.multiply(T); c.quaternion.premultiply(T.invert()); }
  if (peso < 1) { a.quaternion.slerpQuaternions(qa, a.quaternion.clone(), peso); b.quaternion.slerpQuaternions(qb, b.quaternion.clone(), peso); c.quaternion.slerpQuaternions(qc, c.quaternion.clone(), peso); }
}
// Formas de la mano. Por dedo [nudillo, media, punta] en radianes; pulgar: [hacia los dedos, hacia la palma, flexión]; abre = separación entre dedos
export const FORMAS = {
  relajada: {d: [[.24, .34, .20], [.34, .44, .26], [.42, .50, .30], [.48, .54, .32]], p: [.52, .30, .22], abre: .02},
  plana: {d: [[.05, .10, .06], [.04, .10, .06], [.05, .11, .07], [.08, .13, .08]], p: [.42, .12, .10], abre: .05},
  apoyo: {d: [[.10, .20, .16], [.12, .24, .18], [.14, .26, .20], [.18, .30, .22]], p: [.45, .18, .16], abre: .045},
  agarre: {d: [[.62, .92, .50], [.70, .98, .54], [.76, 1.02, .56], [.80, 1.04, .58]], p: [.48, .62, .42], abre: .0},
  pinza: {d: [[.72, .78, .34], [.78, .90, .46], [.84, 1.0, .54], [.88, 1.04, .58]], p: [.40, .72, .30], abre: .0},
  telefono: {d: [[.34, .62, .50], [.36, .70, .56], [.40, .74, .58], [.46, .78, .60]], p: [.22, .20, .46], abre: .03},
};
const mezF = (a, b, k) => ({d: a.d.map((f, i) => f.map((x, j) => x + (b.d[i][j] - x) * k)), p: a.p.map((x, i) => x + (b.p[i] - x) * k), abre: a.abre + (b.abre - a.abre) * k});
// t: tiempo para el temblor natural de los dedos; cada dedo lleva su fase para que nunca se muevan a la vez
export function dedos(vrm, lado, A = 'relajada', t = 0, B = null, k = 0, vida = 1) {
  const F = B ? mezF(FORMAS[A], FORMAS[B], k) : FORMAS[A], s = lado === 'left' ? 1 : -1, f0 = lado === 'left' ? 0 : 1.9;
  ['Index', 'Middle', 'Ring', 'Little'].forEach((n, i) => { const w = vida * (.030 * Math.sin(t * 1.15 + i * .75 + f0) + .018 * Math.sin(t * 2.3 + i * 1.3 + f0 * 2)), [a, b, c] = F.d[i]; pon(vrm, lado + n + 'Proximal', 0, s * F.abre * (1.5 - i), -s * (a + w)); pon(vrm, lado + n + 'Intermediate', 0, 0, -s * (b + w * 1.2)); pon(vrm, lado + n + 'Distal', 0, 0, -s * (c + w * .7)); });
  const w = vida * .025 * Math.sin(t * .9 + f0), [a, o, c] = F.p; pon(vrm, lado + 'ThumbMetacarpal', o * .45, s * a * .45, 0); pon(vrm, lado + 'ThumbProximal', o * .55, s * (a * .55 + w), 0); pon(vrm, lado + 'ThumbDistal', c * .35, s * (c + w), 0);
}
export const cara = (vrm, o) => { const e = vrm.expressionManager; for (const k of ['aa', 'ih', 'ou', 'ee', 'oh', 'blink', 'happy', 'sad', 'relaxed', 'angry']) e.setValue(k, k === 'blink' ? (o.blink ?? 0) * (1 - (o.happy ?? 0)) : o[k] ?? 0); }; // la sonrisa ya cierra parte del ojo: sin descontarla, las pestañas se hunden en la cara
