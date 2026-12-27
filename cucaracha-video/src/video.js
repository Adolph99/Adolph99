// Une los planos: pulso → plano, cámara en golpes, cuadros de impacto y papel.
import {G, TINTA, BLANCO, lim, dado} from './tinta.js'; import {PLANOS} from './planos.js';
const q = new URLSearchParams(location.search), W = +q.get('w') || 540, A = +q.get('h') || 960, SS = Math.max(1, +(q.get('ss') || 1)), P = 60 / 91.9, cv = document.createElement('canvas'), sal = document.createElement('canvas'); cv.width = Math.round(W * SS); cv.height = Math.round(A * SS); sal.width = W; sal.height = A; const c = cv.getContext('2d'), s = sal.getContext('2d'); s.imageSmoothingQuality = 'high'; document.body.append(sal);
await Promise.all([document.fonts.load('800 40px Barlow', '¡Ó'), document.fonts.load('700 40px Barlow', '¡Ó')]);
const E = cv.width / 1080, papel = [0, 1, 2].map(i => {const k = document.createElement('canvas'); k.width = 540; k.height = 960; const g = k.getContext('2d'), d = g.createImageData(540, 960), r = dado(40 + i); for (let j = 0; j < d.data.length; j += 4) {const v = 128 + (r() + r() - 1) * 120; d.data[j] = d.data[j + 1] = d.data[j + 2] = v; d.data[j + 3] = 26;} g.putImageData(d, 0, 0); return k;});
const vin = c.createRadialGradient(540, 900, 620, 540, 960, 1250); vin.addColorStop(0, 'rgba(12,8,12,0)'); vin.addColorStop(1, 'rgba(12,8,12,.42)');
const INV = [8, 24, 43];      // cuadros de impacto: negativo durante un instante
window.PLANOS = PLANOS.map(p => p.slice(0, 3)); window.ids = PLANOS.map(p => p[0]);
window.foto = (t, cal = .93) => {const B = t / P, p = PLANOS.find(p => B >= p[1] - 1e-6 && B < p[2] - 1e-6) || PLANOS[PLANOS.length - 1], b = B - p[1]; G.vez = Math.floor(t * 10 + 1e-4) % 4; G.warp = null;
  c.setTransform(E, 0, 0, E, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.fillStyle = TINTA; c.fillRect(0, 0, 1080, 1920); c.save(); p[3](c, {b, u: lim(b / (p[2] - p[1])), t, B}); c.restore(); c.setTransform(E, 0, 0, E, 0, 0);
  for (const i of INV) if (B >= i && B < i + .11) {c.globalCompositeOperation = 'difference'; c.fillStyle = '#fff'; c.fillRect(0, 0, 1080, 1920); c.globalCompositeOperation = 'saturation'; c.fillStyle = '#000'; c.fillRect(0, 0, 1080, 1920); c.globalCompositeOperation = 'source-over';}
  c.fillStyle = vin; c.fillRect(0, 0, 1080, 1920); c.globalCompositeOperation = 'overlay'; c.drawImage(papel[Math.floor(t * 12) % 3], 0, 0, 1080, 1920); c.globalCompositeOperation = 'source-over';
  if (q.get('marco')) {c.strokeStyle = '#0a0'; c.lineWidth = 6; c.strokeRect(86, 346, 832, 998);} s.drawImage(cv, 0, 0, W, A); return sal.toDataURL('image/jpeg', cal);};
