// 100.0–104.9 · «Y el hombre de la ametralladora y el hombre de las tres balas se hicieron amigos.»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, Wheat, box, grimeTex, ground, mat, normalTex, paint, sky, sun, wood} from '../kit';
import {Draw, Pose, Stick, mix, rifle, stand, walk} from '../stick';
import {palomas} from './_palomas';

/** Ametralladora en brazos (para la sombra de guerra). */
const mg: Draw = (c, j) => {const [x, y] = j.hF; const ln = (a: [number, number], b: [number, number], w: number) => {c.strokeStyle = '#111'; c.lineWidth = w; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke();}; ln([x - 0.28, y - 0.03], [x + 0.3, y + 0.03], 0.1); ln([x + 0.28, y + 0.03], [x + 0.72, y + 0.08], 0.045); ln([x + 0.6, y + 0.06], [x + 0.52, y - 0.22], 0.028); ln([x + 0.6, y + 0.06], [x + 0.72, y - 0.2], 0.028); ln([x - 0.26, y - 0.03], [x - 0.44, y - 0.12], 0.09); ln([x + 0.02, y - 0.02], [x + 0.06, y - 0.2], 0.07);};
/** Sombra en la pared: copia desenfocada y oscura de una lámina. */
const shadowOf = (scene: THREE.Scene, s: Stick) => {const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {t: {value: s.mesh.material.map}, k: {value: 0}, br: {value: 0}, time: {value: 0}}, vertexShader: 'varying vec2 v; void main(){v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `uniform sampler2D t; uniform float k,br,time; varying vec2 v; float h(vec2 p){return fract(sin(dot(p,vec2(12.99,78.23)))*43758.5);} float n(vec2 p){vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);} void main(){float a=0.; vec2 u=v+vec2(sin(v.y*23.+time*2.),cos(v.x*19.+time*1.7))*.002; for(int x=-2;x<=2;x++)for(int y=-2;y<=2;y++) a+=step(.5,texture2D(t,u+vec2(x,y)*.0045).a); a/=25.; float d=n(v*vec2(14.,20.)-vec2(0.,time*1.2))*.7+n(v*40.)*.3; a*=smoothstep(br*1.3-.2,br*1.3,d); float edge=(1.-smoothstep(br*1.3,br*1.3+.12,d))*step(.01,br); gl_FragColor=vec4(mix(vec3(.006,.004,.014),vec3(1.6,.9,.5),edge), a*k);}`}); const q = new THREE.Mesh(s.mesh.geometry, m); q.renderOrder = 1; scene.add(q); return {q, m};};

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 300);
  sky(scene, {top: '#5b8fd0', mid: '#a9cbee', horizon: '#ffe2bd', ground: '#7a8a55', sunDir: [-0.55, 0.45, 0.6], sunColor: '#ffd9a0', clouds: 0.55, cloudLight: '#fff3e2', cloudDark: '#c3a9b4', sunPower: 6, envK: 0.55});
  sun(scene, [-0.55, 0.62, 0.55], '#ffd49c', 2.5, 6, [0, 0.8, 0], 2048);
  // ---- jardín ----
  ground(scene, 40, 30, 40, () => 0, '#6f8a3c', {color2: '#56702e', kind: 'tela', rep: 30, at: [0, -0.012, 6]});
  const stone = mat('#d9c3a0', 0.9, {map: grimeTex('cemento', 3, 0.66), normalMap: normalTex('cemento', 3, 3)}), stoneD = mat('#a8906e', 0.9, {map: grimeTex('cemento', 2, 0.6), normalMap: normalTex('cemento', 2, 3)});
  const pave = paint(512, 512, (c) => {c.fillStyle = '#8d7c66'; c.fillRect(0, 0, 512, 512); for (let j = 0; j < 8; j++) for (let i = 0; i < 6; i++) {const v = 160 + rnd(i, j) * 55; c.fillStyle = `rgb(${v},${v - 14},${v - 38})`; c.beginPath(); c.roundRect(i * 92 + (j % 2) * 40 - 30, j * 64 + 3, 86, 58, 12); c.fill();}}); pave.wrapS = pave.wrapT = THREE.RepeatWrapping; pave.repeat.set(1.5, 4);
  const path = new THREE.Mesh(new THREE.PlaneGeometry(2.8, 9), mat('#ffffff', 0.85, {map: pave})); path.rotation.x = -Math.PI / 2; path.position.set(0, 0.002, 3.4); path.receiveShadow = true; scene.add(path);
  // fachada de la iglesia
  const WZ = -1.15;
  const wallT = paint(1024, 640, (c) => {c.fillStyle = '#c9ad84'; c.fillRect(0, 0, 1024, 640); for (let j = 0; j < 14; j++) for (let i = 0; i < 12; i++) {const v = rnd(i, j + 5); c.fillStyle = `rgb(${208 + v * 34},${186 + v * 30},${146 + v * 28})`; c.fillRect(i * 96 + (j % 2) * 48 - 48 + 3, j * 48 + 3, 90, 42);} for (let i = 0; i < 5000; i++) {c.fillStyle = `rgba(90,60,40,${rnd(i, 7) * 0.12})`; c.fillRect(rnd(i, 8) * 1024, rnd(i, 9) * 640, 3, 3);}});
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(5.6, 2.45), mat('#ffffff', 0.95, {map: wallT, normalMap: normalTex('cemento', 3, 2)})); wall.position.set(0, 1.225, WZ); wall.receiveShadow = true; scene.add(wall);
  scene.add(box(5.8, 0.16, 0.28, stoneD, [0, 2.5, WZ]), box(5.8, 0.24, 0.14, stoneD, [0, 0.12, WZ + 0.02]));
  // torre y tejado detrás
  scene.add(box(1.5, 6, 1.4, stone, [1.35, 3, -3.2]), box(1.7, 0.16, 1.6, stoneD, [1.35, 4.6, -3.2]), box(1.7, 0.16, 1.6, stoneD, [1.35, 6, -3.2]));
  const roof = mat('#8a4432', 0.8, {normalMap: normalTex('madera', 3, 4)}); const spire = new THREE.Mesh(new THREE.ConeGeometry(1.15, 2.2, 4), roof); spire.position.set(1.35, 7.15, -3.2); spire.rotation.y = Math.PI / 4; scene.add(spire, box(0.07, 0.6, 0.07, stoneD, [1.35, 8.45, -3.2]), box(0.32, 0.07, 0.07, stoneD, [1.35, 8.52, -3.2]));
  for (const s of [-1, 1]) scene.add(box(3.4, 0.14, 1.8, roof, [-1.6, 2.93, -2.9 + s * 0.6], [s * 0.7, 0, 0])); scene.add(box(3.2, 2.6, 1.2, stone, [-1.6, 1.3, -2.9]));
  const dark = mat('#2a2230', 0.3, {emissive: '#ffb060', emissiveIntensity: 0.25});
  scene.add(box(0.46, 0.8, 0.05, dark, [1.35, 5.2, -2.48])); const rose = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.07, 8, 24), stoneD); rose.position.set(1.35, 3.7, -2.48); scene.add(rose, new THREE.Mesh(new THREE.CircleGeometry(0.32, 24), dark).translateX(1.35).translateY(3.7).translateZ(-2.49));
  // puerta en arco y ventanas en la fachada
  const arco = new THREE.Mesh(new THREE.TorusGeometry(1.02, 0.07, 8, 48, Math.PI), stoneD); arco.position.set(0, 1.35, WZ); arco.castShadow = true; scene.add(arco, box(0.14, 1.35, 0.08, stoneD, [-1.02, 0.68, WZ + 0.02]), box(0.14, 1.35, 0.08, stoneD, [1.02, 0.68, WZ + 0.02]));
  // hiedra y rosas
  const leafG = new THREE.CircleGeometry(0.05, 6), IV = 620, ivy = new THREE.InstancedMesh(leafG, mat('#ffffff', 0.8, {side: THREE.DoubleSide}), IV), rosas = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.032, 0), mat('#ffffff', 0.7, {emissive: '#5a1020', emissiveIntensity: 0.4}), 90), o = new THREE.Object3D(), c = new THREE.Color();
  for (let i = 0; i < IV; i++) {const s = i % 2 ? 1 : -1, u = rnd(i, 3); o.position.set(s * (1.35 + (rnd(i, 4) - 0.5) * 0.75 * (1.1 - u) - u * u * 0.3), u * 2.9, WZ + 0.02 + rnd(i, 5) * 0.08); o.rotation.set(rnd(i, 6) - 0.5, rnd(i, 7) - 0.5, rnd(i, 8) * 6); o.scale.setScalar(0.6 + rnd(i, 9) * 0.9); o.updateMatrix(); ivy.setMatrixAt(i, o.matrix); ivy.setColorAt(i, c.set('#5c7d33').multiplyScalar(0.6 + rnd(i, 10) * 0.8)); if (i < 90) {o.position.z += 0.07; o.scale.setScalar(0.7 + rnd(i, 11)); o.updateMatrix(); rosas.setMatrixAt(i, o.matrix); rosas.setColorAt(i, c.set(i % 3 ? '#d8344a' : '#ffb3c1'));}}
  ivy.receiveShadow = true; scene.add(ivy, rosas);
  // flores, hierba, banco, árboles en flor
  const F = 260, fl = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.028, 0), mat('#ffffff', 0.6, {emissive: '#332211', emissiveIntensity: 0.5}), F);
  for (let i = 0; i < F; i++) {const s = i % 2 ? 1 : -1; o.position.set(s * (1.05 + rnd(i, 21) * 1.6), 0.09 + rnd(i, 22) * 0.09, WZ + 0.2 + rnd(i, 23) * 4.6); o.rotation.set(rnd(i), rnd(i, 2), 0); o.scale.setScalar(0.7 + rnd(i, 24) * 0.7); o.updateMatrix(); fl.setMatrixAt(i, o.matrix); fl.setColorAt(i, c.set(['#fff4f0', '#ffcf3a', '#e8486a', '#b07ae0'][i % 4]));}
  fl.frustumCulled = false; scene.add(fl);
  const grass = new Wheat(scene, 2600, [-4, WZ + 0.1], [4, 6], () => -0.02, '#86a94a', (x) => Math.abs(x) < 1.02, 3, 0.2);
  const TREES = [[-1.42, 2.8, -0.5], [1.48, 2.95, -0.55], [-2.7, 3.9, -3.4], [3.0, 3.6, -3]], BN = 2600, bloom = new THREE.InstancedMesh(new THREE.CircleGeometry(0.06, 5), mat('#ffffff', 0.85, {side: THREE.DoubleSide, emissive: '#8a4a58', emissiveIntensity: 0.55}), BN);
  for (let i = 0; i < BN; i++) {const [x, y, z] = TREES[i % 4], a = rnd(i, 61) * 6.283, b = Math.acos(rnd(i, 62) * 2 - 1), rr = Math.cbrt(rnd(i, 63)) * (0.55 + 0.45 * Math.abs(Math.sin(a * 3 + b * 4))); o.position.set(x + Math.sin(b) * Math.cos(a) * rr * 0.95, y + Math.cos(b) * rr * 0.65, z + Math.sin(b) * Math.sin(a) * rr * 0.6); o.rotation.set(rnd(i, 64) * 2 - 1, rnd(i, 65) * 2 - 1, rnd(i, 66) * 6); o.scale.setScalar(0.6 + rnd(i, 67) * 0.8); o.updateMatrix(); bloom.setMatrixAt(i, o.matrix); bloom.setColorAt(i, c.set(['#ffc4d2', '#f59ab5', '#ffe3ea', '#ffd0dc'][i % 4]));}
  bloom.castShadow = true; scene.add(bloom);
  const bench = wood('#7a4a28'); scene.add(box(0.9, 0.06, 0.34, bench, [-1.35, 0.44, -0.7]), box(0.9, 0.3, 0.05, bench, [-1.35, 0.72, -0.86]), box(0.05, 0.86, 0.34, bench, [-1.8, 0.43, -0.72]), box(0.05, 0.86, 0.34, bench, [-0.9, 0.43, -0.72]));
  // ---- personajes y sus sombras de guerra ----
  const H = new Stick('abrigo', 1, {ppm: 650, box: [-0.75, -0.08, 0.95, 1.95]}), S = new Stick('cura', 2, {ppm: 650, box: [-0.75, -0.08, 0.95, 1.95]});
  H.rim = {color: '#ffe0a8', side: -1, k: 0.9}; S.rim = {color: '#ffe0a8', side: -1, k: 0.9}; scene.add(H.mesh, S.mesh);
  const Hw = new Stick('soldado', 1, {ppm: 300, box: [-0.85, -0.08, 1.15, 2.1]}), Sw = new Stick('silva', 2, {ppm: 300, box: [-0.85, -0.08, 1.15, 2.1]});
  const sh = shadowOf(scene, Hw), ss = shadowOf(scene, Sw);
  const petals = new THREE.InstancedMesh(new THREE.CircleGeometry(0.028, 7), new THREE.MeshStandardMaterial({color: '#ffffff', side: THREE.DoubleSide, roughness: 0.8, emissive: '#c8788a', emissiveIntensity: 0.5}), 420); petals.frustumCulled = false; scene.add(petals);
  for (let i = 0; i < 420; i++) petals.setColorAt(i, c.set(['#ffd5de', '#ffc0cd', '#fff1f2'][i % 3]));
  const doves = palomas(scene, 10), dust = new Puffs(scene, 90, {add: true, order: 7});

  const look = {exposure: 0.98, sun: new THREE.Vector3(-30, 24, -40), shafts: 0.3, shaftColor: '#ffd59a', bloom: 0.35, threshold: 1.1, ao: 1, aoRadius: 0.4, focus: 4, focusRange: 1.2, dof: 0.6, sat: 1.06, contrast: 1.08, shadows: '#3a3a6a', highlights: '#ffdcae', tint: 0.35, vignette: 0.55, flash: 0};
  return {scene, camera, look, update(t) {
    // llegada
    const hx = lerp(-1.22, -0.5, ramp(t, 99.8, 102.1, (x) => x)), sx = lerp(1.55, 0.5, ramp(t, 100.9, 102.85, (x) => x));
    const close = ramp(t, 103.0, 103.45), hug = ramp(t, 103.85, 104.3);
    const Hx = lerp(lerp(hx, -0.36, close), -0.2, hug), Sx = lerp(lerp(sx, 0.36, close), 0.23, hug);
    const walkH = t < 102.1 || (t > 103 && t < 103.45), walkS = t < 102.85 || (t > 103 && t < 103.45);
    const nervous: Pose = {...stand(t, 1), turn: 0.65, mood: 'miedo', head: 0.06 + noise1(t * 2.2, 4) * 0.08, look: [0.6 + noise1(t * 3, 5) * 0.4, -0.2], hF: [0.14 + Math.sin(t * 11) * 0.025, 1.04], hB: [0.1 - Math.sin(t * 11) * 0.025, 1.02], lean: 0.04};
    const calm: Pose = {...stand(t, 2), turn: 0.7, mood: 'sonrisa', hF: [0.1, 1.08], hB: [-0.16, 0.82]};
    let ph: Pose = walkH ? {...walk(Hx + 1.22, t), mood: 'miedo', turn: 0.75, hF: [0.14 + Math.sin(t * 11) * 0.025, 1.04]} : nervous;
    let ps: Pose = walkS ? {...walk(1.55 - Sx, t), mood: 'sonrisa', hF: [0.1, 1.06]} : calm;
    const shake = ramp(t, 103.2, 103.5), bob = Math.sin((t - 103.4) * 19) * 0.035 * ramp(t, 103.45, 103.6) * (1 - ramp(t, 103.8, 103.95));
    if (shake > 0) {
      ph = mix(ph, {...stand(t, 1), turn: 0.8, mood: t > 103.55 ? 'sonrisa' : 'asombro', lean: 0.08, hF: [0.36, 1.02 + bob], hB: [-0.1, 0.84]}, shake);
      ps = mix(ps, {...stand(t, 2), turn: 0.8, mood: 'sonrisa', lean: 0.08, hF: [0.36, 1.02 + bob], hB: [-0.1, 0.84]}, shake);
    }
    if (hug > 0) {
      const pat = Math.sin(t * 13) * 0.02 * hug;
      ph = mix(ph, {...stand(t, 1), turn: 0.6, lean: 0.14, head: 0.2, mood: 'sonrisa', hF: [0.46, 1.14 + pat], hB: [0.4, 0.98], fF: [0.12, 0], fB: [-0.16, 0]}, hug);
      ps = mix(ps, {...stand(t, 2), turn: 0.55, lean: 0.12, head: 0.14, mood: 'cerrado', hF: [0.46, 1.22 - pat], hB: [0.4, 1.06], fF: [0.12, 0], fB: [-0.16, 0]}, hug);
    }
    ps.face = -1;
    H.set(ph, t).at(Hx, 0, 0.012); S.set(ps, t).at(Sx, 0, -0.012);
    // sombras de guerra en la pared
    const br = ramp(t, 103.4, 104.35, (x) => x);
    Hw.set({...stand(t * 0.6, 1), turn: 0.9, lean: 0.14, mood: 'foco', hF: [0.14, 0.98], hB: [0.34, 1.04], fF: [0.24, 0], fB: [-0.24, 0], front: mg}, t);
    Sw.set({...stand(t * 0.6, 2), face: -1, turn: 0.9, lean: 0.16, mood: 'serio', hF: [0.12, 0.98], hB: [0.42, 1.14], front: rifle()}, t);
    const put = (w: ReturnType<typeof shadowOf>, x: number, k: number) => {w.q.position.set(x, 0.14, WZ + 0.14); w.q.scale.setScalar(1.3); w.m.uniforms.k.value = k; w.m.uniforms.br.value = br; w.m.uniforms.time.value = t; w.q.visible = k > 0.01 && br < 0.999;};
    put(sh, clamp(Hx - 0.25, -0.66, -0.56), 0.9 * ramp(t, 100.35, 101.0)); put(ss, clamp(Sx + 0.25, 0.56, 0.66), 0.9 * ramp(t, 101.75, 102.3));
    // cámara
    const a = ramp(t, 100, 103.3, (x) => x), b = ramp(t, 103.2, 104.9, easeOut);
    const cz = lerp(lerp(5.5, 4.55, a), 3.3, b); camera.fov = 40; aim(camera, [lerp(-0.3, 0.12, a) * (1 - b) - 0.08 * b, lerp(1.35, 1.25, a), cz], [0, lerp(lerp(1.24, 1.18, a), 1.1, b), 0], t, 0.006);
    look.focus = cz; look.focusRange = 1.25; look.dof = lerp(0.45, 0.8, b);
    const bloomT = t > 103.45 ? Math.exp(-(t - 103.45) * 2.5) : 0; look.flash = bloomT * 0.06; look.exposure = 0.98 + bloomT * 0.1; look.shafts = 0.3 + bloomT * 0.4;
    grass.update(t, 0.6);
    // pétalos: lluvia suave + estallido desde las sombras
    for (let i = 0; i < 420; i++) {
      let x = 0, y = -5, z = 0, s = 1;
      if (i < 140) {const u = (t * (0.09 + rnd(i, 41) * 0.08) + rnd(i, 42)) % 1; x = (rnd(i, 43) - 0.5) * 4.4 + u * 0.8 + Math.sin(t * 1.7 + i) * 0.12; y = 3.1 - u * 3.2; z = -0.9 + rnd(i, 44) * 3.4;}
      else {const born = 103.45 + rnd(i, 45) * 0.75, u = t - born; if (u > 0) {const side = i % 2 ? 1 : -1, e = 1 - Math.exp(-u * 2.2); x = side * (0.55 + rnd(i, 46) * 0.6) + (rnd(i, 47) - 0.5) * 1.5 * e - side * e * 0.15; y = 0.35 + rnd(i, 48) * 1.8 + e * (rnd(i, 49) - 0.25) * 1.1 - u * u * 0.18; z = WZ + 0.2 + e * rnd(i, 50) * 1.3; s = 1.15;}}
      o.position.set(x, y, z); o.rotation.set(t * (2 + rnd(i) * 3) + i, t * 1.3 + i * 2, i); o.scale.set(s, s * 0.65, s); o.updateMatrix(); petals.setMatrixAt(i, o.matrix);
    }
    petals.instanceMatrix.needsUpdate = true;
    for (const q of doves) {const i = q.i, u = t - (103.55 + i * 0.06); q.g.visible = u > 0; if (u <= 0) continue; const side = i % 2 ? 1 : -1, e = easeOut(clamp(u / 1.6)); q.g.position.set(side * (0.75 + e * (0.1 + rnd(i, 101) * 0.45)), 1.1 + rnd(i, 102) * 0.5 + u * (0.5 + rnd(i, 103) * 0.6), WZ + 0.35 + u * 0.25); q.g.rotation.set(-0.4, side * (0.7 + rnd(i, 106) * 0.5), side * -0.2); q.flap(u);}
    for (let i = 0; i < 90; i++) dust.set(i, {p: [(rnd(i, 91) - 0.5) * 3 + noise1(t * 0.3, i) * 0.2, (rnd(i, 92) * 2.6 + t * 0.04) % 2.6, -0.8 + rnd(i, 93) * 3], s: 0.008 + rnd(i, 94) * 0.014, a: 0.2 + 0.4 * Math.abs(noise1(t * 0.9, i)), c: '#ffe2a8', e: 2});
  }};
};
