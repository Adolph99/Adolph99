// 112.4–117.5 · «La guerra los hizo enemigos en una mañana. Dejar de serlo les costó años.» Un travelling; una ola de luz transforma la playa.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Boom, Puffs, Tracers, balloon, box, fog, hedgehog, landingCraft, mat, mist, sandbags, sky, stake, sun, point, wood} from '../kit';
import {Draw, Stick, helmetTexture, kneel, mix, rifle, stand, walk} from '../stick';
import {hAt, makeCoast} from './_costa';
import {Casings, flashFx, helmetUp} from './_arma';

const Z = -25, W0 = 114.75, W1 = 115.55, MID = 115.15;
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 900);
  const mkSky = (o: Parameters<typeof sky>[1]) => {const r = sky(scene, o); return {bg: scene.background as THREE.Texture, env: scene.environment as THREE.Texture, sun: r.sunPos};};
  const war = mkSky({top: '#39475a', mid: '#737d84', horizon: '#b4a896', ground: '#464a4e', sunDir: [-0.35, 0.2, -1], sunColor: '#e8c8a0', clouds: 0.85, cloudLight: '#c8c0b4', cloudDark: '#3e4650', sunPower: 4, glow: 0.5, envK: 0.62, seed: 7});
  const peace = mkSky({top: '#3f7ec4', mid: '#9cc6e6', horizon: '#ffdca0', ground: '#7a6a4c', sunDir: [-0.3, 0.16, -1], sunColor: '#ffc870', clouds: 0.34, cloudLight: '#fff0d4', cloudDark: '#c4a0a0', sunPower: 10, glow: 0.85, envK: 0.75, seed: 9});
  const fg = fog(scene, '#a09a90', 0.012);
  const sl = sun(scene, [-0.55, 0.5, -0.65], '#e8d4bc', 2.6, 5, [0, 0.5, Z], 1536);
  const coast = makeCoast(scene, {ships: 14, men: 0, craft: 0, obstacles: 0, grass: 0, balloons: 0});
  const gy = (x: number, z = Z) => hAt(x, z);
  // ---- guerra ----
  const warItems: {o: THREE.Object3D; x: number}[] = [];
  const addW = (o: THREE.Object3D, x: number, y: number, z: number) => {o.position.set(x, y, z); scene.add(o); warItems.push({o, x}); return o;};
  const bags = sandbags(1.25, 3, '#9a8660', 4); addW(bags, -0.62, gy(-0.62, Z + 0.45) - 0.03, Z + 0.45);
  const hh = hedgehog(0.66, mat('#4a3a30', 0.55, {metalness: 0.55})); addW(hh, 0.6, gy(0.6, Z + 0.4) - 0.12, Z + 0.4); hh.rotation.y = 0.5;
  for (let i = 0; i < 26; i++) {const x = (rnd(i, 1) - 0.5) * 18, z = Z - 2 - rnd(i, 2) * 14; const h = i % 3 ? hedgehog(1.05) : stake(1); h.rotation.y = rnd(i, 3) * 6; addW(h, x, gy(x, z) - 0.1, z);}
  for (let i = 0; i < 5; i++) {const x = -12 + i * 6 + rnd(i, 4) * 2, z = -47 - rnd(i, 5) * 8; const b = landingCraft(); (b.userData.ramp as THREE.Group).rotation.x = 1.7; b.rotation.y = (rnd(i, 6) - 0.5) * 0.4; addW(b, x, -0.35, z);}
  for (let i = 0; i < 5; i++) {const x = -44 + i * 22; const b = balloon('#6f787e'); addW(b, x, -6 + rnd(i, 7) * 8, -140 - rnd(i, 8) * 60);}
  for (let i = 0; i < 50; i++) {const x = (rnd(i, 11) - 0.5) * 6, z = Z - 1.5 + rnd(i, 12) * 4; const s = new THREE.Mesh(new THREE.DodecahedronGeometry(0.02 + rnd(i, 13) ** 3 * 0.11, 0), mat('#4c463e', 1)); s.rotation.set(i, i * 2, 0); s.castShadow = true; addW(s, x, gy(x, z) + 0.01, z);}
  for (const [x, z, r] of [[-1.5, Z + 1.2, 0.5], [1.4, Z - 0.6, 2.1]]) addW(box(0.8, 0.05, 0.12, wood('#4e3c2c'), [0, 0, 0], [0, r, 0]), x, gy(x, z) + 0.03, z);
  const casW = new Casings(scene, 70, 1); for (let i = 0; i < 70; i++) casW.lay(i, -0.9 + rnd(i, 14) * 0.8, gy(-0.6, Z + 0.8) + 0.02, Z + 0.6 + rnd(i, 15) * 0.6);
  // ---- paz: hierba y amapolas ----
  const NG = 3200, NP = 620;
  const blade = new THREE.ConeGeometry(0.009, 0.3, 3); blade.translate(0, 0.15, 0);
  const grass = new THREE.InstancedMesh(blade, mat('#fff', 0.9, {emissive: '#2a3408'}), NG);
  const stem = new THREE.CylinderGeometry(0.004, 0.005, 1, 4); stem.translate(0, 0.5, 0);
  const petal = new THREE.CircleGeometry(0.038, 7); petal.rotateX(-Math.PI / 2 + 0.75);
  const stems = new THREE.InstancedMesh(stem, mat('#53702a', 0.9), NP), heads = new THREE.InstancedMesh(petal, mat('#fff', 0.65, {side: THREE.DoubleSide, emissive: '#3a0802'}), NP), hearts = new THREE.InstancedMesh(new THREE.SphereGeometry(0.011, 6, 4), mat('#20140c', 0.8), NP);
  const c = new THREE.Color(), D = new THREE.Object3D();
  const G = Array.from({length: NG}, (_, i) => {const x = (rnd(i, 21) - 0.5) * (i < 2200 ? 7 : 22), z = i < 2200 ? Z - 3 + rnd(i, 22) * 7.2 : Z - 14 + rnd(i, 22) * 12; grass.setColorAt(i, c.set(['#728c34', '#94a844', '#b8b054', '#5e7a30'][i % 4]).multiplyScalar(0.8 + rnd(i, 23) * 0.45)); return {x, z, y: gy(x, z) - 0.02};});
  const Pp = Array.from({length: NP}, (_, i) => {const x = (rnd(i, 31) - 0.5) * (i < 420 ? 6 : 18), z = i < 420 ? Z - 2.6 + rnd(i, 32) * 6 : Z - 12 + rnd(i, 32) * 10; heads.setColorAt(i, c.set(i % 9 === 0 ? '#fff6e0' : i % 9 === 1 ? '#f0b020' : '#e0301c').multiplyScalar(0.85 + rnd(i, 33) * 0.35)); const front = z > Z + 0.3 && Math.abs(x) < 1.4; return {x, z, y: gy(x, z) - 0.02, h: (front ? 0.12 : 0.16) + rnd(i, 34) * (front ? 0.12 : 0.24)};});
  for (const m of [grass, stems, heads, hearts]) {m.frustumCulled = false; m.receiveShadow = true; scene.add(m);}
  const growth = (x: number, sx: number) => clamp((sx - x) * 1.6);
  const flora = (t: number, sx: number) => {
    G.forEach((g, i) => {const k = growth(g.x, sx), wind = Math.sin(t * 1.9 + g.x * 2.2 + g.z) * 0.16; D.position.set(g.x, g.y, g.z); D.rotation.set((rnd(i, 24) - 0.5) * 0.5, rnd(i, 25) * 6, (rnd(i, 26) - 0.5) * 0.5 + wind); D.scale.setScalar(k * (0.55 + rnd(i, 27) * 0.75)); D.updateMatrix(); grass.setMatrixAt(i, D.matrix);});
    Pp.forEach((p, i) => {const k = easeOut(growth(p.x, sx)), wind = Math.sin(t * 1.7 + p.x * 2 + p.z * 1.3) * 0.12, h = p.h * k; D.position.set(p.x, p.y, p.z); D.rotation.set(0, 0, wind); D.scale.set(k, h, k); D.updateMatrix(); stems.setMatrixAt(i, D.matrix); D.position.set(p.x - Math.sin(wind) * h, p.y + Math.cos(wind) * h, p.z); D.rotation.set(0, (rnd(i, 35) - 0.5) * 1.4, wind); D.scale.setScalar(k * (0.75 + rnd(i, 36) * 0.6)); D.updateMatrix(); heads.setMatrixAt(i, D.matrix); D.position.y += 0.006; D.updateMatrix(); hearts.setMatrixAt(i, D.matrix);});
    for (const m of [grass, stems, heads, hearts]) m.instanceMatrix.needsUpdate = true;
  };
  // ---- personajes ----
  const mk = (o: ConstructorParameters<typeof Stick>[0], seed: number) => {const k = new Stick(o, seed, {ppm: 520, box: [-0.95, -0.1, 1.2, 2.05], glow: 0.24}); scene.add(k.mesh); return k;};
  const hY = mk('soldado', 1), sY = mk('silva', 2), hO = mk('anciano', 1), sO = mk('curaAnciano', 2);
  const helm = helmetTexture('de').image as HTMLCanvasElement, gunR = rifle();
  const gunH: Draw = (c, j) => {gunR(c, j); helmetUp(helm, c, j.headC, 0.115, 0.02);};
  // ---- efectos ----
  const smoke = new Puffs(scene, 150, {light: '#e8dccc', shade: '#45434a'}), fire = new Puffs(scene, 150, {add: true}); for (let i = 68; i < 150; i++) fire.hide(i);
  const booms = [new Boom(scene, smoke, fire, 0, [0.15, 0.2, -31], 113.05, 1.5, 'tierra'), new Boom(scene, smoke, fire, 34, [-0.6, 0.1, -35], 114.05, 2.1, 'tierra')];
  booms.forEach((b) => {b.light.visible = false;});
  const tr = new Tracers(scene, 14, '#ffd28a', 7), petals = new Puffs(scene, 70, {light: '#fff6e8', shade: '#ffd0b0', order: 7});
  const flash = flashFx(scene), boomL = point(scene, [0, 2, -28], '#ffa050', 0, 20), fill = point(scene, [0, 2.3, Z + 3], '#ffe4c4', 6, 9);
  // ola de luz
  const bc = document.createElement('canvas'); bc.width = 128; bc.height = 4; const bx = bc.getContext('2d')!; const gr = bx.createLinearGradient(0, 0, 128, 0); gr.addColorStop(0, 'rgba(255,190,90,0)'); gr.addColorStop(0.42, 'rgba(255,205,120,.55)'); gr.addColorStop(0.5, '#fff'); gr.addColorStop(0.58, 'rgba(255,215,140,.6)'); gr.addColorStop(1, 'rgba(255,190,90,0)'); bx.fillStyle = gr; bx.fillRect(0, 0, 128, 4);
  const beam = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 16), new THREE.MeshBasicMaterial({map: new THREE.CanvasTexture(bc), color: new THREE.Color(2.6, 2.1, 1.5), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false})); beam.rotation.z = -0.1; scene.add(beam);
  const look: Built['look'] = {exposure: 1, sun: null, shafts: 0, bloom: 0.5, ao: 1, aoRadius: 0.6, dof: 0.5, focusRange: 1.8, contrast: 1.12, vignette: 0.6};
  return {scene, camera, look, update(t) {
    const w = ramp(t, W0, W1, (k) => k), sx = t < W0 ? -30 : t > W1 ? 30 : lerp(-2.4, 2.4, w) + (w < 0.08 ? -(0.08 - w) * 100 : 0) + (w > 0.9 ? (w - 0.9) * 140 : 0), after = t >= MID;
    const S = after ? peace : war; scene.background = S.bg; scene.environment = S.env; fg.color.set(after ? '#f0cc9c' : '#9c968e'); fg.density = after ? 0.0055 : 0.012;
    sl.color.set(after ? '#ffcb84' : '#dcd0c0'); sl.intensity = after ? 4 : 2.4;
    for (const it of warItems) it.o.visible = it.x > sx;
    casW.mesh.visible = -0.6 > sx; coast.fleet.visible = sx < 0;
    flora(t, sx);
    const gh = gy(-0.8), gs = gy(0.8);
    // jóvenes
    const recoil = t >= 113.7 ? Math.exp(-(t - 113.7) * 8) : 0;
    const flinch = Math.max(0, 1 - Math.abs(t - 113.3) / 0.35) + Math.max(0, 1 - Math.abs(t - 114.3) / 0.35);
    hY.mesh.visible = -0.8 > sx; sY.mesh.visible = 0.8 > sx; hO.mesh.visible = !hY.mesh.visible; sO.mesh.visible = !sY.mesh.visible;
    hY.rim = {color: '#ffcf98', side: 1, k: 0.7}; sY.rim = {color: '#bcd0ee', side: -1, k: 0.7};
    const kh = kneel(t, recoil), ks = kneel(t + 1.7, 0);
    hY.set({...kh, lean: kh.lean + flinch * 0.16, head: kh.head + flinch * 0.12 + noise1(t * 2, 2) * 0.04, front: gunH, helmet: false, turn: 0.6, mood: flinch > 0.35 ? 'dolor' : 'foco', look: [1, 0]}, t).at(-0.82, gh - 0.01, Z + 0.15, camera);
    sY.set({...ks, face: -1, lean: ks.lean + flinch * 0.14, head: ks.head + flinch * 0.1 + noise1(t * 2.3, 5) * 0.04, front: rifle(), turn: 0.6, mood: flinch > 0.35 ? 'dolor' : t > 114.5 ? 'miedo' : 'serio', look: [1, 0]}, t).at(0.84, gs - 0.01, Z - 0.45, camera);
    // ancianos: caminan hasta encontrarse y se dan la mano
    const d = ramp(t, 115.45, 116.55, (k) => k) * 0.4, offer = ramp(t, 116.2, 116.75), shake = ramp(t, 116.75, 116.9) * Math.sin((t - 116.75) * 15) * 0.028, stopK = ramp(t, 116.35, 116.75);
    for (const [s, k, x0, face, g] of [[0, hO, -0.88, 1, gh], [1, sO, 0.88, -1, gs]] as const) {
      const a = walk(d + s * 0.001, t + s), rest = {...stand(t, s), turn: 0.7, fF: [0.16, 0] as [number, number], fB: [-0.12, 0] as [number, number]};
      const p = t < 115.45 ? rest : mix(a, rest, stopK), x = x0 + face * d;
      // la mano llega exactamente al centro (x=0); billboard local +x = derecha de pantalla
      const reach: [number, number] = [Math.abs(x) + 0.005, 1.0 + shake];
      const hF: [number, number] = [lerp(p.hF[0], reach[0], offer), lerp(p.hF[1], reach[1], offer)];
      k.rim = {color: '#ffd08a', side: face === 1 ? 1 : -1, k: 0.9};
      k.set({...p, face: face as 1 | -1, hF, lean: p.lean - offer * 0.03, head: p.head - offer * 0.04, turn: 0.65, mood: t > 116.85 ? 'sonrisa' : t > 116.2 ? 'triste' : 'serio', look: [1, 0]}, t).at(x, g, Z + 0.05 + s * 0.012, camera);
    }
    // cámara: travelling lateral que se acerca
    const tr1 = ramp(t, 112.3, 115.2), inn = ramp(t, 115.2, 117.5), g0 = gy(0);
    const cx = lerp(lerp(-0.3, 0.18, tr1), 0, inn), dist = lerp(lerp(7.0, 6.6, tr1), 4.7, inn);
    const shock = booms.reduce((a, b) => a + (t > b.t0 ? Math.exp(-(t - b.t0) * 6) : 0), 0);
    camera.fov = 40; aim(camera, [cx + lerp(-0.25, 0.1, tr1) * (1 - inn), g0 + lerp(1.4, 1.3, inn) + shock * 0.04, Z + dist], [cx, g0 + lerp(0.72, 0.86, inn), Z], t, 0.008 + shock * 0.04);
    camera.updateProjectionMatrix();
    coast.update(t, camera, after ? 0.8 : 1.6);
    booms.forEach((b) => b.update(t));
    if (after) for (let i = 0; i < 68; i++) {smoke.hide(i); fire.hide(i);}
    boomL.intensity = after ? 0 : booms.reduce((a, b) => a + (t > b.t0 ? 160 * Math.exp(-(t - b.t0) * 8) : 0), 0);
    if (!after) mist(smoke, t, {from: [-16, 0.6, -42], to: [16, 4.5, -29], size: 7, a: 0.45, color: '#a89c8c', i0: 68, n: 36, wind: 1.6});
    else for (let i = 68; i < 104; i++) smoke.hide(i);
    for (let j = 0; j < 2; j++) for (let i = 0; i < 18; i++) {const u = (i / 18 + t * 0.09) % 1, x = [-5, 5.5][j], z = [-37, -33][j]; smoke.set(104 + j * 18 + i, {p: [x + u * u * 4 + rnd(i, j), hAt(x, z) + u * 8, z], s: 0.8 + u * 3.6, a: x > sx && !after ? 0.75 * Math.sin(Math.PI * Math.sqrt(u)) : 0, rot: rnd(i, j) * 6 + t * 0.3, c: '#45403e'});}
    tr.update(t, (i) => [(i % 2 ? -1 : 1) * 14, 1.6 + rnd(i, 2) * 3.4, -31 - rnd(i, 1) * 10], (i) => [(i % 2 ? 1 : -1) * 14, 1.4 + rnd(i, 4) * 3, -31 - rnd(i, 3) * 10], {rate: 8, speed: 40, len: 1.7, w: 0.025, on: !after});
    for (let i = 0; i < 70; i++) {const u = (rnd(i, 41) + t * 0.11 * (0.5 + rnd(i, 42))) % 1, x = -4 + u * 8; petals.set(i, {p: [x, g0 + 0.2 + rnd(i, 43) * 2 + Math.sin(t * 2 + i) * 0.12, Z - 1.5 + rnd(i, 44) * 3.5], s: 0.016 + rnd(i, 45) * 0.022, a: after && x < sx ? 0.95 * Math.sin(Math.PI * u) : 0, c: i % 3 ? '#fff0c8' : '#ff6a4a', e: 0.6, rot: t + i, sy: 0.6});}
    flash.g.position.set(-0.05, gh + 0.97, Z + 0.25); flash.set(t >= 113.7 && t < 113.82 ? 1 : 0, t, 0.6);
    beam.visible = t > W0 && t < W1; beam.position.set(lerp(-2.4, 2.4, w), g0 + 2, Z + 0.35); (beam.material as THREE.MeshBasicMaterial).opacity = Math.sin(Math.PI * w) ** 0.5 * 0.9;
    fill.color.set(after ? '#ffd8a8' : '#d0d8e8'); fill.intensity = after ? 9 : 6; fill.position.set(cx + 0.8, g0 + 2.2, Z + 2.6);
    const hit = Math.max(0, 1 - Math.abs(t - MID) / 0.4);
    Object.assign(look, {exposure: (after ? 0.98 : 0.96) + hit * 0.12, flash: hit * hit * 0.16, sat: after ? 1.08 : 0.55, shadows: after ? '#3a4a78' : '#233c54', highlights: after ? '#ffd28a' : '#cfd6dc', tint: 0.45, sun: after ? S.sun : null, shafts: after ? 0.35 : 0, shaftColor: '#ffc878', focus: camera.position.distanceTo(new THREE.Vector3(0, g0 + 0.9, Z)), bloom: after ? 0.4 : 0.45});
  }};
};
