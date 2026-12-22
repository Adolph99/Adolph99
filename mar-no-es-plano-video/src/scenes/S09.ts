// Mapa de papel 2.5D: «¿La razón? Un estudio de 2023 apunta a un océano que nunca vas a conocer, porque ya no existe: el Tetis.»
import * as THREE from 'three';
import {Built, Look, aim, clamp, easeOut, lerp, ramp, rnd, smooth} from '../engine';
import {cue, span} from '../timing';
import {D, Ring} from '../datos';
import {fbm, paint, sun} from '../kit';
import {rotulo} from '../mar';
const X0 = 5, X1 = 155, Y0 = -62, Y1 = 62, K = 14, W = (X1 - X0) * K, H = (Y1 - Y0) * K, U = 0.1; // grados → px, grados → mundo
const AFR: Ring = [[-25, 38], [11, 37.6], [20, 33.5], [34, 33], [36.3, 37], [42, 37], [48.3, 30], [51, 27.5], [57, 26.2], [61, 20], [61, -45], [-25, -45]];
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 0.5625, 0.1, 90); scene.background = new THREE.Color('#06182a'); const look: Partial<Look> = {exposure: 1.1, ao: 0.9, aoRadius: 0.35, bloom: 0.45, threshold: 1, shadows: '#0f3050', highlights: '#ffe4bc', tint: 0.28, sat: 1.08, vignette: 0.55, grain: 0.035};
  scene.add(new THREE.HemisphereLight('#d9efff', '#2a3a48', 1.5)); sun(scene, [-0.55, 0.65, 1], '#ffe8c6', 2.7, 9, [0, 0, 0], 2048);
  const [ini, fin] = span('S09'), est = cue('S09', 'estudio'), an = cue('S09', '2023'), oce = cue('S09', 'océano'), con = cue('S09', 'conocer', 0, true), ya = cue('S09', 'ya'), exi = cue('S09', 'existe', 0, true), tet = cue('S09', 'tetis');
  // mar animado: papel azul con curvas
  const mu = {t: {value: 0}, k: {value: 0}, c: {value: new THREE.Vector2(6.8, 0.6)}, r: {value: new THREE.Vector2(4, 2)}}; const mar = new THREE.Mesh(new THREE.PlaneGeometry(40, 34), new THREE.ShaderMaterial({uniforms: mu, vertexShader: 'varying vec2 p; void main(){p=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 p; uniform float t,k; uniform vec2 c,r; float h(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5);} float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
    void main(){float a=n(p*.55+t*.05)*.6+n(p*1.3-t*.04)*.3+n(p*6.)*.1; vec3 o=mix(vec3(.015,.10,.20),vec3(.03,.26,.38),a); float w=abs(fract(a*7.+t*.06)-.5); o+=vec3(.1,.45,.5)*smoothstep(.06,.0,w)*.16; vec2 e=(p-c)/r; float m=exp(-dot(e,e)*1.1); o+=k*m*vec3(.02,.55,.58)*(.55+.45*sin(a*30.-t*2.)); vec2 g=abs(fract(p/1.5)-.5); o+=vec3(.5,.8,.9)*.035*step(.488,max(g.x,g.y)); gl_FragColor=vec4(o,1.);}`})); mar.position.z = -0.02; scene.add(mar);
  // piezas de papel recortado: varias láminas apiladas dan el grosor
  type Q = CanvasRenderingContext2D; const px = (r: Ring, c: Q) => {c.beginPath(); r.forEach(([x, y], i) => c[i ? 'lineTo' : 'moveTo']((x - X0) * K, (Y1 - y) * K)); c.closePath();};
  const pieza = (dib: (c: Q) => void, col: string, filo: string, piv: [number, number]) => {
    const lam = (borde: boolean) => paint(W, H, (c) => {c.fillStyle = borde ? filo : col; dib(c); if (!borde) {c.globalCompositeOperation = 'source-atop'; for (let i = 0; i < 2600; i++) {const v = fbm(rnd(i, 1) * 9, rnd(i, 2) * 9, 3, 3); c.fillStyle = v > 0.48 ? 'rgba(255,240,205,.05)' : 'rgba(90,55,25,.035)'; c.beginPath(); c.arc(rnd(i, 1) * W, rnd(i, 2) * H, 8 + rnd(i, 3) * 34, 0, 7); c.fill();} c.globalCompositeOperation = 'source-over';}});
    const g = new THREE.Group(), geo = new THREE.PlaneGeometry(W / K * U, H / K * U); geo.translate((X0 + X1) / 2 * U - piv[0] * U, (Y0 + Y1) / 2 * U - piv[1] * U, 0); const tb = lam(true), ta = lam(false);
    for (let i = 0; i < 6; i++) {const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({map: i === 5 ? ta : tb, alphaTest: 0.5, roughness: 0.95})); m.position.z = 0.03 + i * 0.022; m.castShadow = i === 5; m.receiveShadow = true; m.customDepthMaterial = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, map: ta, alphaTest: 0.5}); g.add(m);} scene.add(g);
    return {g, at: (lon: number, lat: number, rot = 0, z = 0) => {g.position.set((lon - 82) * U, (lat - 6) * U, z); g.rotation.z = rot;}};};
  const relle = (c: Q, f: (r: Ring) => boolean) => D.tierra.filter(f).forEach((r) => {px(r, c); c.fill();}); const cen = (r: Ring) => {let x = 0, y = 0; r.forEach((p) => {x += p[0]; y += p[1];}); return [x / r.length, y / r.length];};
  const quita = (c: Q, r: Ring) => {c.globalCompositeOperation = 'destination-out'; px(r, c); c.fill(); c.globalCompositeOperation = 'source-over';};
  const aus = (r: Ring) => cen(r)[1] < -10 && cen(r)[0] > 110;
  const euras = pieza((c) => {relle(c, (r) => !aus(r) && cen(r)[1] > -12 && !(cen(r)[0] > 40 && cen(r)[0] < 55 && cen(r)[1] < 0)); quita(c, AFR); D.india.forEach((r) => {quita(c, r); c.lineWidth = 7; c.globalCompositeOperation = 'destination-out'; c.stroke(); c.globalCompositeOperation = 'source-over';});}, '#d9b27c', '#8d6236', [82, 45]);
  const afr = pieza((c) => {c.save(); px(AFR, c); c.clip(); relle(c, () => true); c.restore();}, '#cf9a62', '#80532c', [25, 5]);
  const ind = pieza((c) => D.india.forEach((r) => {px(r, c); c.fill();}), '#ff7d4f', '#9c3a1d', [79, 21]); const au = pieza((c) => relle(c, aus), '#c9a56e', '#80592f', [134, -25]);
  const rT = rotulo('TETIS', 1.25, {color: '#dcfffb', glow: 1.5}), rI = rotulo('INDIA', 0.36, {color: '#fff8ea', glow: 1.2}), rA = rotulo('ASIA', 0.62, {color: '#4a2c14', glow: 0.7, sombra: 0}), rq = rotulo('?', 2.0, {color: '#c9fffa', glow: 1.4}); scene.add(rT.mesh, rI.mesh, rA.mesh, rq.mesh);
  const tiempo = [120, 90, 60, 30].map((m) => rotulo(`HACE ${m} MILLONES DE AÑOS`, 0.4, {color: '#6b2f12', glow: 0.75, sombra: 0})), hoy = rotulo('HOY', 0.7, {color: '#6b2f12', glow: 0.75, sombra: 0}); [...tiempo, hoy].forEach((r) => scene.add(r.mesh));
  // la hoja del estudio (cita real)
  const hoja = new THREE.Mesh(new THREE.PlaneGeometry(4.0, 5.2, 12, 12), new THREE.MeshStandardMaterial({roughness: 0.9, side: THREE.DoubleSide, map: paint(1000, 1300, (c, w, h) => {c.fillStyle = '#fbf6ea'; c.fillRect(0, 0, w, h); c.fillStyle = '#16324a'; c.fillRect(70, 80, w - 140, 10); c.font = '600 44px JostV'; c.fillText('GEOPHYSICAL RESEARCH LETTERS', 70, 150); c.font = '800 300px JostV'; c.fillStyle = '#e8503a'; c.fillText('2023', 56, 440); c.fillStyle = '#16324a'; c.font = '700 72px JostV'; ['How the Indian Ocean', 'Geoid Low Was Formed'].forEach((l, i) => c.fillText(l, 70, 570 + i * 84)); c.font = '500 48px JostV'; c.fillStyle = '#4c6577'; c.fillText('Debanjan Pal · Attreyee Ghosh', 70, 745); for (let i = 0; i < 11; i++) {c.fillStyle = 'rgba(40,60,80,.22)'; c.fillRect(70, 820 + i * 38, (w - 140) * (i % 5 === 4 ? 0.6 : 0.94 + rnd(i, 2) * 0.06), 14);}})})); hoja.castShadow = true; scene.add(hoja);
  return {scene, camera, look, update: (t) => {
    // u: 0 = hace 120 Ma, 1 = hoy. En «Tetis» se rebobina para volver a verlo
    const u = lerp(ramp(t, oce + 0.35, exi - 0.05, smooth), 0.08, ramp(t, tet - 0.45, tet + 0.05, easeOut)), v = smooth(clamp(u * 1.05));
    ind.at(lerp(64, 79, clamp(u * 1.25)), lerp(-31, 21, Math.pow(v, 0.9)), lerp(0.95, 0, v), 0.04); afr.at(lerp(17, 25, v), lerp(-14, 5, v), lerp(0.12, 0, v)); euras.at(82, lerp(47, 45, v)); au.at(lerp(108, 134, v), lerp(-52, -25, v), lerp(0.5, 0, v));
    mu.t.value = t; const g = 1 - v; mu.k.value = ramp(t, oce - 0.2, oce + 0.3) * clamp(g * 1.5); mu.c.value.set(0.4, lerp(0.7, 0.2, g)); mu.r.value.set(3.6, 0.5 + 2.1 * g);
    const s1 = ramp(t, ini, est + 0.1, easeOut), s2 = ramp(t, an + 0.45, oce + 0.05, smooth); hoja.position.set(lerp(lerp(3, 0, s1), -7.5, s2), lerp(lerp(-9, 1.0, s1), -1, s2), 1.6 + 0.3 * Math.sin(t)); hoja.rotation.set(-0.12, 0.1 * Math.sin(t * 0.8), lerp(lerp(0.6, -0.06, s1), 0.5, s2)); hoja.visible = s2 < 1;
    const z = ramp(t, oce, tet, smooth), zt = ramp(t, tet - 0.3, tet + 0.4, easeOut); aim(camera, [lerp(-0.4, 0.7, z), lerp(-3.4, -4.6, z) + 0.8 * zt, lerp(17.2, 16.0, z) - 1.2 * zt], [0.15, lerp(0.45, 0.3, z), 0], t, 0.015);
    rI.set(ramp(t, oce + 0.4, oce + 0.8)); rI.mesh.position.set(ind.g.position.x, ind.g.position.y + 0.1, 0.45); rI.mesh.rotation.z = 0; rA.set(ramp(t, oce, oce + 0.4)); rA.mesh.position.set(1.5, 3.3, 0.3);
    rq.set(ramp(t, oce - 0.05, oce + 0.3), 1 - ramp(t, con - 0.25, con + 0.15)); rq.mesh.position.set(0.3, 0.35, 0.5); rT.set(ramp(t, tet - 0.1, tet + 0.35)); rT.mesh.position.set(0.2, 0.5, 0.6); rT.mesh.scale.setScalar(1 + 0.06 * ramp(t, tet, fin));
    const on = ramp(t, oce + 0.1, oce + 0.4), id = u > 0.97 ? 4 : Math.min(3, Math.floor(u * 4.0)), rew = t > tet - 0.5; [...tiempo, hoy].forEach((r, i) => {r.set(1, i === (rew ? 0 : id) ? on * (rew ? 0.0 : 1) : 0); r.mesh.position.set(0.15, 4.62, 0.5);}); void ya;
  }};
};
