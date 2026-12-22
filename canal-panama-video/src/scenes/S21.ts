import * as THREE from 'three';
import {Built, lerp, ramp} from '../engine';
import {cintas, pon} from '../cintas';
import {LOOK_T, Tierra, ll} from '../tierra';
import {S, T, word} from '../timing';
/** Por el canal o rodeando el cabo de Hornos (Nueva York – San Francisco). */
const C1: [number, number][] = [[40.4, -73.7], [34, -73.5], [25, -73], [20, -74], [14, -77.5], [9.4, -79.9], [8.7, -79.5], [6.8, -80.4], [8, -86], [13.5, -96], [18.5, -106], [23.5, -112.5], [31, -118.8], [37.6, -123]];
const C2: [number, number][] = [[40.4, -73.7], [34, -62], [22, -47], [6, -34], [-7, -33], [-18, -36.5], [-32, -47], [-45, -58], [-54.5, -63], [-57, -67.5], [-54, -76], [-42, -78], [-25, -76], [-10, -83], [3, -92], [14, -104], [23, -114], [31, -119.6], [37.6, -123]];
const curva = (c: [number, number][], h: number) => new THREE.CatmullRomCurve3(c.map(([a, b]) => new THREE.Vector3(a, b, 0)), false, 'centripetal').getPoints(260).map((p) => ll(p.x, p.y, h));
export const build = (): Built => {
  const w = new Tierra(), a = cintas([curva(C1, 25)], {w: 11, color: '#7fe3ff', hdr: 1.6}), b = cintas([curva(C2, 25)], {w: 12, color: '#ff7a3d', hdr: 1.7}), bf = cintas([curva(C2, 26)], {w: 7, color: '#fff2e0', hdr: 1.6, flow: true, speed: 0.55, tail: 0.25}); w.scene.add(a, b, bf);
  return {scene: w.scene, camera: w.camera, look: LOOK_T, update: (t) => {const s = S('S21'), z = ramp(t, s.from - 0.3, s.from + 1.1), k = ramp(t, s.from, s.to, (q) => q); w.mira(lerp(4, -7, z), lerp(-79, -80, z), lerp(9000, 24500, z), 0, lerp(3, -2, k), 0, 130); w.u.t.value = t; w.u.sol.value.set(-0.25, 0.9, -0.12).normalize(); pon(a, {hasta: ramp(t, s.from + 0.1, s.from + 0.9)}); const g = ramp(t, word('c3', 'rodear') - 0.1, T('c4').a + 0.5); pon(b, {hasta: g}); pon(bf, {t, a: ramp(g, 0.98, 1)});},
    hud: (h, t) => {const q = ramp(t, S('S21').from + 0.5, S('S21').from + 0.8), n = ramp(t, word('c4', '13') - 0.25, word('c4', 'kilómetros') + 0.1); h.tag(ll(40.4, -73.7, 25), 'Nueva York', {size: 40, w: 700, a: q, dy: -44, dx: 60, dot: true}); h.tag(ll(37.6, -122.4, 25), 'San Francisco', {size: 40, w: 700, a: q, dy: -44, dx: 60, dot: true}); h.tag(ll(9, -79.7, 25), 'Canal', {size: 44, w: 700, a: q, dx: -120, dy: 30, color: '#a9edff'}); h.text(540, 1560, `+${(Math.round(n * 130) * 100).toLocaleString('es-ES', {useGrouping: 'always'} as never).replace(/[.,\s]/g, '.')} km`, {size: 124, a: ramp(t, word('c4', '13') - 0.3, word('c4', '13') - 0.1), color: '#ffb58c'});}};
};
