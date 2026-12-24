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
  if (mano) { c.updateWorldMatrix(true, false); c.quaternion.copy(c.parent.getWorldQuaternion(new Q()).invert().multiply(mano)); }
  if (peso < 1) { a.quaternion.slerpQuaternions(qa, a.quaternion.clone(), peso); b.quaternion.slerpQuaternions(qb, b.quaternion.clone(), peso); c.quaternion.slerpQuaternions(qc, c.quaternion.clone(), peso); }
}
export const dedos = (vrm, lado, k, pulgar = k * .5) => { const s = lado === 'left' ? 1 : -1; for (const d of ['Index', 'Middle', 'Ring', 'Little']) for (const [j, f] of [['Proximal', .8], ['Intermediate', 1], ['Distal', .7]]) pon(vrm, lado + d + j, 0, 0, -s * k * f * (d === 'Index' ? .8 : 1)); pon(vrm, lado + 'ThumbProximal', 0, -s * pulgar, 0); pon(vrm, lado + 'ThumbDistal', 0, -s * pulgar, 0); };
export const cara = (vrm, o) => { const e = vrm.expressionManager; for (const k of ['aa', 'ih', 'ou', 'ee', 'oh', 'blink', 'happy', 'sad', 'relaxed', 'angry']) e.setValue(k, o[k] ?? 0); };
