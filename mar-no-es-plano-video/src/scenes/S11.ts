// «Y ya sé lo que estás pensando: ¿por qué el agua no rellena el hueco?»   (3D a bordo + bocadillo 2D animado)
import * as THREE from 'three';
import {Built, Look, aim, clamp, easeOut, lerp, noise1, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAR, abordo} from './_abordo';
export const build = (): Built => {
  const A = abordo(760), {scene, camera} = A; const look: Partial<Look> = {...LOOK_MAR, focus: 6.5, focusRange: 4, dof: 0.35};
  const [ini, fin] = span('S11'), pen = cue('S11', 'pensando'), por = cue('S11', 'por'), agu = cue('S11', 'agua'), rel = cue('S11', 'rellena', 0, true), hue = cue('S11', 'hueco');
  const W = 1100, H = 900, cv = document.createElement('canvas'); cv.width = W; cv.height = H; const c = cv.getContext('2d')!, tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; const nube = new THREE.Mesh(new THREE.PlaneGeometry(2.12, 1.735), new THREE.MeshBasicMaterial({map: tx, transparent: true, depthTest: false, depthWrite: false, fog: false})); nube.renderOrder = 30; scene.add(nube);
  const B: [number, number, number][] = [[250, 300, 170], [420, 200, 175], [640, 180, 180], [840, 270, 175], [900, 450, 165], [780, 580, 165], [560, 620, 170], [340, 590, 170], [200, 460, 160], [550, 400, 270]];
  const bulto = (e: number, col: string) => {c.fillStyle = col; B.forEach(([x, y, r], i) => {c.beginPath(); c.arc(x + noise1(e + i, 1) * 6, y + noise1(e + i, 2) * 6, r, 0, 7); c.fill();});};
  return {scene, camera, look, update: (t) => {
    const k = ramp(t, pen - 0.35, pen + 0.1, easeOut), z = ramp(t, ini, fin, smooth); aim(camera, [lerp(2.7, 2.2, z), 2.05, lerp(7.4, 6.9, z)], [1.0, lerp(2.35, 2.42, z), 0], t, 0.014);
    A.paso(t, {turn: -0.1 + 0.25 * Math.sin(t * 0.9), look: [-0.2, k], head: -0.1 * k + 0.03 * Math.sin(t * 2), mood: t > por ? 'neutral' : 'sonrisa', hF: [lerp(0.2, 0.13, k), lerp(0.86, 1.36, k)], hB: [-0.15, 0.85]}, 1.05, 1.6);
    c.clearRect(0, 0, W, H); if (k > 0) {const e = t * 0.7; c.save();
      [[700, 860, 26], [650, 800, 40]].forEach(([x, y, r], i) => {const q = clamp(k * 3 - i); c.fillStyle = '#17120f'; c.beginPath(); c.arc(x, y, (r + 9) * q, 0, 7); c.fill(); c.fillStyle = '#fffaf0'; c.beginPath(); c.arc(x, y, r * q, 0, 7); c.fill();});
      const s = easeOut(clamp(k * 1.6 - 0.5)); c.translate(550, 700); c.scale(s, s); c.translate(-550, -700); c.save(); c.translate(550, 400); c.scale(1.035, 1.04); c.translate(-550, -400); bulto(e, '#17120f'); c.restore(); bulto(e, '#fffaf0');
      // dentro: el hueco y el agua que «debería» caer
      const N = 480, h = (x: number) => N + 175 * Math.exp(-(((x - 550) / 105) ** 2)), ap = ramp(t, por - 0.1, agu); for (let i = 0; i < 3; i++) {c.globalAlpha = 1 - ap; c.fillStyle = '#17120f'; c.beginPath(); c.arc(430 + i * 120, 410 - 26 * Math.max(0, Math.sin(t * 7 - i * 0.9)), 30, 0, 7); c.fill();}
      c.globalAlpha = ap; c.lineCap = 'round'; c.beginPath(); c.moveTo(175, h(175)); for (let x = 175; x <= 925; x += 8) c.lineTo(x, h(x) + Math.sin(x * 0.05 + t * 4) * 2); c.lineTo(890, 610); c.quadraticCurveTo(760, 745, 550, 752); c.quadraticCurveTo(340, 745, 210, 610); c.closePath(); const g = c.createLinearGradient(0, N, 0, 750); g.addColorStop(0, '#2fc4d6'); g.addColorStop(1, '#0c5f96'); c.fillStyle = g; c.fill(); c.lineWidth = 11; c.strokeStyle = '#17120f'; c.beginPath(); for (let x = 175; x <= 925; x += 8) c[x === 175 ? 'moveTo' : 'lineTo'](x, h(x) + Math.sin(x * 0.05 + t * 4) * 2); c.stroke();
      c.setLineDash([22, 18]); c.lineWidth = 7; c.strokeStyle = '#e8503a'; c.beginPath(); c.moveTo(400, N - 2); c.lineTo(700, N - 2); c.stroke(); c.setLineDash([]);
      for (const s2 of [-1, 1]) for (let i = 0; i < 3; i++) {const u = (t * 0.75 + i / 3) % 1, x = 550 + s2 * lerp(290, 95, u), y = h(x) - 46, a = Math.atan2(h(x - s2 * 8) - h(x), -s2 * 8); c.save(); c.globalAlpha = ap * Math.sin(Math.PI * u) * ramp(t, agu, agu + 0.3); c.translate(x, y); c.rotate(a); c.strokeStyle = '#17120f'; c.lineWidth = 24; const fl = () => {c.beginPath(); c.moveTo(-32, 0); c.lineTo(26, 0); c.moveTo(4, -22); c.lineTo(28, 0); c.lineTo(4, 22); c.stroke();}; fl(); c.strokeStyle = '#2f8fe0'; c.lineWidth = 12; fl(); c.restore();}
      const qk = ramp(t, rel - 0.25, rel, easeOut), l = 1 + 0.06 * Math.sin(t * 6); c.globalAlpha = qk; c.save(); c.translate(550, 330); c.rotate(0.06 * Math.sin(t * 3)); c.scale(l * lerp(1.6, 1, qk), l * lerp(1.6, 1, qk)); c.font = '800 300px JostV'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = 26; c.lineJoin = 'round'; c.strokeStyle = '#17120f'; c.strokeText('?', 0, 0); c.fillStyle = '#ffc928'; c.fillText('?', 0, 0); c.restore(); c.restore(); }
    tx.needsUpdate = true; nube.position.set(1.0, 3.5 + 0.03 * Math.sin(t * 1.6), 0.5); nube.quaternion.copy(camera.quaternion); void hue;
  }};
};
