// 117.5–123.4 · «Ahora dime: si esa carta te llegara a ti, ¿la responderías?»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, box, cyl, grimeTex, mat, normalTex, paint, point, room, spot, wood} from '../kit';
import {Pose, Stick, mix, stand, walk} from '../stick';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42, 0.5625, 0.05, 40);
  room(scene, '#9a84a0', '#4a2e1c', 0.46);
  const G = (...m: THREE.Object3D[]) => {const g = new THREE.Group(); g.add(...m); return g;};
  const flat = (w: number, h: number, m: THREE.Material, p: [number, number, number], r: [number, number, number] = [0, 0, 0]) => {const x = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); x.position.set(...p); x.rotation.set(...r); x.receiveShadow = true; scene.add(x); return x;};
  // ---- vestíbulo ----
  const paper = paint(512, 512, (c) => {c.fillStyle = '#4a5a52'; c.fillRect(0, 0, 512, 512); for (let x = 0; x < 512; x += 64) {c.fillStyle = '#415048'; c.fillRect(x, 0, 26, 512); c.fillStyle = '#8a8a5c'; c.fillRect(x + 30, 0, 3, 512); for (let y = 0; y < 512; y += 64) {c.beginPath(); c.ellipse(x + 47, y + (x % 128 ? 32 : 0), 5, 10, 0, 0, 7); c.fill();}}});
  paper.wrapS = paper.wrapT = THREE.RepeatWrapping; paper.repeat.set(1.4, 2);
  const wm = mat('#ffffff', 0.95, {map: paper, normalMap: normalTex('cemento', 2, 1)});
  for (const s of [-1, 1]) {flat(1.2, 3.2, wm, [s * 1.17, 1.6, -0.02]); flat(4, 3.2, wm, [s * 1.45, 1.6, 2], [0, -s * Math.PI / 2, 0]);}
  flat(1.3, 0.8, wm, [0, 2.9, -0.02]);
  const dark = wood('#4a2a18', 1), mid = wood('#7a4a28'), brass = mat('#d4a44c', 0.28, {metalness: 0.85});
  for (const s of [-1, 1]) {scene.add(box(1.2, 0.07, 0.05, dark, [s * 1.17, 0.95, 0.01]), box(1.2, 0.14, 0.05, dark, [s * 1.17, 0.07, 0.01])); for (const x of [0.78, 1.18]) scene.add(box(0.3, 0.68, 0.02, dark, [s * x, 0.52, 0]));}
  const planks = paint(512, 512, (c) => {for (let i = 0; i < 8; i++) {c.fillStyle = `rgb(${96 + rnd(i) * 40},${62 + rnd(i) * 26},${38 + rnd(i) * 14})`; c.fillRect(i * 64, 0, 64, 512); c.fillStyle = 'rgba(30,16,8,.8)'; c.fillRect(i * 64, 0, 3, 512); c.fillRect(i * 64, rnd(i, 3) * 500, 64, 3);}});
  planks.wrapS = planks.wrapT = THREE.RepeatWrapping; planks.repeat.set(2, 3);
  flat(3, 5, mat('#ffffff', 0.45, {map: planks}), [0, 0, 2.4], [-Math.PI / 2, 0, 0]);
  // felpudo de coco
  const coco = paint(768, 512, (c) => {c.fillStyle = '#8a6232'; c.fillRect(0, 0, 768, 512); for (let i = 0; i < 9000; i++) {c.strokeStyle = rnd(i) > 0.5 ? 'rgba(220,180,110,.45)' : 'rgba(60,36,14,.5)'; c.lineWidth = 2; const x = rnd(i, 1) * 768, y = rnd(i, 2) * 512; c.beginPath(); c.moveTo(x, y); c.lineTo(x + rnd(i, 3) * 10 - 5, y + rnd(i, 4) * 10 - 5); c.stroke();} c.strokeStyle = '#3f2a12'; c.lineWidth = 26; c.strokeRect(30, 30, 708, 452); c.lineWidth = 6; c.strokeRect(64, 64, 640, 384);});
  scene.add(box(0.92, 0.025, 0.66, mat('#5a3c1a', 1), [0, 0.012, 0.86])); flat(0.92, 0.66, mat('#ffffff', 1, {map: coco, normalMap: normalTex('tela', 4, 5)}), [0, 0.026, 0.86], [-Math.PI / 2, 0, 0]);
  // ---- la puerta ----
  const door = wood('#7a3f22', 1); door.roughness = 0.5;
  scene.add(box(0.18, 2.3, 0.07, door, [-0.43, 1.15, 0]), box(0.18, 2.3, 0.07, door, [0.43, 1.15, 0]), box(0.7, 1.12, 0.06, door, [0, 0.56, -0.005]), box(0.7, 0.2, 0.07, door, [0, 2.2, 0]), box(0.29, 0.5, 0.02, dark, [-0.17, 0.42, 0.035]), box(0.29, 0.5, 0.02, dark, [0.17, 0.42, 0.035]));
  for (const x of [-0.58, 0.58]) scene.add(box(0.11, 2.42, 0.12, dark, [x, 1.21, 0.02])); scene.add(box(1.28, 0.12, 0.14, dark, [0, 2.38, 0.02]));
  scene.add(box(0.012, 1.0, 0.03, dark, [0, 1.62, 0.02]), box(0.68, 0.012, 0.03, dark, [0, 1.62, 0.02]), box(0.72, 0.04, 0.06, mid, [0, 1.12, 0.03]));
  scene.add(cyl(0.03, 0.03, 0.04, brass, [0.4, 1.0, 0.06], [Math.PI / 2, 0, 0]), box(0.11, 0.022, 0.022, brass, [0.36, 1.0, 0.09]), box(0.34, 0.13, 0.012, brass, [0, 0.93, 0.038]), box(0.27, 0.045, 0.006, mat('#140c06', 1), [0, 0.93, 0.045]));
  const lid = G(box(0.28, 0.052, 0.008, brass, [0, -0.026, 0])); lid.position.set(0, 0.956, 0.054); scene.add(lid);
  // cristal esmerilado: el amanecer y la silueta de Heinrich al otro lado
  const h = new Stick('abrigo', 1, {ppm: 320, box: [-0.75, -0.08, 0.95, 1.95]});
  const BOX = new THREE.Vector4(-0.75, -0.08, 1.7, 2.03);
  const gm = new THREE.ShaderMaterial({uniforms: {t: {value: h.mesh.material.map}, box: {value: BOX}, hx: {value: 0}, time: {value: 0}, near: {value: 0}}, vertexShader: 'varying vec3 w; varying vec2 v; void main(){v=uv; vec4 p=modelMatrix*vec4(position,1.); w=p.xyz; gl_Position=projectionMatrix*viewMatrix*p;}', fragmentShader: `uniform sampler2D t; uniform vec4 box; uniform float hx,time,near; varying vec3 w; varying vec2 v; float h(vec2 p){return fract(sin(dot(p,vec2(12.99,78.23)))*43758.5);} float n(vec2 p){vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);} void main(){
    vec2 g=vec2(n(w.xy*90.),n(w.xy*90.+7.))-.5; float y=w.y;
    vec3 sky=mix(vec3(2.1,.95,.36),vec3(.55,.42,.62),smoothstep(1.2,2.15,y)); sky+=vec3(2.4,1.5,.6)*exp(-dot(w.xy-vec2(.14,1.55),w.xy-vec2(.14,1.55))*16.);
    float a=0.; vec3 col=vec3(0.); vec2 base=(vec2(w.x-hx,y)-box.xy+g*.006)/box.zw; float rad=mix(.022,.011,near);
    for(int i=0;i<20;i++){float k=(float(i)+.5)/20.; float an=float(i)*2.3999; vec2 q=base+vec2(cos(an),sin(an))*sqrt(k)*rad/box.zw; if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){vec4 c=texture2D(t,q); a+=c.a; col+=c.rgb*c.a;}}
    col/=max(a,.001); a/=20.; float red=smoothstep(.12,.3,col.r-col.g);
    vec3 fig=col*mix(.14,.2,near)*vec3(1.,.82,.8)+vec3(.05,.015,.01)+red*vec3(.5,.02,.0);
    vec3 c=mix(sky,fig,a*.96); float ridge=.93+.14*n(vec2(w.x*55.,w.y*7.)); c*=ridge; c+=(n(w.xy*260.)-.5)*.07; gl_FragColor=vec4(c,1.);}`});
  const pane = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 1.0), gm); pane.position.set(0, 1.62, 0); scene.add(pane);
  // perchero con abrigo y sombrero, paragüero, mesita con lámpara, cuadros
  scene.add(cyl(0.022, 0.026, 1.75, dark, [-0.73, 0.9, 0.22]), cyl(0.17, 0.2, 0.04, dark, [-0.73, 0.03, 0.22]));
  for (let i = 0; i < 4; i++) scene.add(cyl(0.012, 0.012, 0.2, brass, [-0.73 + Math.cos(i * 1.57) * 0.08, 1.74, 0.22 + Math.sin(i * 1.57) * 0.08], [Math.sin(i * 1.57) * 0.9, 0, -Math.cos(i * 1.57) * 0.9], 8));
  const cloth = mat('#4a3a5a', 0.95, {normalMap: normalTex('tela', 4, 4)}); scene.add(cyl(0.07, 0.2, 0.85, cloth, [-0.68, 1.2, 0.27], [0, 0, 0.06], 12), cyl(0.13, 0.13, 0.015, mat('#2a1c14', 0.8), [-0.76, 1.8, 0.22]), cyl(0.07, 0.08, 0.1, mat('#2a1c14', 0.8), [-0.76, 1.85, 0.22]));
  scene.add(cyl(0.09, 0.075, 0.45, brass, [-0.55, 0.23, 0.42], [0, 0, 0], 20), cyl(0.012, 0.012, 0.6, mat('#8b1f24', 0.5), [-0.56, 0.6, 0.42], [0, 0, 0.12]), cyl(0.012, 0.012, 0.56, mat('#1f3a5a', 0.5), [-0.52, 0.58, 0.41], [0, 0, -0.14]));
  scene.add(box(0.46, 0.04, 0.34, mid, [0.75, 0.74, 0.25])); for (const x of [0.55, 0.95]) for (const z of [0.11, 0.39]) scene.add(cyl(0.018, 0.012, 0.72, dark, [x, 0.36, z]));
  scene.add(cyl(0.06, 0.08, 0.02, brass, [0.66, 0.77, 0.22]), cyl(0.012, 0.012, 0.24, brass, [0.66, 0.89, 0.22]), cyl(0.07, 0.13, 0.14, mat('#e8c890', 0.8, {emissive: '#ffb050', emissiveIntensity: 1.1, side: THREE.DoubleSide}), [0.66, 1.06, 0.22]), cyl(0.04, 0.03, 0.14, mat('#38646a', 0.3), [0.86, 0.83, 0.3]));
  for (let i = 0; i < 9; i++) scene.add(new THREE.Mesh(new THREE.IcosahedronGeometry(0.025, 0), mat(i % 2 ? '#e8486a' : '#ffcf3a', 0.6)).translateX(0.86 + (rnd(i) - 0.5) * 0.12).translateY(0.95 + rnd(i, 2) * 0.1).translateZ(0.3 + (rnd(i, 3) - 0.5) * 0.08));
  const pic = (seed: number) => paint(128, 160, (c) => {c.fillStyle = '#e6d5ae'; c.fillRect(0, 0, 128, 160); c.fillStyle = seed % 2 ? '#7a8a5a' : '#8aa0b0'; c.fillRect(0, 90, 128, 70); c.fillStyle = '#2b1f10'; for (const x of seed % 2 ? [45, 85] : [64]) {c.beginPath(); c.arc(x, 62, 16, 0, 7); c.fill(); c.fillRect(x - 12, 80, 24, 50);}});
  [[0.74, 1.62, 1], [0.8, 1.3, 0.7], [0.74, 2.02, 0.75], [-0.74, 2.12, 0.8]].forEach(([x, y, s], i) => {scene.add(box(0.22 * s, 0.27 * s, 0.025, brass, [x, y, 0])); flat(0.18 * s, 0.23 * s, mat('#ffffff', 0.7, {map: pic(i)}), [x, y, 0.015]);});
  point(scene, [0.6, 1.15, 0.45], '#ffb860', 0.9, 3);
  const dawn = spot(scene, [0.15, 1.95, 0.1], [0, 0, 1.15], '#ffc27a', 7, 0.75, 0.8); dawn.shadow.camera.near = 0.15;
  const fill = point(scene, [-0.6, 1.5, 2.0], '#a8b4ff', 0.9, 5);
  // ---- la carta ----
  const EW = 0.32, EH = 0.215;
  const front = paint(640, 430, (c) => {c.fillStyle = '#f1e3bd'; c.fillRect(0, 0, 640, 430); for (let i = 0; i < 1500; i++) {c.fillStyle = `rgba(130,90,40,${rnd(i) * 0.1})`; c.fillRect(rnd(i, 1) * 640, rnd(i, 2) * 430, 3, 2);} c.strokeStyle = 'rgba(140,105,55,.6)'; c.lineWidth = 3; c.beginPath(); c.moveTo(0, 430); c.lineTo(250, 230); c.moveTo(640, 430); c.lineTo(390, 230); c.stroke(); c.strokeRect(5, 5, 630, 420); c.fillStyle = '#26305c'; c.textAlign = 'center'; c.font = '700 118px CaveatV'; c.fillText('Para ti', 320, 382);});
  const flapT = paint(640, 260, (c) => {c.beginPath(); c.moveTo(2, 2); c.lineTo(638, 2); c.lineTo(348, 232); c.quadraticCurveTo(320, 252, 292, 232); c.closePath(); c.fillStyle = '#e8d6a8'; c.fill(); c.strokeStyle = '#8a6a38'; c.lineWidth = 5; c.stroke(); c.fillStyle = '#a5221a'; c.beginPath(); for (let i = 0; i <= 24; i++) {const a = (i / 24) * 6.283, r = 50 + Math.sin(i * 2.7) * 5; c.lineTo(320 + Math.cos(a) * r, 188 + Math.sin(a) * r);} c.fill(); c.strokeStyle = '#d8604a'; c.lineWidth = 6; c.beginPath(); c.arc(320, 188, 32, 0, 7); c.stroke(); c.fillStyle = '#e88a70'; c.beginPath(); c.moveTo(320, 208); c.bezierCurveTo(286, 184, 302, 160, 320, 178); c.bezierCurveTo(338, 160, 354, 184, 320, 208); c.fill();});
  const inside = paint(640, 260, (c) => {c.beginPath(); c.moveTo(0, 0); c.lineTo(640, 0); c.lineTo(320, 250); c.closePath(); const g = c.createRadialGradient(320, 40, 10, 320, 40, 320); g.addColorStop(0, '#fffbe6'); g.addColorStop(0.5, '#ffd060'); g.addColorStop(1, '#c87a18'); c.fillStyle = g; c.fill();});
  const env = new THREE.Group(); scene.add(env);
  const paperM = (t: THREE.Texture, e: number) => new THREE.MeshStandardMaterial({map: t, roughness: 0.85, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: e, alphaTest: 0.4, side: THREE.DoubleSide});
  const body = new THREE.Mesh(new THREE.PlaneGeometry(EW, EH), paperM(front, 0.08)); body.rotation.x = -Math.PI / 2; body.castShadow = body.receiveShadow = true; env.add(body);
  const FH = EW * (260 / 640), glowM = new THREE.MeshBasicMaterial({map: inside, transparent: true, alphaTest: 0.3, depthWrite: false});
  const gi = new THREE.Mesh(new THREE.PlaneGeometry(EW * 0.96, FH * 0.95), glowM); gi.rotation.x = -Math.PI / 2; gi.position.set(0, 0.0015, -EH / 2 + FH / 2); env.add(gi);
  const fg = new THREE.PlaneGeometry(EW, FH); fg.rotateX(-Math.PI / 2); fg.translate(0, 0, FH / 2);
  const flap = new THREE.Mesh(fg, paperM(flapT, 0.1)); flap.position.set(0, 0.003, -EH / 2); flap.castShadow = true; env.add(flap);
  const gold = point(scene, [0, 0.2, 0.92], '#ffc24a', 0, 1.8);
  const gt = paint(128, 128, (c) => {const g = c.createRadialGradient(64, 64, 2, 64, 64, 62); g.addColorStop(0, 'rgba(255,245,210,1)'); g.addColorStop(0.35, 'rgba(255,190,70,.4)'); g.addColorStop(1, 'rgba(255,160,30,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128);});
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({map: gt, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true})); scene.add(halo);
  const beamT = paint(128, 256, (c) => {const d = c.createImageData(128, 256); for (let y = 0; y < 256; y++) for (let x = 0; x < 128; x++) {const k = Math.pow(Math.sin((Math.PI * x) / 127), 2) * Math.pow(y / 255, 1.6), i = (y * 128 + x) * 4; d.data[i] = d.data[i + 1] = d.data[i + 2] = 255 * k; d.data[i + 3] = 255;} c.putImageData(d, 0, 0);});
  const beams = [-0.085, -0.035, 0.02, 0.07, 0.11].map((x, i) => {const g = new THREE.PlaneGeometry(0.075, 0.55); g.translate(0, 0.275, 0); const m = new THREE.MeshBasicMaterial({map: beamT, color: '#ffce6a', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0, side: THREE.DoubleSide}); const p = new THREE.Mesh(g, m); p.position.set(x * 0.8, 0.035, 0); p.rotation.set(-0.5, 0, -x * 4); scene.add(p); return {p, m, i};});
  const motes = new Puffs(scene, 150, {add: true, order: 9}), air = new Puffs(scene, 50, {add: true});

  const look = {exposure: 1, sun: new THREE.Vector3(0.14, 1.55, -0.3), shafts: 0.4, shaftColor: '#ffc27a', bloom: 0.45, threshold: 1.05, ao: 1, aoRadius: 0.25, focus: 2.8, focusRange: 0.6, dof: 0.6, sat: 1, contrast: 1.1, shadows: '#2a2a5a', highlights: '#ffd6a0', tint: 0.4, vignette: 0.65, flash: 0, fade: 0};
  const LAND = new THREE.Vector3(0.005, 0.042, 0.94);
  return {scene, camera, look, update(t) {
    // la silueta: llega, se inclina, empuja la carta, se incorpora y espera
    const x = lerp(-0.34, -0.05, ramp(t, 117.3, 117.85, easeOut)), bend = ramp(t, 117.85, 118.2) - ramp(t, 118.85, 119.4);
    const base: Pose = t < 117.85 ? {...walk(x + 0.5, t), turn: 0.3, mood: 'neutral', hF: [0.2, 1.0]} : {...stand(t, 1), turn: 0.15, mood: t > 119.3 ? 'sonrisa' : 'neutral', hF: [0.16, 0.92], hB: [-0.16, 0.82], head: Math.sin(t * 0.9) * 0.05};
    const down: Pose = {...stand(t, 1), hip: [0, 0.57], lean: 0.1, head: 0.12, turn: 0.1, hF: [0.12, 0.66], hB: [-0.2, 0.7], mood: 'neutral', fF: [0.16, 0], fB: [-0.14, 0]};
    h.set(mix(base, down, clamp(bend)), t);
    gm.uniforms.hx.value = x; gm.uniforms.time.value = t; gm.uniforms.near.value = ramp(t, 117.9, 118.2) - ramp(t, 119.0, 119.6);
    // la carta sale por la ranura, gira y cae en el felpudo
    const out = ramp(t, 118.2, 118.42, (v) => v), fall = ramp(t, 118.42, 118.95, (v) => v), settle = t > 118.95 ? Math.exp(-(t - 118.95) * 11) * Math.sin((t - 118.95) * 34) : 0;
    env.visible = t > 118.2;
    lid.rotation.x = -(ramp(t, 118.16, 118.3) - ramp(t, 118.55, 118.75)) * 0.9 - (t > 118.75 ? Math.exp(-(t - 118.75) * 7) * Math.abs(Math.sin((t - 118.75) * 22)) * 0.3 : 0);
    if (fall <= 0) {env.position.set(0, 0.935, lerp(-0.12, 0.17, out)); env.rotation.set(0.06 + out * 0.15, 0, 0); env.scale.setScalar(0.82);}
    else {const air2 = Math.sin(Math.PI * fall); env.position.set(Math.sin(fall * 7) * 0.09 * (1 - fall) + LAND.x, lerp(0.935, LAND.y, fall * fall) + air2 * 0.14 + Math.abs(settle) * 0.035, lerp(0.17, LAND.z, fall)); env.rotation.set(lerp(0.21, 0, fall) + air2 * 0.85 + settle * 0.12, (1 - easeOut(fall)) * Math.PI * 2 + 0.07, Math.sin(fall * 11) * 0.3 * (1 - fall), 'YXZ'); env.scale.setScalar(lerp(0.82, 1, fall));}
    const open = ramp(t, 120.68, 121.35), glow = ramp(t, 120.75, 121.6, easeOut);
    flap.rotation.x = -open * 2.55; gi.visible = open > 0.02; glowM.color.setScalar(0.9 + glow * 0.55);
    gold.intensity = glow * (0.12 + noise1(t * 8, 4) * 0.05); gold.position.set(0, 0.14, LAND.z - 0.06);
    halo.position.set(LAND.x, 0.1, LAND.z - 0.07); halo.scale.set(0.26 + glow * 0.36, 0.2 + glow * 0.26, 1); halo.material.opacity = glow * 0.14;
    for (const b of beams) {b.p.position.z = LAND.z - 0.045; b.m.opacity = glow * (0.11 + 0.05 * Math.sin(t * 3 + b.i * 2)); b.p.scale.y = 0.3 + glow * 0.7;}
    for (let i = 0; i < 150; i++) {const born = 120.8 + rnd(i, 61) * 1.5, u = (t - born) * (0.35 + rnd(i, 62) * 0.4); if (u <= 0) {motes.hide(i); continue;} const v = u % 1; motes.set(i, {p: [LAND.x + (rnd(i, 63) - 0.5) * (0.2 + v * 0.5) + Math.sin(t * 2 + i) * 0.015, 0.05 + v * 0.55, LAND.z - 0.05 + (rnd(i, 64) - 0.5) * (0.06 + v * 0.3)], s: 0.004 + rnd(i, 65) * 0.01, a: glow * Math.sin(Math.PI * v), c: '#ffd470', e: 2.5});}
    for (let i = 0; i < 50; i++) air.set(i, {p: [(rnd(i, 91) - 0.5) * 1.6 + noise1(t * 0.3, i) * 0.1, (rnd(i, 92) * 2 + t * 0.03) % 2, 0.2 + rnd(i, 93) * 1.6], s: 0.004 + rnd(i, 94) * 0.008, a: 0.25 + 0.3 * Math.abs(noise1(t * 0.9, i)), c: '#ffdca0', e: 2});
    // cámara: la puerta → baja con la carta → sobre ella
    const tilt = ramp(t, 118.3, 119.15), push = ramp(t, 119.4, 123.4, (v) => v), dz = ramp(t, 117.5, 118.4, (v) => v);
    camera.fov = 42;
    aim(camera, [lerp(0.04, 0.0, tilt), lerp(1.32, lerp(0.94, 0.8, push), tilt), lerp(lerp(3.4, 2.85, dz), lerp(1.62, 1.5, push), tilt)], [0, lerp(1.22, 0.02, tilt), lerp(0, lerp(0.99, 0.975, push), tilt)], t, 0.004 * (1 - tilt * 0.7));
    look.focus = camera.position.distanceTo(tilt < 0.5 ? new THREE.Vector3(0, 1.3, 0) : env.position); look.focusRange = lerp(0.7, 0.16, tilt); look.dof = 0.7; look.aoRadius = lerp(0.3, 0.1, tilt);
    look.shafts = lerp(0.45, glow * 0.25, tilt); look.sun.set(0.14 * (1 - tilt), lerp(1.55, 0.08, tilt), lerp(-0.3, LAND.z - 0.06, tilt));
    dawn.intensity = lerp(7, 3.2, tilt) * (1 - glow * 0.3); fill.intensity = 0.9 - tilt * 0.4; look.exposure = lerp(1.05, 0.95, tilt) - glow * 0.1; look.bloom = 0.45 - glow * 0.12;
    look.fade = ramp(t, 122.3, 123.35);
  }};
};
