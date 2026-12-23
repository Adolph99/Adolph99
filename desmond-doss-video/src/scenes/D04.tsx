// 8.0–14.7 · «…con una sola condición: jamás tocaría un fusil.» Patio al sol: aparta el fusil. «Su fe le decía: no matarás.» Su Biblia al sol.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp} from '../engine';
import {Puffs, fog, mist, sky, sun} from '../kit';
import {Pose, Stick, V2, front, frontGo, girar, mix, rifle, stand, walk} from '../stick';
import {crate, patio, rack} from './_patio';
import {Birds, dot, fill, ln, motes, poly} from './_lib';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 500);
  const s = sky(scene, {top: '#3f74c4', mid: '#86b4e6', horizon: '#f4dcb0', ground: '#a98a62', sunDir: [-0.55, 0.55, -0.6], sunColor: '#ffe2ae', clouds: 0.5, cloudLight: '#fff4e2', cloudDark: '#8fa4c4', sunPower: 9});
  fog(scene, '#d9c49c', 0.012); sun(scene, [-0.45, 0.75, 0.55], '#ffe3b4', 2.8, 9, [0, 0, -1], 2048); fill(scene, [5, 3, 3], '#8fb2ff', 0.7);
  const p = patio(scene, {flagAt: [-0.35, 0, -6.2], flagH: 4.25});
  // armero: fusiles en astillero y cajas junto al sargento
  const r1 = rack(8); r1.position.set(1.7, 0, -1.6); r1.rotation.y = -0.25; scene.add(r1);
  const r2 = rack(9); r2.position.set(-2.6, 0, -4.2); r2.rotation.y = 0.2; scene.add(r2);
  for (const [x, y, z, ry, open] of [[1.15, 0, -0.55, -0.2, true], [1.55, 0, -0.95, 0.3, false], [1.5, 0.43, -0.92, 0.1, false], [0.95, 0, -1.5, 0.5, false], [-2.9, 0, -2.2, 0.2, false]] as [number, number, number, number, boolean][]) {const c = crate(0.75, 0.42, 0.45, open); c.position.set(x, y, z); c.rotation.y = ry; scene.add(c);}
  const rim = (st: Stick, k = 0.9) => {st.rim = {color: '#fff0c4', side: -1, k}; scene.add(st.mesh); return st;};
  const doss = rim(new Stick('dossCampo', 1, {ppm: 560})), sarge = rim(new Stick('sargento', 6, {ppm: 520, box: [-1.05, -0.12, 1.25, 2.15]})), first = rim(new Stick('recluta', 8, {ppm: 420}));
  const line = [0, 1, 2, 3].map((i) => rim(new Stick(i % 2 ? 'burlon' : 'recluta', 9 + i, {ppm: 340}), 0.7));
  const drill = [0, 1, 2, 3, 4, 5].map((i) => {const st = rim(new Stick('recluta', 60 + i, {ppm: 150, glow: 0.18}), 0.6); return st;});
  const birds = new Birds(scene, 7, [-6, 9, -30], 7, 0.6, '#3a3a48'), dust = new Puffs(scene, 46, {light: '#fff0cc', shade: '#b08a60'}), air = new Puffs(scene, 40, {add: true});
  // ---- primer plano: la Biblia ----
  const hero = rim(new Stick('dossCampo', 1, {ppm: 950, box: [-0.55, -0.1, 0.75, 2.05]}), 1); hero.mesh.castShadow = false;
  const look = {exposure: 0.98, sun: s.sunPos, shafts: 0.3, shaftColor: '#ffdca0', bloom: 0.35, aoRadius: 0.6, focus: 4.2, focusRange: 1.2, dof: 0.6, sat: 1.04, contrast: 1.1, shadows: '#3a5a90', highlights: '#ffe2b4', tint: 0.3, vignette: 0.5, flash: 0};
  const HZ = 0.9; // él, en el primer plano, está en (0, 0, HZ)
  return {scene, camera, look, update(t) {
    p.update(t); birds.update(t, 0.7, 8);
    const close = t >= 12.25;
    for (const m of [doss, sarge, first, ...line]) m.mesh.visible = !close; hero.mesh.visible = close;
    mist(dust, t, {from: [-7, 0.05, -9], to: [7, 0.5, -2.2], size: 1.5, a: 0.3, color: '#e6c696', wind: 0.6});
    motes(air, t, [-1.5, 0.4, close ? HZ - 0.5 : -1], [1.5, 2.2, close ? HZ + 0.4 : 1.2], '#ffe6b0', close ? 0.5 : 0.35, close ? 0.008 : 0.02);
    drill.forEach((d, i) => {const ph = t * 0.9, x = -5.5 + i * 0.75 + (t - 8) * 0.55; d.set({...walk((t - 8) * 0.8 + i * 0.02, t), helmet: false, hF: [0.1 + Math.sin(ph * 5) * 0.2, 0.86]}, t).at(x, 0, -9.5, camera);});
    if (!close) {
      const travel = ramp(t, 8.0, 10.45), push = ramp(t, 10.5, 12.25, (x) => x);
      aim(camera, [lerp(-1.5, 0.45, travel) - push * 0.16, lerp(1.5, 1.34, travel) - push * 0.04, lerp(5.0, 4.45, travel) - push * 0.6], [lerp(-1.1, 0.04, travel), lerp(1.04, 1.12, travel) + push * 0.1, -0.1], t, 0.012);
      look.focus = Math.hypot(camera.position.x, camera.position.z); look.focusRange = 1.1; look.dof = 0.6;
      // el sargento entrega, se agacha por otro fusil y se lo tiende
      const give1 = ramp(t, 8.15, 8.5) * (1 - ramp(t, 8.8, 9.05)), fetch = ramp(t, 9.0, 9.4) * (1 - ramp(t, 9.65, 10.1)), offer = ramp(t, 10.35, 10.68, easeOut), back = ramp(t, 10.95, 11.25, easeOut);
      const hold: Pose = {...stand(t, 6), face: -1, turn: 0.7, hF: [0.3, 1.0], hB: [0.37, 1.34], fF: [0.18, 0], fB: [-0.18, 0], mood: 'serio', look: [0.8, 0], helmet: true, front: rifle()};
      let sp = hold;
      sp = mix(sp, {...hold, lean: 0.14, hF: [0.52, 1.02], hB: [0.56, 1.38]}, give1);
      sp = mix(sp, {...hold, lean: 0.55, hip: [-0.12, 0.72], hF: [-0.05, 0.62], hB: [0.18, 0.72], head: 0.1}, fetch);
      sp = mix(sp, {...hold, lean: 0.14, hF: [0.5, 0.99], hB: [0.55, 1.36]}, offer);
      sp = mix(sp, {...hold, lean: -0.03, hF: [0.38, 0.96], hB: [0.44, 1.33]}, back);
      const got = t >= 8.65 && t < 9.1;
      sarge.set({...sp, mood: t > 11.15 ? 'asombro' : 'serio', head: sp.head + (t > 11.3 ? Math.sin((t - 11.3) * 5) * 0.04 + 0.06 : 0), talk: t > 10.35 && t < 10.62 ? Math.abs(Math.sin(t * 17)) : t > 11.45 && t < 12 ? Math.abs(Math.sin(t * 14)) * 0.7 : 0, front: got ? undefined : rifle()}, t).at(0.56, 0, -0.04, camera);
      // en posición de «presenten»: el fusil cruzado ante el pecho, de frente
      const arms = (p: Pose): Pose => ({...p, hF: [0.17, 0.93], hB: [-0.1, 1.24], front: rifle()});
      // el primero lo recibe de perfil, se gira y se va de espaldas hacia el fondo
      const leave = Math.max(0, t - 9.15), fd = leave * 1.2;
      const take: Pose = {...stand(t, 8), turn: 0.72, helmet: false, hF: [lerp(0.15, 0.46, give1), lerp(0.85, 1.0, give1)], hB: [lerp(0.0, 0.5, give1), lerp(0.85, 1.36, give1)], front: got ? rifle() : undefined, mood: 'serio', look: [1, 0]};
      const away: Pose = arms({...frontGo(fd, t), view: 'espalda', helmet: false});
      first.set(girar(t < 8.1 ? take : take, away, ramp(t, 8.95, 9.2)), t).at(-0.4 - Math.min(fd, 0.6) * 0.5, 0, -0.04 - fd, camera);
      first.mesh.visible = t < 11.2;
      // él: de frente en la fila, da un paso lateral y se vuelve de perfil hacia el sargento
      const adv = ramp(t, 9.3, 10.2, (x) => x), dx = lerp(-1.32, -0.42, adv);
      const facing: Pose = {...(adv > 0 && adv < 1 ? frontGo(0.9 * adv * 1.6, t) : front(t, 1)), helmet: false, mood: 'neutral', look: [t > 9 && t < 10.3 ? 0.9 : 0, 0]};
      const palm = ramp(t, 10.62, 10.95, easeOut), relax = ramp(t, 11.75, 12.2);
      const shake = t > 10.7 && t < 11.75 ? Math.sin((t - 10.7) * 13) * Math.min(1, (11.75 - t) * 3) : 0;
      const side: Pose = {...stand(t, 1), helmet: false, turn: shake ? 0.2 + shake * 0.55 : lerp(0.9, 0.55, ramp(t, 10.6, 10.75)) + relax * 0.35};
      const reach: V2 = [0.5 + palm * 0.02 + ramp(t, 10.95, 11.2) * 0.04, 1.17], k = palm * (1 - relax * 0.25);
      const prof: Pose = {...side, hF: [lerp(side.hF[0], reach[0], k), lerp(side.hF[1], reach[1], k)], lean: side.lean - palm * 0.05, head: side.head + shake * 0.04, mood: 'neutral', look: [shake ? shake * 0.6 : 0.7, 0],
        front: palm > 0.5 ? (c, j) => {const [x, y] = [j.hF[0], j.hF[1]]; for (const [w, col, r] of [[0.05, '#17120f', 0.14], [0.03, '#f4ead8', 0.136]] as [number, string, number][]) for (let i = 0; i < 4; i++) ln(c, [[x - 0.035 + i * 0.012, y - 0.03 + i * 0.022], [x - 0.04 + i * 0.022, y + r - i * 0.006]], w, col); dot(c, x - 0.006, y + 0.04, 0.048, 0.062, '#f4ead8', 0);} : undefined};
      doss.set(girar(facing, prof, ramp(t, 10.25, 10.52)), t).at(dx, 0, 0.13, camera);
      // la fila, de frente y ya armada; luego se miran unos a otros
      line.forEach((m, i) => {
        const x = -2.15 - i * 0.66 + (i === 0 ? -0.0 : 0), z = -0.5 - (i % 2) * 0.12;
        const stun = t > 11.0 + i * 0.1;
        const base: Pose = arms({...front(t, 9 + i), helmet: false});
        const glance: Pose = arms({...stand(t, 9 + i), face: i % 2 ? -1 : 1, turn: 0.45, fF: [0.13, 0], fB: [-0.13, 0], helmet: false, head: Math.sin(t * 3 + i) * 0.07, mood: i === 1 ? 'sonrisa' : 'asombro', look: [1, 0], talk: i === 1 ? Math.abs(Math.sin(t * 13)) * 0.6 : 0});
        m.set(stun ? girar(base, glance, ramp(t, 11.0 + i * 0.1, 11.25 + i * 0.1)) : base, t).at(x + 0.55, 0, z, camera);
      });
    } else {
      // primer plano: la Biblia abierta y la cámara sube a su cara
      const up = ramp(t, 12.85, 13.9), k = ramp(t, 12.25, 14.9, (x) => x);
      aim(camera, [lerp(0.22, 0.03, k), lerp(1.6, 1.58, up), HZ + lerp(2.22, 2.12, up)], [lerp(0.02, 0.0, up), lerp(1.25, 1.42, up), HZ], t, 0.006);
      camera.position.z -= k * 0.12; look.focus = camera.position.distanceTo(new THREE.Vector3(0, 1.35, HZ)); look.focusRange = 0.5; look.dof = 0.9;
      const lift = ramp(t, 13.0, 13.65), br = Math.sin(t * 2.2) * 0.006;
      const page = (c: CanvasRenderingContext2D, x: number, y: number) => {
        c.save(); c.translate(x, y); c.rotate(0.04 + Math.sin(t * 1.3) * 0.015);
        poly(c, [[-0.22, -0.11], [0.22, -0.11], [0.23, 0.14], [-0.23, 0.14]], '#4a2116', 0.014);
        for (const q of [-1, 1]) {c.fillStyle = '#fbf1d6'; c.strokeStyle = '#17120f'; c.lineWidth = 0.007; c.beginPath(); c.moveTo(0, -0.095); c.quadraticCurveTo(q * 0.1, -0.07, q * 0.205, -0.09); c.lineTo(q * 0.21, 0.135); c.quadraticCurveTo(q * 0.1, 0.165, 0, 0.125); c.closePath(); c.fill(); c.stroke(); for (let i = 0; i < 9; i++) ln(c, [[q * 0.025, 0.1 - i * 0.021], [q * (0.182 - (i % 4 === 3 ? 0.05 : 0)), 0.104 - i * 0.021]], 0.0048, '#8d7450');}
        // hojas que mueve el viento
        for (let n = 0; n < 3; n++) {const u = ((t * 0.85 + n / 3) % 1 + 1) % 1, a = Math.PI * u, x2 = Math.cos(a) * 0.19, lift2 = Math.sin(a) * 0.1; c.fillStyle = n % 2 ? '#fff8e4' : '#f3e6c4'; c.strokeStyle = 'rgba(60,40,20,.75)'; c.lineWidth = 0.005; c.beginPath(); c.moveTo(0, -0.092); c.quadraticCurveTo(x2 * 0.6, -0.07 + lift2 * 1.2, x2, -0.085 + lift2); c.lineTo(x2 * 1.02, 0.135 + lift2 * 1.1); c.quadraticCurveTo(x2 * 0.5, 0.17 + lift2 * 1.2, 0, 0.122); c.closePath(); c.fill(); c.stroke();}
        ln(c, [[0, -0.095], [0, 0.125]], 0.006, '#7a5a38'); ln(c, [[0.015, -0.095], [0.03 + Math.sin(t * 4) * 0.02, -0.19]], 0.017, '#b3232c');
        c.restore();
      };
      hero.set({...front(t, 1), helmet: false, hF: [0.2, 1.03 + br], hB: [-0.2, 1.03 + br], mood: t > 13.6 ? 'sonrisa' : lift < 0.4 ? 'cerrado' : 'neutral', look: [0, lerp(-0.8, 0.15, lift)],
        front: (c) => {page(c, 0, 1.12 + br); for (const q of [-1]) {dot(c, q * 0.205, 1.05 + br, 0.042, 0.042, '#f4ead8', 0.016); ln(c, [[q * 0.205, 1.06 + br], [q * 0.155, 1.075 + br]], 0.03, '#17120f'); ln(c, [[q * 0.205, 1.06 + br], [q * 0.157, 1.074 + br]], 0.014, '#f4ead8');}}}, t).at(0, 0, HZ, camera);
    }
    look.flash = clamp(1 - Math.abs(t - 12.27) / 0.12) * 0.12 + noise1(t, 1) * 0; look.exposure = close ? 1.0 + easeOut(ramp(t, 12.9, 14.2)) * 0.06 : 0.98;
  }};
};
