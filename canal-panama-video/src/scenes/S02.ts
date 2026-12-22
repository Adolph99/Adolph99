import * as THREE from 'three';
import {Built, lerp, ramp, rnd} from '../engine';
import {barco} from '../barco';
import {Agua, LOOK_E, ambiente, arboles, caraAgua, enfoca} from '../esclusas';
import {DIA, V3, baranda, caja, mats} from '../materiales';
import {T, word} from '../timing';
import {av, mix} from './_x';
/** 26 metros a escala real: una columna de agua junto a un edificio de 8 pisos. */
export const build = (): Built => {
  const s = new THREE.Scene(), cam = new THREE.PerspectiveCamera(40, 1, 0.5, 7000), dir = ambiente(s, DIA), m = mats(), A = new Agua(DIA), Z0 = -66, Z1 = 64, X = 13.5, PI = 3.25;
  const suelo = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000).rotateX(-Math.PI / 2), m.hierba.clone()); const ht = m.tex.hierba.clone(); ht.repeat.set(220, 220); ht.needsUpdate = true; (suelo.material as THREE.MeshStandardMaterial).map = ht; (suelo.material as THREE.MeshStandardMaterial).color.set('#b9c79a'); suelo.receiveShadow = true; s.add(suelo); s.add(caja(74, 0.4, 170, m.hormigon, [12, 0.1, -10], 14));
  // edificio
  const ex = 29, ez = -34, an = 24, fo = 22; s.add(caja(an - 1.2, 8 * PI, fo - 1.2, m.vidrio, [ex, 4 * PI, ez])); const vent = m.vidrio.clone(); vent.color.set('#27465c');
  for (let f = 0; f < 8; f++) {const y = f * PI; s.add(caja(an + 0.8, 0.42, fo + 2.4, m.blanco, [ex, y + PI - 0.2, ez], 10)); for (let i = 0; i <= 6; i++) for (const q of [-1, 1]) s.add(caja(0.35, PI, 0.4, m.blanco, [ex + (i - 3) * (an / 6), y + PI / 2, ez + (q * (fo - 0.9)) / 2], 10)); for (let i = 0; i <= 5; i++) for (const q of [-1, 1]) s.add(caja(0.4, PI, 0.35, m.blanco, [ex + (q * (an - 0.9)) / 2, y + PI / 2, ez + (i - 2.5) * (fo / 5)], 10)); if (f) s.add(baranda([[ex - an / 2, y, ez - fo / 2 - 1], [ex + an / 2, y, ez - fo / 2 - 1]], 1.05, m.gris, 1.6, 0.04)); for (let i = 0; i < 6; i++) if (rnd(f * 7 + i, 4) > 0.55) s.add(caja(an / 6 - 0.6, PI - 0.7, 0.1, i % 2 ? m.luz : vent, [ex + (i - 2.5) * (an / 6), y + PI / 2, ez - fo / 2 + 0.5], 10, false));}
  s.add(caja(6, 2.6, 6, m.blanco, [ex + 3, 8 * PI + 1.3, ez + 2])); const Ls: V3[] = []; for (let i = 0; i < 420; i++) {const x = (rnd(i, 1) - 0.5) * 420, z = 70 + rnd(i, 2) * 260; Ls.push([x, 0, z]);} for (let i = 0; i < 30; i++) Ls.push([(i % 2 ? 1 : -1) * (54 + rnd(i, 5) * 50), 0, -50 + rnd(i, 6) * 130]); s.add(arboles(Ls));
  // columna de agua
  const top = A.lamina(2 * X, Z1 - Z0, [0, 0, (Z0 + Z1) / 2], {ola: 0.07, alfa: 0.86}); s.add(top); const fr = caraAgua(A.u, 0.8), la = caraAgua(A.u, 0.66), lb = caraAgua(A.u, 0.66); la.rotation.y = lb.rotation.y = Math.PI / 2; s.add(fr, la, lb); const ALT = 31; for (const x of [-X, X]) for (const z of [Z0, Z1]) s.add(caja(0.5, ALT, 0.5, m.aceroCl, [x, ALT / 2, z])); for (const x of [-X, X]) s.add(caja(0.4, 0.4, Z1 - Z0, m.aceroCl, [x, ALT, (Z0 + Z1) / 2])); for (const z of [Z0, Z1]) s.add(caja(2 * X, 0.4, 0.4, m.aceroCl, [0, ALT, z]));
  const b = barco({nombre: 'GATÚN STAR'}); s.add(b.g); const y0 = 0.3; let y = 0; const f8 = 26;
  return {scene: s, camera: cam, look: {...LOOK_E}, pre: (r) => A.pre(r, s, cam, y), update: (t) => {
    y = lerp(y0, f8, ramp(t, T('h3').a + 0.15, word('h4', 'pisos') + 0.35)); A.u.t.value = t; top.position.y = y; const q = (c: THREE.Mesh, w: number) => {c.scale.set(w, y, 1); (c.material as THREE.ShaderMaterial).uniforms.alto.value = y;}; q(fr, 2 * X); fr.position.set(0, y / 2, Z0); for (const [c, x] of [[la, X], [lb, -X]] as const) {q(c, Z1 - Z0); c.position.set(x, y / 2, (Z0 + Z1) / 2);} b.g.position.set(0, y + Math.sin(t * 1.1) * 0.12, 0); b.g.rotation.z = Math.sin(t * 0.9) * 0.006; for (const c of b.g.children) c.visible = true;
    const k = av('S02', t); cam.position.set(...mix([-46, 9, -178], [-34, 36, -168], k)); cam.fov = 40; cam.lookAt(10, lerp(17, 24, k), -20); enfoca(dir, DIA, [10, 15, -20], 110);},
    hud: (h, t) => {const x = ex - an / 2 - 0.6, z = ez - fo / 2 - 1.3, a = ramp(t, T('h3').a, T('h3').a + 0.3), n = (y / f8) * 26; h.cota([x, 0, z], [x, Math.max(1, y), z], {a, w: 6}); h.text(300, 330, `${Math.round(n)} m`, {size: 150, a}); for (let f = 0; f < 8; f++) h.tag([ex + 1, f * PI + PI / 2, z], String(f + 1), {size: 40, a: ramp(y, f * PI + 1, f * PI + 2.6) * ramp(t, T('h4').a - 0.1, T('h4').a + 0.1)}); h.text(300, 440, '8 pisos', {size: 60, w: 700, a: ramp(t, word('h4', '8'), word('h4', '8') + 0.2)});}};
};
