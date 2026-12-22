// «Estás cruzando un hueco gigante en el mar, al sur de la India. Sí, un hueco. Porque el mar no es plano.»
import * as THREE from 'three';
import {Built, Look, easeOut, lerp, noise1, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {Globo, HUECO, barco, dir, estrellas, rotulo, sobreGlobo, trazo, v3} from '../mar';
export const LOOK_GLOBO: Partial<Look> = {exposure: 1.12, ao: 0, bloom: 0.6, threshold: 0.75, shadows: '#0b2c50', highlights: '#d8fff6', tint: 0.18, sat: 1.12, contrast: 1.07, vignette: 0.4, grain: 0.025};
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 0.5625, 0.01, 200); scene.background = new THREE.Color('#010409'); const look: Partial<Look> = {...LOOK_GLOBO};
  estrellas(scene); const G = new Globo(scene, 640); scene.add(new THREE.HemisphereLight('#cfefff', '#123', 2.2)); const dl = new THREE.DirectionalLight('#fff1d8', 3); scene.add(dl);
  const [ini, fin] = span('S03'), hue = cue('S03', 'hueco'), gig = cue('S03', 'gigante', 0, true), ind = cue('S03', 'india'), si = cue('S03', 'sí'), h2 = cue('S03', 'hueco', 1), por = cue('S03', 'porque'), pl = cue('S03', 'plano');
  const b = barco(), bg = new THREE.Group(); b.g.rotation.x = 0; bg.add(b.g); b.g.rotateX(Math.PI / 2); scene.add(bg);
  const rI = rotulo('INDIA', 0.1, {glow: 1.3}), rM = rotulo('−106 m', 0.15, {color: '#ffffff', glow: 1.25}); scene.add(rI.mesh, rM.mesh);
  const anillo = trazo(Array.from({length: 49}, (_, i) => {const a = (i / 48) * 6.2832; return [Math.cos(a), Math.sin(a), 0];}), 0.012, '#7ffcf0', 1.7, {dash: 46, seg: 200}); scene.add(anillo.mesh);
  return {scene, camera, look, update: (t) => {
    const z = ramp(t, ini, gig + 0.35, easeOut), ex = lerp(0.03, 0.2, ramp(t, hue - 0.1, gig + 0.3)) + 0.05 * ramp(t, h2 - 0.1, h2 + 0.35, easeOut) + 0.05 * ramp(t, por, pl, smooth), gir = ramp(t, por - 0.1, fin + 0.6, smooth);
    const lat = lerp(lerp(-13, -20, z), 6, gir), lon = lerp(lerp(HUECO.lon - 3, HUECO.lon - 12, z), HUECO.lon + 95, gir), d = lerp(lerp(1.75, 4.15, z) - 0.55 * ramp(t, si - 0.3, h2 + 0.3), 5.2, gir);
    camera.position.set(...dir(lat, lon, d)); const at = v3(dir(HUECO.lat, HUECO.lon, 1)).multiplyScalar(lerp(lerp(0.95, 0.42, z) + 0.2 * ramp(t, si - 0.3, h2 + 0.3), 0, gir)); at.y += lerp(-0.02, -0.12, z) * (1 - gir) - 0.17 * gir; at.x += noise1(t * 0.6, 4) * 0.004; camera.up.set(0, 1, 0); camera.lookAt(at);
    const sol = v3(dir(lat + 30, lon - 68)).normalize(); (G.u.sol.value as THREE.Vector3).copy(sol); dl.position.copy(sol).multiplyScalar(5);
    G.set({ex, t, col: ramp(t, ini + 0.2, gig), lin: ramp(t, hue, gig + 0.3), fk: ramp(t, gig, gig + 0.4) * (1 - ramp(t, por, por + 0.4))}, camera);
    const bl = HUECO.lat - 6 + 3.0 * ramp(t, ini, por, (k) => k), bo = HUECO.lon - 7 + 7 * ramp(t, ini, por, (k) => k); sobreGlobo(bg, G.p(bl, bo, 0.004), 0.3); bg.scale.setScalar(lerp(0.028, 0.026, z)); bg.visible = gir < 0.5; b.flota(t, 0.5); b.g.rotation.x = Math.PI / 2;
    const fuera = 1 - ramp(t, por, por + 0.35);
    rI.mesh.position.set(...G.p(24, 79, 0.1)); rI.mesh.quaternion.copy(camera.quaternion); rI.set(ramp(t, ind - 0.15, ind + 0.4), fuera);
    rM.mesh.position.set(...G.p(HUECO.lat - 12, HUECO.lon + 1, 0.12)); rM.mesh.quaternion.copy(camera.quaternion); rM.set(ramp(t, h2 - 0.1, h2 + 0.35), fuera);
    anillo.set(ramp(t, hue, gig + 0.25), fuera * 0.9, t * 0.35); sobreGlobo(anillo.mesh, G.p(HUECO.lat - 1, HUECO.lon, 0)); anillo.mesh.position.setLength(1 + ex * -0.42); anillo.mesh.scale.setScalar(0.31);
  }};
};
