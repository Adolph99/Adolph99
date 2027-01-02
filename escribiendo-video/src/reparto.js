// Leo, Alma y la hermana: los mismos modelos libres del motor, con otro pelo, otros ojos y otra ropa.
import * as THREE from 'three'; import {cargaMovimientos, hueso} from './personaje.js'; import {Actor, recolorea, pintaTextura, mano} from './actor.js';
export const v = (x, y, z) => new THREE.Vector3(x, y, z), ss = (a, b, x) => {x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x);}, mez = (a, b, k) => a + (b - a) * k;
export const pestaneo = (t, l) => Math.max(0, ...l.map(b => ss(b - .09, b, t) * (1 - ss(b + .05, b + .2, t))));
/** Cambia el color de un tejido conservando pliegues y costuras: f = filtro previo, color = tinte, k = cuánto tiñe. */
const tinte = (vrm, re, color, k = 1, f = 'none', sobre) => recolorea(vrm, re, m => {for (const q of ['map', 'shadeMultiplyTexture']) if (m[q]) m[q] = pintaTextura(m[q], (g, i, w, h) => {g.filter = f; g.drawImage(i, 0, 0, w, h); g.filter = 'none'; g.globalCompositeOperation = 'color'; g.globalAlpha = k; g.fillStyle = color; g.fillRect(0, 0, w, h); g.globalAlpha = 1; if (sobre) sobre(g, i, w, h); g.globalCompositeOperation = 'destination-in'; g.drawImage(i, 0, 0, w, h); g.globalCompositeOperation = 'source-over';});});
const acabado = (A, k0, kOjo = .5) => recolorea(A.vrm, /./, m => {if (m.isMToonMaterial && !/Outline/i.test(m.name)) {m.parametricRimColorFactor?.set(/Eye|Mouth|Brow/.test(m.name) ? '#000000' : '#5d7be0'); m.parametricRimFresnelPowerFactor = 5; m.parametricRimLiftFactor = 0; m.rimLightingMixFactor = 0; m.giEqualizationFactor = .6; const k = /Eye(Iris|White|High)/.test(m.name) ? kOjo : k0; m.color.multiplyScalar(k); m.shadeColorFactor.multiplyScalar(k).multiply(new THREE.Color(.80, .74, .95));}});
const contorno = (A, re, c) => A.vrm.scene.traverse(o => {for (const m of [].concat(o.material ?? [])) if (re.test(m.name) && m.outlineColorFactor) m.outlineColorFactor.set(c);});
const unas = A => recolorea(A.vrm, /Body_00_SKIN/, m => {for (const q of ['map', 'shadeMultiplyTexture']) if (m[q]) m[q] = pintaTextura(m[q], (g, i, w, h) => {g.drawImage(i, 0, 0, w, h); const u = w / 1000; for (const x of [311, 655]) {const a = g.createLinearGradient(x * u, 0, (x + 37) * u, 0); a.addColorStop(0, '#f6c3b0'); a.addColorStop(1, '#f0a898'); g.fillStyle = a; g.fillRect(x * u, 788 * u, 37 * u, 212 * u);}});});
/** Ropa de luto: una segunda versión de los tejidos, oscura y casi sin color. luto(true/false) la pone y la quita. */
const armario = (A, re) => {const L = []; recolorea(A.vrm, re, m => {const a = {}, b = {}; for (const q of ['map', 'shadeMultiplyTexture']) if (m[q]) {a[q] = m[q]; b[q] = pintaTextura(m[q], (g, i, w, h) => {g.filter = 'saturate(.16) brightness(.36)'; g.drawImage(i, 0, 0, w, h); g.filter = 'none';});} L.push([m, a, b]);}); A.luto = si => L.forEach(([m, a, b]) => Object.assign(m, si ? b : a));};
/** Sonrisa con la boca cerrada y cejas de pena: morfos que el modelo trae y que las expresiones no usan. I = [boca, ojos, cejas], por índice. */
const sonrisa = (A, I) => {const M = []; A.vrm.scene.traverse(o => {if (o.morphTargetInfluences?.length > 50) M.push(o.morphTargetInfluences);}); const c = A.cara.bind(A); A.cara = o => {const q = o.sonrie ?? 0; for (const m of M) {m[I[0]] = q; m[I[1]] = .5 * q; m[I[2]] = o.ceja ?? 0;} return c(o);};};
export async function elenco() {
  const mov = await cargaMovimientos('/public/modelos/mov.glb'), leo = await Actor.crea('/public/modelos/el.vrm', 1), alma = await Actor.crea('/public/modelos/ella.vrm', 1), hermana = await Actor.crea('/public/modelos/ella.vrm', 1);
  const logo = (g, i, w) => {g.globalCompositeOperation = 'source-over'; const u = w / 1024; g.drawImage(g.canvas, 432 * u, 164 * u, 40 * u, 36 * u, 544 * u, 164 * u, 40 * u, 36 * u);};
  tinte(leo.vrm, /Hair/, '#6b4634', .8, 'brightness(1.3)'); tinte(leo.vrm, /EyeIris/, '#3f8f86', .8, 'brightness(1.1)'); tinte(leo.vrm, /Tops/, '#3f6fb8', .78, 'brightness(1.35)', logo); tinte(leo.vrm, /Brow/, '#5a3626', .8); tinte(leo.vrm, /Bottoms/, '#4a4458', .6, 'brightness(1.3)');
  contorno(leo, /Tops|Bottoms|Shoes/, 0x0a0c18); contorno(leo, /Body|Face/, 0x2a1218); contorno(leo, /Hair/, 0x1c0f0c);
  tinte(alma.vrm, /Hair/, '#a8402a', .9, 'brightness(1.5)'); tinte(alma.vrm, /EyeIris/, '#4f9a6a', .75); tinte(alma.vrm, /Tops/, '#dc9820', 1, 'brightness(.82)'); tinte(alma.vrm, /Brow/, '#8a3a28', .8); unas(alma); contorno(alma, /Hair/, 0x2a0e0a);
  tinte(hermana.vrm, /Hair/, '#6a3424', .9, 'brightness(.9)'); tinte(hermana.vrm, /EyeIris/, '#6a5a4a', .7); tinte(hermana.vrm, /Tops/, '#2b2b36', .9, 'brightness(.26)'); tinte(hermana.vrm, /Bottoms/, '#22222c', .9, 'brightness(.6)'); unas(hermana);
  for (const a of [leo, alma, hermana]) acabado(a, a === leo ? .42 : .34); alma.r.scale.setScalar(1.03); hermana.r.scale.setScalar(1.05);
  armario(leo, /Tops|Bottoms|Shoes/); leo.luto(false); sonrisa(leo, [34, 14, 7]); sonrisa(alma, [30, 16, 9]); sonrisa(hermana, [30, 16, 9]);
  return {mov, leo, alma, hermana};
}
export const ojosDe = A => A.p('head').add(v(0, .07, 0));
/** De pie, respirando. */
export const quieto = (A, mov, t, f = 0, ab = .06) => {A.base(mov.idle, t * .6 + f, {bote: .6}); A.gira('leftUpperLeg', 0, 0, -ab).gira('rightUpperLeg', 0, 0, ab).gira('leftFoot', 0, 0, ab * .8).gira('rightFoot', 0, 0, -ab * .8); return A.manos(t + f);};
/** Sentado: alto = altura del asiento; muslo y espinilla en radianes. El tronco conserva la respiración. */
export const sienta = (A, mov, t, x, z, giro, alto, o = {}) => {A.en(x, z, giro, 0); quieto(A, mov, t, o.f ?? 0); const h = hueso(A.vrm, 'hips'); h.quaternion.identity(); A.gira('hips', o.cadera ?? -.08); for (const l of ['left', 'right']) {const s = l === 'left' ? 1 : -1, d = (o.cruza ?? 0) * s; A.pon(l + 'UpperLeg', -(o.muslo ?? 1.5) + d, .04 * s, -(o.abre ?? .06) * s); A.pon(l + 'LowerLeg', (o.esp ?? 1.45) + d * .6); A.pon(l + 'Foot', o.pie ?? .1);} A.r.updateMatrixWorld(true); const y = A.p('hips').y; A.r.position.y = alto + (o.nalga ?? .095) * A.r.scale.x - y; A.r.updateMatrixWorld(true); return A;};
/** Coloca el teléfono delante del pecho mirando a la cara y lo sujeta con una o dos manos. */
export const sujeta = (A, tel, t, o = {}) => {
  const f = A.frente(), la = A.lado(), pt = A.p('upperChest').addScaledVector(f, o.lejos ?? .27).addScaledVector(la, o.lado ?? .02).add(v(0, o.sube ?? 0, 0)); tel.position.copy(pt); tel.up.set(0, 1, 0); tel.lookAt(A.p('head').add(v(0, .06, 0))); const q = tel.quaternion, X = v(1, 0, 0).applyQuaternion(q), Y = v(0, 1, 0).applyQuaternion(q), Z = v(0, 0, 1).applyQuaternion(q);
  const F = X.clone().multiplyScalar(-.78).addScaledVector(Y, .62).normalize(), c = pt.clone().addScaledVector(Y, -.040).addScaledVector(Z, -.024).addScaledVector(X, .012); A.brazo('right', c.addScaledVector(F, -.070), la.clone().multiplyScalar(-.55).add(v(0, -1, 0)), 1, mano('right', F, Z.clone().addScaledVector(X, -.12))).dedos('right', 'telefono', t);
  if (o.dos) {const G = X.clone().multiplyScalar(.78).addScaledVector(Y, .62).normalize(), d = pt.clone().addScaledVector(Y, -.052).addScaledVector(Z, -.030).addScaledVector(X, -.012); A.brazo('left', d.addScaledVector(G, -.070), la.clone().multiplyScalar(.55).add(v(0, -1, 0)), 1, mano('left', G, Z.clone().addScaledVector(X, .12))).dedos('left', 'telefono', t + .6);}
  return {pt, X, Y, Z};
};
export {hueso, mano};
