import * as THREE from 'three'; import {cargaMovimientos, hueso} from './personaje.js'; import {Actor, bufanda, mano, recolorea, pintaTextura} from './actor.js'; import {terminal} from './mundo.js'; import {otros} from './planos2.js';
const V = THREE.Vector3; export const v = (x, y, z) => new V(x, y, z); export const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }; export const mez = (a, b, k) => a + (b - a) * k;
export const pestaneo = (t, l) => Math.max(0, ...l.map((b) => ss(b - .09, b, t) * (1 - ss(b + .05, b + .2, t))));
export async function creaPlanos(M) {
  const mov = await cargaMovimientos('/public/modelos/mov.glb'), el = await Actor.crea('/public/modelos/el.vrm', 1), ella = await Actor.crea('/public/modelos/ella.vrm', 1);
  recolorea(el.vrm, /EyeIris/, (m) => { for (const k of ['map', 'shadeMultiplyTexture']) if (m[k]) m[k] = pintaTextura(m[k], (g, i, w, h) => { g.filter = 'saturate(.55) hue-rotate(28deg) brightness(.95)'; g.drawImage(i, 0, 0, w, h); }); });
  recolorea(el.vrm, /Tops/, (m) => { for (const k of ['map', 'shadeMultiplyTexture']) if (m[k]) m[k] = pintaTextura(m[k], (g, i, w, h) => { g.drawImage(i, 0, 0, w, h); const u = w / 1024; g.drawImage(i, 432 * u, 164 * u, 40 * u, 36 * u, 544 * u, 164 * u, 40 * u, 36 * u); }); });
  // el contorno de la chaqueta venía rojo y asomaba por las axilas: casi negro
  el.vrm.scene.traverse((o) => { for (const m of [].concat(o.material ?? [])) if (/Tops|Bottoms|Shoes|Body/.test(m.name) && m.outlineColorFactor) m.outlineColorFactor.set(/Body/.test(m.name) ? 0x2a1218 : 0x07070d); });
  recolorea(ella.vrm, /Body_00_SKIN/, (m) => { for (const k of ['map', 'shadeMultiplyTexture']) if (m[k]) m[k] = pintaTextura(m[k], (g, i, w, h) => { g.drawImage(i, 0, 0, w, h); const u = w / 1000; for (const x of [311, 655]) { const a = g.createLinearGradient(x * u, 0, (x + 37) * u, 0); a.addColorStop(0, '#f6c3b0'); a.addColorStop(1, '#f0a898'); g.fillStyle = a; g.fillRect(x * u, 788 * u, 37 * u, 212 * u); } }); });
  for (const a of [el, ella]) recolorea(a.vrm, /./, (m) => { if (m.isMToonMaterial && !/Outline/i.test(m.name)) { m.parametricRimColorFactor?.set(/Eye|Mouth|Brow/.test(m.name) ? '#000000' : '#5d7be0'); m.parametricRimFresnelPowerFactor = 5; m.parametricRimLiftFactor = 0; m.rimLightingMixFactor = 0; m.giEqualizationFactor = .6; const k = /Eye(Iris|White|High)/.test(m.name) ? .50 : a === ella ? .33 : .42; m.color.multiplyScalar(k); m.shadeColorFactor.multiplyScalar(k); m.shadeColorFactor.multiply(new THREE.Color(.80, .74, .95)); } });
  const T = terminal();  const buf = bufanda(); ella.buf = buf; ella.r.scale.setScalar(1.03);
  ella.extra.push((t) => { const n = ella.raw('neck'), c = ella.raw('upperChest') ?? ella.raw('chest'); n.updateWorldMatrix(true, false); const p = n.getWorldPosition(v()), q = ella.r.quaternion.clone(); buf.position.copy(p); buf.quaternion.copy(q); buf.userData.mueve(t, ella.vb ?? 0); });
  const cam = new THREE.PerspectiveCamera(30, 9 / 16, .08, 260); const C = (p, m, fov) => { cam.position.copy(p); cam.up.set(0, 1, 0); cam.lookAt(m); cam.fov = fov; return cam; };
  const llave = new THREE.DirectionalLight('#ffd0a0', 0); T.s.add(llave, llave.target); const contra = new THREE.DirectionalLight('#86a4ff', 0); T.s.add(contra, contra.target);
  const luz = (kp, ki, cp, ci, kc = '#ffcf9e', cc = '#7f9dff', amb = 1.0) => { llave.position.copy(kp); llave.target.position.set(0, 1, 0); llave.intensity = ki; llave.color.set(kc); contra.position.copy(cp); contra.target.position.set(0, 1, 0); contra.intensity = ci; contra.color.set(cc); T.amb.intensity = amb; };
  const quieto = (a, t, f = 0) => { a.base(mov.idle, t * .6 + f, {bote: .6}); const k = a === ella ? .13 : .06; a.gira('leftUpperLeg', 0, 0, -k).gira('rightUpperLeg', 0, 0, k).gira('leftFoot', 0, 0, k * .8).gira('rightFoot', 0, 0, -k * .8); a.manos(t + f); return a; }; // respiración
  const juntos = (d = .36) => { el.en(-d, 0, Math.PI / 2); ella.en(d, 0, -Math.PI / 2); };
  const oElla = () => ella.p('head').add(v(0, .07, 0)), oEl = () => el.p('head').add(v(0, .07, 0));
  const P = {actores: [el, ella]}, est = (cam, foco, o = {}) => ({s: T.s, cam, foco, suelo: T.suelo, ap: .030, mx: .017, ...o});
  const ctx = {M, P, T, el, ella, mov, cam, C, luz, quieto, juntos, oElla, oEl, est, buf};
  const mundo = (t) => T.paso(t);
  // A — apertura: frente a frente bajo la lámpara
  P.A = {entra: () => T.ponReloj('23:56'), pose(t, dt, tg) { juntos(.40); luz(v(1, 4, 5), .55, v(0, 3, -6), 1.5); quieto(el, t); el.mira(oElla(), .9).ojos(oElla()).manos(tg); quieto(ella, t, 1.1); ella.mira(oEl(), .9).ojos(oEl()).manos(tg); el.cara({sad: .35, blink: pestaneo(t, [2.1, 4.9])}); ella.cara({sad: .25, blink: pestaneo(t, [1.4, 3.6, 5.5])}); el.fin(dt, tg); ella.fin(dt, tg); mundo(tg); },
    camara: (t, k) => est(C(v(0, 1.25, 7.6 - .5 * k), v(0, 1.62, 0), 30), 7.6 - .5 * k, {ap: .012, negro: 1 - ss(0, .9, t), brillo: 1.15})};
  // B — sobre el hombro de él: ella
  P.B = {pose(t, dt, tg) { juntos(.40); luz(v(-3, 3.2, 3.2), 1.25, v(5, 3, -3), 1.5); quieto(el, t); el.mira(oElla(), .8).ojos(oElla()); quieto(ella, t, 1.1); const s = ss(2.2, 3.3, t); ella.mira(oEl(), 1, 0, .03 * s).ojos(oEl()); ella.cara({sad: mez(.35, .1, s), happy: .28 * s, blink: Math.max(pestaneo(t, [1.0, 2.5, 4.3]), .06)}); el.fin(dt, tg); ella.fin(dt, tg); mundo(tg); },
    camara: (t, k) => { const h = v(.40, 1.36, 0); return est(C(v(-1.02 + .10 * k, 1.60, .50), v(.42, 1.40, .02), 27), 1.50 - .10 * k); }};
  // C — él, cerca
  P.C = {pose(t, dt, tg) { juntos(.40); luz(v(3, 3.0, 3.4), 1.25, v(-5, 3, -3), 1.6); quieto(ella, t, 1.1); ella.mira(oEl(), .8).ojos(oEl()); quieto(el, t); const b = ss(.5, 1.3, t) * (1 - ss(2.2, 2.9, t)); el.mira(oElla(), 1, .10 * b, .20 * b).ojos(oElla().add(v(0, -.45 * b, 0))); el.cara({sad: .45 + .2 * b, blink: Math.max(pestaneo(t, [.55, 2.35, 3.7]), .22 * b)}); el.fin(dt, tg); ella.fin(dt, tg); mundo(tg); },
    camara: (t, k) => est(C(v(.72 - .06 * k, 1.42, .86), v(-.36, 1.59, -.10), 25), 1.38)};
  // D — le acomoda la bufanda
  P.D = {pose(t, dt, tg) { juntos(.29); luz(v(1, 3.4, 4), 1.0, v(0, 3, -6), 1.9); quieto(ella, t, 1.1); const n = ss(-.35, 1.15, t); ella.mira(oEl(), 1, 0, .06 * ss(1.9, 2.6, t)).ojos(oEl()); ella.cara({happy: .22 * ss(1.4, 2.4, t), sad: .25, blink: pestaneo(t, [.9, 2.6])}); ella.fin(dt, tg);
      quieto(el, t); el.gira('spine', .06); el.mira(ella.p('neck'), .95).ojos(ella.p('neck')); const q = ella.p('neck'), tir = .010 * Math.sin(t * 3.4) * ss(1.3, 1.9, t) * (1 - ss(2.9, 3.7, t)); for (const [l, z] of [['left', -1], ['right', 1]]) { const F = v(.80, .42, -.22 * z).normalize(), c = q.clone().add(v(-.128 - .42 * (1 - n), -.088 + z * tir - .04 * (1 - n), .072 * z)); el.brazo(l, c.addScaledVector(F, -.066), v(-.35, -1, .45 * z), n, mano(l, F, v(.25, 0, -z))); el.dedos(l, 'relajada', t, 'pinza', ss(.55, 1.2, t)); } el.cara({sad: .25, happy: .12, blink: pestaneo(t, [1.7, 3.3])}); el.fin(dt, tg); mundo(tg); },
    camara: (t, k) => est(C(v(.02, 1.40, 3.45 - .15 * k), v(.0, 1.37, 0), 26), 3.4 - .15 * k, {ap: .026})};
  // E — ella habla y ríe; no se la oye
  P.E = {pose(t, dt, tg) { juntos(.42); luz(v(-3.4, 3, 3), 1.3, v(5, 3, -3), 1.6); quieto(el, t); el.mira(oElla(), .8).ojos(oElla()); quieto(ella, t, .4); const m = .5 + .5 * Math.sin(t * 7.3), r = ss(1.6, 2.2, t); ella.gira('neck', 0, 0, .10 * Math.sin(t * 1.3)); ella.mira(oEl(), .9, .22 * Math.sin(t * .95 + .6), .05 * Math.sin(t * 2.1) - .04 * r).ojos(oEl().add(v(0, .1 * Math.sin(t), .25 * Math.sin(t * .9)))); const hab = 1 - r; ella.cara({aa: hab * .55 * m * Math.abs(Math.sin(t * 4.1)), ih: hab * .4 * (1 - m), ou: hab * .3 * Math.abs(Math.sin(t * 3.3 + 1)), happy: mez(.35, .95, r), blink: r > .5 ? 0 : pestaneo(t, [.9])}); el.fin(dt, tg); ella.fin(dt, tg); mundo(tg); },
    camara: (t, k) => est(C(v(-.75, 1.46, .74 - .04 * k), v(.42, 1.36, -.01), 26), 1.36)};
  // G — el abrazo: la cara de ella asoma sobre el hombro de él
  P.G = {pose(t, dt, tg) { luz(v(-4, 3.4, 2.6), 1.15, v(4, 3, -4), 1.9); const a = 1, lle = ss(-.3, 1.1, t), ap = ss(1.2, 2.4, t), me = .004 * Math.sin(t * 1.6);
      const cuerpos = (xe, xa) => { el.en(xe, -.050, Math.PI / 2 + .06); ella.en(xa, .070, -Math.PI / 2 + .06); quieto(ella, t, 1.1); hueso(ella.vrm, 'hips').position.y += .115; ella.gira('leftFoot', .45).gira('rightFoot', .45).gira('spine', .05).gira('chest', .04); quieto(el, t); el.gira('spine', .12).gira('chest', .08); };
      cuerpos(-.16, .16); const falta = mez(.250, .226, ap) - (ella.p('upperChest').x - el.p('upperChest').x); cuerpos(-.16 - falta / 2, .16 + falta / 2); // los pechos se tocan sin atravesarse
      ella.gira('neck', -.08, .10, .10).gira('head', .06, .18, .16); el.gira('neck', .20, -.25, .12).gira('head', .16, -.12, .12); const pe = el.p('upperChest'), pa = ella.p('upperChest');
      const palma = (A, l, c, F, n, codo, k) => A.brazo(l, c.addScaledVector(n, -.022 * (1 - lle)).addScaledVector(F.normalize(), -.062), codo, k, mano(l, F, n)).dedos(l, 'relajada', t, 'apoyo', .55 + .45 * lle);
      palma(ella, 'left', pe.clone().add(v(-.136, -.120 + me, .035)), v(.10, .28, -1), v(1, 0, .05), v(.1, -.85, .9), a); palma(ella, 'right', pe.clone().add(v(-.090, .005 + me, -.045)), v(.10, .30, 1), v(1, 0, -.05), v(.1, -.7, -1), a);
      palma(el, 'right', pa.clone().add(v(.140, .015, .030)), v(-.10, .22, -1), v(-1, 0, .05), v(-.1, -.25, 1), a); palma(el, 'left', pa.clone().add(v(.158, -.125, -.040)), v(-.10, .22, 1), v(-1, 0, -.05), v(-.1, -.7, -1), a);
      ella.cara({sad: .5, happy: .12 * ap, blink: mez(.72, 1, ss(.1, .8, t))}); ella.ojos(v(-3, 1.2, 1)); el.cara({sad: .6, blink: mez(.4, 1, ss(.4, 1.2, t))}); el.ojos(v(3, 1, 2)); el.fin(dt, tg); ella.fin(dt, tg); mundo(tg); },
    camara: (t, k) => { const g = mez(-1.12, -.98, k); return est(C(v(Math.sin(g) * 1.62, 1.56, Math.cos(g) * 1.62), v(.0, 1.43, .03), 25), 1.62); }};
  await otros(ctx);
  for (const [id, p] of Object.entries(P)) { if (id === 'actores') continue; const e = p.entra; p.entra = () => { const s = p.escena?.() ?? T.s; s.add(el.r, el.ojo); for (const o of [ella.r, ella.ojo, buf]) p.sinElla ? o.removeFromParent() : s.add(o); el.r.visible = true; el.viento.set(0, 0, 0); ella.viento.set(0, 0, 0); ella.vb = 0; e?.(); }; }
  return P;
}
