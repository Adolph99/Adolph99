// Rótulos dibujados sobre el 3D (1080×1920), en el estilo de Geomad: Montserrat blanca, líneas finas, nota gris arriba.
import * as THREE from 'three';
import {FAM} from './fonts';
const V = new THREE.Vector3();
export type P3 = [number, number, number] | THREE.Vector3;
type O = {size?: number; a?: number; color?: string; w?: number; align?: CanvasTextAlign; sub?: string; subSize?: number; dx?: number; dy?: number; line?: boolean; dot?: boolean; box?: boolean};
export class Hud {
  constructor(public c: CanvasRenderingContext2D, public cam: THREE.PerspectiveCamera) {}
  /** Mundo → píxeles (z>1 = detrás). */
  xy(p: P3) {V.set(...(Array.isArray(p) ? p : (p.toArray() as [number, number, number]))).project(this.cam); return {x: (V.x * 0.5 + 0.5) * 1080, y: (0.5 - V.y * 0.5) * 1920, z: V.z};}
  text(x: number, y: number, s: string, o: O = {}) {
    const {size = 54, a = 1, color = '#fff', w = 800, align = 'center'} = o; if (a <= 0.01) return; const c = this.c;
    c.save(); c.globalAlpha = a; c.textAlign = align; c.textBaseline = 'middle'; c.font = `${w} ${size}px ${FAM}`; c.fillStyle = color;
    c.shadowColor = 'rgba(0,8,20,.75)'; c.shadowBlur = size * 0.32; c.shadowOffsetY = size * 0.04; c.fillText(s, x, y); c.shadowBlur = size * 0.1; c.fillText(s, x, y);
    if (o.sub) {c.font = `500 ${o.subSize ?? size * 0.5}px ${FAM}`; c.fillText(o.sub, x, y + size * 0.55 + (o.subSize ?? size * 0.5) * 0.55);}
    c.restore();
  }
  line(pts: {x: number; y: number}[], o: {a?: number; w?: number; color?: string; dash?: number[]; k?: number} = {}) {
    const {a = 1, w = 3, color = '#fff', k = 1} = o; if (a <= 0.01 || k <= 0) return; const c = this.c; let L = 0; for (let i = 1; i < pts.length; i++) L += Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y);
    c.save(); c.globalAlpha = a; c.strokeStyle = color; c.lineWidth = w; c.lineCap = o.dash ? 'butt' : 'round'; c.shadowColor = 'rgba(0,8,20,.6)'; c.shadowBlur = 8; c.setLineDash(o.dash ?? (k < 1 ? [L * k, L * 2] : [])); c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(p.x, p.y) : c.moveTo(p.x, p.y))); c.stroke(); c.restore();
  }
  /** Etiqueta anclada a un punto 3D, con línea guía opcional. */
  tag(p: P3, s: string, o: O = {}) {
    const q = this.xy(p), {dx = 0, dy = 0, a = 1} = o; if (q.z > 1 || a <= 0.01) return; const c = this.c;
    if (o.line) this.line([q, Math.abs(dx) > Math.abs(dy) ? {x: q.x + dx * 0.42, y: q.y + dy} : {x: q.x + dx * 0.86, y: q.y + dy * 0.72}], {a: a * 0.9, w: 3});
    if (o.dot || o.line) {c.save(); c.globalAlpha = a; c.fillStyle = '#fff'; c.shadowColor = 'rgba(0,8,20,.7)'; c.shadowBlur = 10; c.beginPath(); c.arc(q.x, q.y, 8, 0, 7); c.fill(); c.restore();}
    c.font = `${o.w ?? 800} ${o.size ?? 54}px ${FAM}`; const m = c.measureText(s).width / 2 + 40; this.text(Math.max(m, Math.min(1080 - m, q.x + dx)), q.y + dy, s, o); // nunca se sale del cuadro
  }
  /** Cota vertical u horizontal entre dos puntos 3D, con topes. */
  cota(p: P3, q: P3, o: {a?: number; k?: number; color?: string; w?: number} = {}) {
    const A = this.xy(p), B0 = this.xy(q), k = o.k ?? 1, B = {x: A.x + (B0.x - A.x) * k, y: A.y + (B0.y - A.y) * k}; const l = Math.hypot(B0.x - A.x, B0.y - A.y) || 1, nx = (-(B0.y - A.y) / l) * 20, ny = ((B0.x - A.x) / l) * 20;
    this.line([A, B], {w: 5, ...o, k: 1}); for (const e of [A, B]) this.line([{x: e.x - nx, y: e.y - ny}, {x: e.x + nx, y: e.y + ny}], {w: 5, ...o, k: 1}); return {A, B};
  }
  nota(s: string, a = 1) {this.text(74, 176, s, {size: 27, w: 700, color: '#d3dbe3', align: 'left', a: a * 0.95});}
}
