// 48.4–53.95 · «El casco cayó y rodó por la arena. Cada vez que cierro los ojos, lo veo.» Cámara lenta a ras de arena → Heinrich anciano.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {Puffs, Sea, box, cyl, fbm, fog, ground, hedgehog, mat, paint, point, sky, sun, wood} from '../kit';
import {Stick, stand} from '../stick';

const CUT = 51.6;
/** Casco M1 con red, ala y barboquejo. */
const makeHelmet = (ghost = false) => {
  const net = paint(1024, 512, (c, w, h) => {c.fillStyle = '#6f6a42'; c.fillRect(0, 0, w, h); for (let i = 0; i < 5000; i++) {c.fillStyle = `rgba(${rnd(i, 1) > 0.5 ? '35,32,18' : '165,150,100'},${0.1 + rnd(i, 2) * 0.22})`; c.beginPath(); c.arc(rnd(i, 3) * w, rnd(i, 4) * h, 2 + rnd(i, 5) * 9, 0, 7); c.fill();} for (const [col, o, lw] of [['rgba(20,16,8,.8)', 5, 7], ['#a89668', 0, 4]] as const) {c.strokeStyle = col; c.lineWidth = lw; for (let x = -h; x < w + h; x += 46) {c.beginPath(); c.moveTo(x, o); c.lineTo(x + h, h + o); c.moveTo(x, o); c.lineTo(x - h, h + o); c.stroke();}}});
  const g = new THREE.Group(), body = new THREE.Group(); g.add(body);
  const prof = [[0.158, -0.052], [0.147, -0.04], [0.14, -0.02], [0.136, 0.015], [0.128, 0.052], [0.11, 0.085], [0.08, 0.108], [0.042, 0.121], [0.001, 0.125]].map(([x, y]) => new THREE.Vector2(x, y));
  const m = mat('#e8e2cc', 0.72, {map: net, metalness: 0.15, side: THREE.FrontSide, transparent: ghost, opacity: ghost ? 0 : 1, depthWrite: !ghost, emissive: ghost ? '#ffd6a0' : '#000000', emissiveMap: ghost ? net : null, emissiveIntensity: ghost ? 0.75 : 1});
  const inner = mat('#8a7a52', 0.9, {emissive: ghost ? '#000000' : '#1c1608', side: THREE.BackSide, transparent: ghost, opacity: ghost ? 0 : 1, depthWrite: !ghost});
  const dome = new THREE.Mesh(new THREE.LatheGeometry(prof, 56), m), in2 = new THREE.Mesh(dome.geometry, inner);
  const lip = new THREE.Mesh(new THREE.TorusGeometry(0.157, 0.0055, 8, 64), mat('#565232', 0.55, {metalness: 0.45, transparent: ghost, opacity: ghost ? 0 : 1})); lip.rotation.x = Math.PI / 2; lip.position.y = -0.052;
  in2.visible = !ghost; body.add(dome, in2, lip); body.scale.set(1, 1, 1.14); for (const x of [dome, in2, lip]) x.castShadow = !ghost;
  const leather = mat('#a98e5c', 0.85, {transparent: ghost, opacity: ghost ? 0 : 1});
  for (const s of [-1, 1]) {const c = new THREE.CatmullRomCurve3([new THREE.Vector3(s * 0.145, -0.035, 0), new THREE.Vector3(s * 0.175, -0.05, 0.05), new THREE.Vector3(s * 0.14, -0.056, 0.13), new THREE.Vector3(s * 0.07, -0.056, 0.2)]); const t = new THREE.Mesh(new THREE.TubeGeometry(c, 24, 0.0085, 5), leather); t.castShadow = !ghost; g.add(t);}
  const mats = [m, inner, lip.material as THREE.MeshStandardMaterial, leather];
  return {g, dome, body, setOpacity: (o: number) => {for (const x of mats) x.opacity = o; g.visible = o > 0.005;}};
};

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.04, 500);
  sky(scene, {top: '#4a6076', mid: '#98a0a0', horizon: '#eecfa0', ground: '#57544e', sunDir: [-0.45, 0.2, -1], sunColor: '#ffd09a', clouds: 0.7, cloudLight: '#f4dcbc', cloudDark: '#58626c', sunPower: 8, glow: 0.7, envK: 0.6, seed: 6});
  const fg = fog(scene, '#b8a994', 0.045);
  const sl = sun(scene, [-0.75, 0.42, -0.45], '#ffd0a0', 3.6, 2.2, [0, 0, -0.7], 2048); sl.shadow.normalBias = 0.008; sl.shadow.radius = 3;
  const sand = new THREE.Group(); scene.add(sand);
  // arena con ondas, piedrecitas y conchas
  const gy = (x: number, z: number) => (fbm(x * 1.6 + 4, z * 1.6, 3, 4) - 0.5) * 0.045 * clamp(Math.abs(x + Math.sin(z * 2) * 0.1) * 3 + Math.abs(z) * 0.2) + (z < -5 ? (z + 5) * 0.06 : 0);
  ground(sand, 9, 12, 180, gy, '#ab9068', {color2: '#87704f', at: [0, 0, -2], rep: 6, rough: 0.82, nk: 1.3});
  const pebbles = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), mat('#ffffff', 0.85), 900), o = new THREE.Object3D(), col = new THREE.Color();
  for (let i = 0; i < 900; i++) {const x = (rnd(i, 1) - 0.5) * 5, z = 1.4 - rnd(i, 2) * 6, k = 0.004 + rnd(i, 3) ** 5 * 0.028; o.position.set(x, gy(x, z) + k * 0.3, z); o.rotation.set(rnd(i, 4) * 6, rnd(i, 5) * 6, 0); o.scale.set(k, k * 0.55, k); o.updateMatrix(); pebbles.setMatrixAt(i, o.matrix); pebbles.setColorAt(i, col.set(['#6a5c48', '#d8c7a4', '#8d7c62', '#4c463e'][i % 4]));}
  pebbles.castShadow = pebbles.receiveShadow = true; sand.add(pebbles);
  sand.add(box(0.55, 0.035, 0.07, wood('#6a5238'), [-0.55, 0.01, -0.9], [0, 0.6, 0.03]));
  const shell = mat('#d9a441', 0.3, {metalness: 0.85}); for (const [x, z, r] of [[0.33, 0.15, 0.4], [-0.3, -0.45, 2], [0.5, -1.3, 1.1], [-0.22, 0.42, 2.7]]) sand.add(cyl(0.011, 0.013, 0.07, shell, [x, gy(x, z) + 0.012, z], [Math.PI / 2, 0, r], 8));
  for (const [x, z, s, r] of [[-1.5, -3.6, 0.8, 1], [1.35, -2.8, 0.7, 2.4], [2.2, -5.5, 1, 0.3], [-2.6, -7, 1.1, 1.7]]) {const h = hedgehog(s); h.position.set(x, gy(x, z) - 0.1, z); h.rotation.y = r; sand.add(h);}
  const sea = new Sea(sand, 80, 60, [0, -0.33, -38], 0.14, '#35555c', 80, 0.2);
  // lengua de agua con espuma que llega hasta el casco
  const wAlpha = paint(512, 512, (c, w, h) => {const d = c.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {const edge = 450 + (fbm(x / 45, 1, 5, 5) - 0.5) * 120 + (fbm(x / 9, y / 9, 3, 3) - 0.5) * 26, i = (y * w + x) * 4, k = y < edge ? 1 : 0, foam = clamp(1 - (edge - y) / 30) * k * clamp(fbm(x / 7, y / 7, 2, 3) * 2.6 - 0.6), lace = clamp((0.09 - Math.abs(fbm(x / 26, y / 18, 9, 4) - 0.5)) * 14) * clamp(1 - (edge - y) / 200) * k; d.data[i] = foam * 255; d.data[i + 1] = lace * 255; d.data[i + 2] = k * 255; d.data[i + 3] = 255;} c.putImageData(d, 0, 0);});
  wAlpha.colorSpace = THREE.NoColorSpace;
  const water = new THREE.Mesh(new THREE.PlaneGeometry(6, 5, 1, 1), new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {tx: {value: wAlpha}, o: {value: 1}}, vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform sampler2D tx; uniform float o; varying vec2 u; void main(){vec3 t=texture2D(tx,u).rgb; if(t.b<.02)discard; float f=max(t.r*.95,t.g*.55); vec3 c=mix(vec3(.16,.19,.17),vec3(.78,.74,.66),f); gl_FragColor=vec4(c,(.34+f*.55)*o*smoothstep(0.,.12,u.x)*smoothstep(1.,.88,u.x));}'}));
  water.rotation.x = -Math.PI / 2; water.renderOrder = 3; sand.add(water);
  // surco: cinta oscura que se va dibujando detrás del casco
  const HIT = 48.9, STOP = 50.85;
  const path = (t: number) => {const u = clamp((t - HIT) / (STOP - HIT)), e = 1 - Math.pow(1 - u, 1.8); return {x: -0.28 * (1 - e) + Math.sin(e * 5) * 0.07 * (1 - e * 0.5), z: lerp(-1.75, 0, e), e};};
  const NS = 120, fpos = new Float32Array(NS * 6), idx: number[] = [];
  for (let i = 0; i < NS; i++) {const a = path(lerp(HIT, STOP, i / (NS - 1))), w = 0.055 + 0.02 * noise1(i * 0.4, 3); fpos.set([a.x - w, gy(a.x - w, a.z) + 0.006, a.z, a.x + w, gy(a.x + w, a.z) + 0.006, a.z], i * 6); if (i < NS - 1) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);}
  const fgeo = new THREE.BufferGeometry(); fgeo.setAttribute('position', new THREE.BufferAttribute(fpos, 3)); fgeo.setIndex(idx); fgeo.computeVertexNormals();
  const furrow = new THREE.Mesh(fgeo, new THREE.MeshStandardMaterial({color: '#4e3d28', transparent: true, opacity: 0.55, roughness: 1, side: THREE.DoubleSide, depthWrite: false})); furrow.receiveShadow = true; sand.add(furrow);
  const helm = makeHelmet(); sand.add(helm.g);
  const dv = new THREE.Vector3(), P = helm.dome.geometry.attributes.position as THREE.BufferAttribute;
  // silueta borrosa que cae en la niebla
  const sil = new Stick('yanqui', 9, {ppm: 130, box: [-1.7, -0.2, 1.3, 2.05], glow: 0.02}); sil.mesh.material.color.set('#75685a'); sil.mesh.castShadow = false; sil.mesh.material.transparent = true; sil.mesh.material.alphaTest = 0.02; sil.mesh.material.alphaToCoverage = false; sand.add(sil.mesh);
  const smoke = new Puffs(scene, 90, {light: '#ffe6c6', shade: '#6a6460'}), grains = new Puffs(scene, 130, {light: '#f4dcb0', shade: '#8a7458', order: 6});
  // ---- cuarto del anciano ----
  const room = new THREE.Group(); room.position.set(60, 0, 0); scene.add(room);
  const paper = paint(512, 512, (c, w, h) => {c.fillStyle = '#4a3428'; c.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 42) {c.fillStyle = 'rgba(20,10,6,.35)'; c.fillRect(x, 0, 14, h); c.fillStyle = 'rgba(220,170,110,.16)'; for (let y = 10; y < h; y += 46) {c.beginPath(); c.arc(x + 28, y + (x % 84 ? 23 : 0), 6, 0, 7); c.fill();}}});
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), mat('#ffffff', 0.95, {map: paper})); wall.position.set(0, 1.6, -1.5); wall.receiveShadow = true; room.add(wall);
  room.add(box(1.1, 0.05, 0.3, wood('#5a3a24'), [-0.7, 1.22, -1.32]), box(1.1, 0.05, 0.3, wood('#5a3a24'), [-0.7, 1.72, -1.32]));
  for (let i = 0; i < 26; i++) room.add(box(0.05 + rnd(i, 3) * 0.03, 0.24 + rnd(i, 4) * 0.12, 0.2, mat(['#7a3a30', '#2f4a46', '#8a6a34', '#3a3550', '#6a5a48'][i % 5], 0.7), [-1.2 + (i % 13) * 0.078, (i < 13 ? 1.4 : 1.9), -1.32]));
  room.add(box(0.34, 0.44, 0.04, wood('#8a6a3a'), [0.66, 1.78, -1.46]), box(0.27, 0.36, 0.02, mat('#b9ab90', 0.9), [0.66, 1.78, -1.43]));
  room.add(cyl(0.11, 0.2, 0.2, mat('#f0c27a', 0.7, {emissive: '#ff9a40', emissiveIntensity: 1.4, side: THREE.DoubleSide}), [0.72, 1.36, -1.05]), cyl(0.015, 0.015, 0.4, mat('#2a1c12', 0.5, {metalness: 0.6}), [0.72, 1.06, -1.05]));
  const lamp = point(room, [0.7, 1.4, -0.9], '#ffa04c', 3, 6), keyO = point(room, [0.9, 1.85, 0.9], '#ffc690', 1.6, 5), rimO = point(room, [-1, 1.9, -0.6], '#6a86c8', 2, 5);
  const old = new Stick('anciano', 1, {ppm: 1050, box: [-0.55, 0.65, 0.75, 2.05], glow: 0.2}); room.add(old.mesh);
  const ghost = makeHelmet(true); room.add(ghost.g);
  const gdust = new Puffs(scene, 40, {light: '#ffe0b0', shade: '#a08060', order: 7});
  const look: Built['look'] = {exposure: 1, sun: null, shafts: 0, bloom: 0.42, ao: 1, aoRadius: 0.3, dof: 0.9, sat: 0.9, contrast: 1.12, shadows: '#2a455c', highlights: '#ffdcaa', tint: 0.42, vignette: 0.68};
  return {scene, camera, look, update(t) {
    const beach = t < CUT; sand.visible = beach; room.visible = !beach; sl.visible = beach; fg.density = beach ? 0.045 : 0;
    if (beach) {
      sea.update(t);
      // casco: cae girando, rebota dos veces y rueda hasta balancearse
      const a = path(t); let rx: number, rz: number, ry = 0.55, lift = 0;
      if (t < HIT) {const u = (t - 48.35) / (HIT - 48.35); lift = 1.1 * (1 - u * u); rx = -2.6 + u * 2.6; rz = 0.9 - u * 0.5;}
      else {
        const d = t - HIT; lift = d < 0.55 ? 0.22 * Math.sin(Math.PI * d / 0.55) : d < 0.9 ? 0.07 * Math.sin(Math.PI * (d - 0.55) / 0.35) : 0;
        const roll = a.e * Math.PI * 4; const wob = t > 50.3 ? Math.exp(-(t - 50.3) * 1.9) * Math.sin((t - 50.3) * 9.5) : 0;
        rx = roll + 0.28 * ramp(t, 49.9, 50.7) + wob * 0.5; rz = 0.4 * Math.exp(-d * 1.6) * Math.cos(d * 7) + wob * 0.22 + 0.06; ry = 0.55 - a.e * 0.95 + wob * 0.2;
      }
      helm.g.rotation.set(rx, ry, rz, 'YXZ'); helm.g.scale.setScalar(1.12); helm.g.position.set(a.x, 0, a.z); helm.g.updateMatrixWorld(true);
      let min = 1e9; for (let i = 0; i < P.count; i += 2) {dv.fromBufferAttribute(P, i).applyMatrix4(helm.dome.matrixWorld); min = Math.min(min, dv.y);}
      const floor = gy(a.x, a.z); helm.g.position.y = floor - min + lift - 0.006;
      fgeo.setDrawRange(0, Math.floor(a.e * (NS - 1)) * 6);
      // arena levantada: estallido al tocar y estela al rodar
      let q = 0;
      for (const [t0, n, pow] of [[HIT, 55, 1], [HIT + 0.55, 30, 0.6], [HIT + 0.9, 15, 0.35]] as const) {const c = path(t0), d = (t - t0) * 0.75; for (let i = 0; i < n; i++, q++) {const an = rnd(i, q) * 6.283, v = (0.15 + rnd(i, 2) * 0.55) * pow, vy = (0.35 + rnd(i, q + 3) * 0.9) * pow; const y = vy * d - 1.3 * d * d; grains.set(q, {p: [c.x + Math.cos(an) * v * d, Math.max(0.01, y + 0.02), c.z + Math.sin(an) * v * d], s: 0.012 + rnd(i, 7) * 0.022 + (i % 7 === 0 ? d * 0.25 : 0), a: d > 0 && y > -0.02 ? (i % 7 === 0 ? 0.45 * clamp(1 - d) : 0.95) : 0, c: '#d9bd8a', rot: i});}}
      for (let i = 0; i < 30; i++) {const t0 = HIT + 0.95 + i * 0.033, c = path(t0), d = t - t0; grains.set(100 + i, {p: [c.x + (rnd(i, 4) - 0.5) * 0.18 + (rnd(i, 5) - 0.5) * d * 0.2, 0.02 + d * 0.07, c.z + 0.02], s: 0.04 + d * 0.16, a: d > 0 ? 0.55 * Math.exp(-d * 2.6) : 0, c: '#d4b886', rot: i});}
      // ola
      const w = ramp(t, 50.45, 51.3, easeOut), back = ramp(t, 51.35, 52.0);
      water.position.set(0, 0.026 + w * 0.012, -4.9 + w * 3.1 - back * 0.5); water.position.y += Math.sin(t * 3) * 0.002;
      for (let i = 0; i < 30; i++) {const d = t - (50.95 + rnd(i, 1) * 0.3), an = rnd(i, 2) * Math.PI - Math.PI; const y = (0.25 + rnd(i, 3) * 0.4) * d - 1.4 * d * d; grains.set(60 + i, {p: [a.x + Math.cos(an) * (0.14 + d * 0.3), 0.04 + y, a.z + Math.sin(an) * (0.15 + d * 0.15)], s: 0.012 + rnd(i, 4) * 0.02, a: d > 0 && y > -0.04 ? 0.9 : 0, c: '#f4f6f4', rot: i});}
      // silueta
      const fall = ramp(t, 48.5, 50.0, smooth);
      sil.set({...stand(t), hip: [-0.1 * fall, 0.84 - fall * 0.55], lean: -0.15 - fall * 0.2, head: -0.2 * fall, helmet: false, roll: -fall * 1.15, hF: [0.35 * fall + 0.1, 0.8 + fall * 0.55], hB: [-0.3 * fall - 0.1, 0.8 + fall * 0.45], fF: [0.2 + fall * 0.2, 0], fB: [-0.15, 0], mood: 'cerrado'}, t).at(0.55, gy(0.55, -7.2) - 0.05 - fall * 0.05, -7.2, camera);
      sil.mesh.material.opacity = 0.9 - 0.9 * ramp(t, 49.35, 50.3);
      for (let k = 0; k < 40; k++) {const u = (rnd(k, 1) + t * 0.035 * (0.5 + rnd(k, 2))) % 1; smoke.set(k, {p: [-7 + u * 14, 0.15 + rnd(k, 3) * 1.3, -5 - rnd(k, 4) * 7], s: 2 + rnd(k, 5) * 2.5, a: 0.34 * Math.sin(Math.PI * u), rot: k * 2 + t * 0.05, c: '#d0bea4', sy: 0.6});}
      for (let k = 0; k < 10; k++) {const u = (rnd(k, 11) + t * 0.09) % 1; smoke.set(40 + k, {p: [-2 + u * 4, 0.25 + rnd(k, 13) * 0.6, -5.4 - rnd(k, 14)], s: 0.9 + rnd(k, 15), a: 0.3 * Math.sin(Math.PI * u), rot: k + t * 0.1, c: '#e2d2ba'});}
      for (let k = 50; k < 90; k++) smoke.hide(k); for (let i = 0; i < 40; i++) gdust.hide(i);
      const k = ramp(t, 48.4, 51.6, (x) => x), near = ramp(t, 49.0, 51.0);
      camera.fov = 40;
      aim(camera, [lerp(0.28, 0.1, k), lerp(0.43, 0.34, k), lerp(1.6, 1.32, near)], [lerp(-0.08, 0.0, near), lerp(0.14, 0.055, near), lerp(-1.2, -0.05, near)], t, 0.003 + (t > HIT ? Math.exp(-(t - HIT) * 7) * 0.012 : 0), lerp(-0.05, 0.015, k));
      Object.assign(look, {focus: camera.position.distanceTo(helm.g.position), focusRange: 0.22, dof: 0.95, exposure: 0.98, fade: ramp(t, 51.38, CUT), flash: (1 - ramp(t, 48.4, 48.75)) * 2.2, vignette: 0.66, aoRadius: 0.25, bloom: 0.42, sat: 0.9});
    } else {
      for (let i = 0; i < 130; i++) grains.hide(i); for (let i = 0; i < 90; i++) smoke.hide(i);
      const closed = ramp(t, 52.0, 52.2) * (1 - ramp(t, 53.18, 53.3)), shut = t >= 52.05 && t < 53.2, open = t >= 53.2;
      const F = new THREE.Vector3(60, 0, 0), k = ramp(t, CUT, 53.95, (x) => x);
      camera.fov = 32; aim(camera, [60 + lerp(0.28, 0.16, k), 1.58, lerp(2.3, 2.0, k)], [60.085, 1.54, 0], t, 0.004);
      old.rim = {color: '#ffb466', side: 1, k: 0.75};
      const sigh = Math.sin(clamp((t - 52.05) / 1) * Math.PI);
      old.set({...stand(t), hip: [-0.02, 0.8], lean: 0.02 + sigh * 0.025, head: 0.02 + sigh * 0.09 - (open ? 0.03 : 0), turn: 0.22, hF: [0.14, 0.95], hB: [-0.12, 0.95], mood: shut ? 'cerrado' : open ? 'llanto' : 'triste', look: [0.1, shut ? 0 : -0.15],
        front: (c, j) => {if (!open) return; const u = ramp(t, 53.2, 53.9, (x) => x); c.fillStyle = 'rgba(160,215,245,.9)'; for (const s of [-1, 1]) {c.beginPath(); c.ellipse(j.headC[0] + 0.02 + s * 0.068, j.headC[1] - 0.03 - (s < 0 ? u * 0.08 : 0), 0.026, 0.009, 0, 0, 7); c.fill();}}}, t).at(F.x - 60, F.y, F.z);
      old.mesh.rotation.y = Math.atan2(camera.position.x - 60, camera.position.z);
      lamp.intensity = 3 * (1 - closed * 0.75) * (1 + noise1(t * 9, 4) * 0.04); keyO.intensity = 1.5 * (1 - closed * 0.45); rimO.intensity = 2.2;
      // el casco en la oscuridad
      const g = ramp(t, 52.35, 52.9) * (1 - ramp(t, 53.25, 53.7));
      ghost.setOpacity(g * 0.82); ghost.g.position.set(lerp(-0.08, -0.04, g), 1.95 - (t - 52.35) * 0.02, -0.3); ghost.g.scale.setScalar(1.2 + g * 0.15); ghost.g.rotation.set(0.42 + Math.sin(t * 1.3) * 0.08, -0.7 + (t - 52.35) * 0.55, 0.28);
      for (let i = 0; i < 40; i++) {const u = (rnd(i, 1) + t * 0.05) % 1; gdust.set(i, {p: [60 + (rnd(i, 2) - 0.5) * 1.2, 1.0 + u * 1.1, -0.6 + rnd(i, 3) * 1.2], s: 0.006 + rnd(i, 4) * 0.01 + g * 0.006, a: (0.35 + g * 0.5) * Math.sin(Math.PI * u), c: '#ffd9a0', e: 1.5});}
      Object.assign(look, {focus: camera.position.distanceTo(new THREE.Vector3(60, 1.55, 0)), focusRange: 0.3, dof: 0.95, exposure: 0.98 - closed * 0.12, fade: 1 - ramp(t, CUT, CUT + 0.3), flash: 0, vignette: 0.7 + closed * 0.18, aoRadius: 0.3, bloom: 0.45 + g * 0.2, sat: 0.9 - closed * 0.25});
    }
    camera.updateProjectionMatrix();
  }};
};
