// «¿La razón? Un estudio de 2023 apunta a un océano que nunca vas a conocer, porque ya no existe: el Tetis.»
// Mapa de satélite con los continentes en movimiento: India viaja al norte y cierra el océano.
import * as THREE from 'three';
import {Built, clamp, easeOut, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {D, REG, Ring} from '../datos';
import {paint} from '../kit';
import {FONDO, LOOK_MAPA, tiza, vista} from '../mapa';
const [X0, X1, Y0, Y1] = REG.placas, W = 3520, K = W / (X1 - X0), H = Math.round((Y1 - Y0) * K), CX = 76, CY = 6;
const AFR: Ring = [[-25, 38], [11, 37.6], [20, 33.5], [34, 33], [36.3, 37], [42, 37], [48.3, 30], [51, 27.5], [57, 26.2], [61, 20], [61, -45], [-25, -45]];
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 0.5625, 0.1, 900); scene.background = new THREE.Color(FONDO);
  const [ini, fin] = span('S09'), est = cue('S09', 'estudio'), an = cue('S09', '2023'), oce = cue('S09', 'océano'), con = cue('S09', 'conocer', 0, true), exi = cue('S09', 'existe', 0, true), tet = cue('S09', 'tetis');
  const mu = {t: {value: 0}, k: {value: 0}, c: {value: new THREE.Vector2(6, 12)}, r: {value: new THREE.Vector2(30, 14)}, fl: {value: D.map.libre_f}}; const mar = new THREE.Mesh(new THREE.PlaneGeometry(420, 360), new THREE.ShaderMaterial({uniforms: mu, vertexShader: 'varying vec2 p; void main(){p=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 p; uniform float t,k; uniform vec2 c,r; uniform sampler2D fl; float hh(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5);} float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y);}
    void main(){float a=n(p*.05)*.5+n(p*.12)*.3+n(p*.31)*.2; vec3 o=mix(vec3(.003,.012,.045),vec3(.010,.045,.125),a); vec3 F=texture2D(fl,(p+vec2(54.,54.))/114.).rgb; float ph=(F.g*2.-1.)*cos(t*2.4)+(F.b*2.-1.)*sin(t*2.4); float s=F.r*F.r*(.35+.65*smoothstep(-.4,1.,ph)); vec2 e=(p-c)/r; float m=k*exp(-dot(e,e)*.9); o+=s*mix(vec3(.06,.26,.46)*.9,vec3(.30,1.0,1.25)*1.25,m); o+=m*vec3(.004,.05,.11); vec2 g=abs(fract(p/10.-.5)-.5)/fwidth(p/10.); o+=vec3(.12,.4,.46)*.14*(1.-smoothstep(.2,1.1,min(g.x,g.y))); gl_FragColor=vec4(o,1.);}`})); mar.rotation.x = -Math.PI / 2; mar.position.y = -0.4; scene.add(mar);
  type Q = CanvasRenderingContext2D; const px = (r: Ring, c: Q) => {c.beginPath(); r.forEach(([x, y], i) => c[i ? 'lineTo' : 'moveTo']((x - X0) * K, (Y1 - y) * K)); c.closePath();};
  const pieza = (dib: (c: Q, trazo: boolean) => void, piv: [number, number], brillo = 1) => {
    const mask = paint(W, H, (c) => {c.fillStyle = '#fff'; dib(c, false);}).image as HTMLCanvasElement; const tx = paint(W, H, (c) => {c.drawImage(mask, 0, 0); c.globalCompositeOperation = 'source-in'; c.drawImage(D.img.placas, 0, 0, W, H); c.globalCompositeOperation = 'destination-over'; c.shadowColor = 'rgba(60,200,215,.7)'; c.shadowBlur = 14; c.drawImage(mask, 0, 0); c.globalCompositeOperation = 'source-over';});
    const g = new THREE.Group(), geo = new THREE.PlaneGeometry(X1 - X0, Y1 - Y0); geo.translate((X0 + X1) / 2 - piv[0], (Y0 + Y1) / 2 - piv[1], 0); const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({map: tx, transparent: true, depthWrite: false, color: new THREE.Color(0.8 * brillo, 0.8 * brillo, 0.8 * brillo)})); g.add(m); const e = new THREE.Group(); e.rotation.x = -Math.PI / 2; e.add(g); scene.add(e); return {g, m, at: (lon: number, lat: number, rot = 0) => {g.position.set(lon - CX, lat - CY, 0); g.rotation.z = rot;}};};
  const cen = (r: Ring) => {let x = 0, y = 0; r.forEach((p) => {x += p[0]; y += p[1];}); return [x / r.length, y / r.length];}, aus = (r: Ring) => cen(r)[1] < -10 && cen(r)[0] > 110, relle = (c: Q, f: (r: Ring) => boolean) => D.tierra.filter(f).forEach((r) => {px(r, c); c.fill();});
  const quita = (c: Q, r: Ring, b = 0) => {c.globalCompositeOperation = 'destination-out'; px(r, c); c.fill(); if (b) {c.lineWidth = b; c.stroke();} c.globalCompositeOperation = 'source-over';};
  const eur = pieza((c) => {relle(c, (r) => !aus(r) && cen(r)[1] > -12 && !(cen(r)[0] > 40 && cen(r)[0] < 55 && cen(r)[1] < 0)); quita(c, AFR); D.india.forEach((r) => quita(c, r, 10));}, [82, 45]), afr = pieza((c) => {c.save(); px(AFR, c); c.clip(); relle(c, () => true); c.restore();}, [25, 5]), au = pieza((c) => relle(c, aus), [134, -25]), ind = pieza((c) => D.india.forEach((r) => {px(r, c); c.fill();}), [79, 21], 1.35);
  [eur, afr, au, ind].forEach((p, i) => (p.m.renderOrder = 2 + i));
  const rT = tiza(scene, 'TETIS', 14, '#d9fffb'), rI = tiza(scene, 'INDIA', 4.4), anos = [120, 90, 60, 30].map((m) => tiza(scene, `HACE ${m} MILLONES\nDE AÑOS`, 4.7, '#ffe3a0')), hoy = tiza(scene, 'HOY', 8, '#ffe3a0');
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const u = lerp(ramp(t, con - 0.25, exi - 0.05, smooth), 0.06, ramp(t, tet - 0.5, tet + 0.05, easeOut)), v = smooth(clamp(u * 1.05)); ind.at(lerp(63, 79, clamp(u * 1.25)), lerp(-30, 21, Math.pow(v, 0.9)), lerp(0.95, 0, v)); afr.at(lerp(17, 25, v), lerp(-14, 5, v), lerp(0.12, 0, v)); eur.at(82, lerp(47, 45, v)); au.at(lerp(108, 134, v), lerp(-52, -25, v), lerp(0.5, 0, v));
    const g = 1 - v; mu.t.value = t; mu.k.value = ramp(t, oce - 0.2, oce + 0.3) * clamp(g * 1.5); mu.c.value.set(2, lerp(9, 8, g)); mu.r.value.set(40, 5 + 19 * g); const z = ramp(t, ini, fin, smooth), zt = ramp(t, tet - 0.3, tet + 0.4, easeOut); vista(camera, [lerp(1, 4, z), 0, lerp(-2, -6, z)], lerp(190, 168, z) - 14 * zt, lerp(6, 24, z), lerp(-5, 4, z), t, {sube: 0.035});
    rT.set([4, 0.5, -2.5], ramp(t, tet - 0.1, tet + 0.35), 1, {s: 1 + 0.05 * ramp(t, tet, fin)}); rI.set([ind.g.position.x - 0.5, 0.5, -ind.g.position.y - 0.5], ramp(t, con - 0.5, con - 0.1), 1);
    const id = u > 0.97 ? 4 : Math.min(3, Math.floor(u * 4)), on = ramp(t, con - 0.45, con - 0.15) * (1 - ramp(t, tet - 0.5, tet - 0.35)); [...anos, hoy].forEach((r, i) => r.set([2, 0.5, -48], 1, i === id ? on : 0));
  }};
};
