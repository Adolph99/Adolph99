// Motor 3D con aspecto de dibujo: mallas rehechas en cada cuadro, luz por tonos, línea de tinta y revelado final.
import * as T from 'three';
export {T};
export const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v3 = a => Array.isArray(a) ? V(...a) : a.clone();
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => {const t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t);};
export const back = (a, b, x, s = 1.7) => {const t = cl((x - a) / (b - a)) - 1; return 1 + (s + 1) * t * t * t + s * t * t;}, rad = d => d * Math.PI / 180, TAU = Math.PI * 2, mod = (a, b) => ((a % b) + b) % b;
export const hash = (i, k = 1) => {const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return s - Math.floor(s);};
export const mez = (a, b, t) => v3(a).lerp(v3(b), t);
export const INK = '#11111b';
const colores = new Map(), col = c => {if (typeof c !== 'string') return c; let k = colores.get(c); if (!k) colores.set(c, k = new T.Color(c)); return k;};
export const mezcla = (a, b, t) => new T.Color().copy(col(a)).lerp(col(b), cl(t));

// ---------- una masa: todas las piezas de un personaje u objeto en una sola malla con color por vértice ----------
export const luzU = {rim: {value: new T.Color('#ffe2b0')}, rimDir: {value: V(.5, .6, -1)}, rimF: {value: .9}, tinta: {value: 1}};
const grad = (() => {const d = new Uint8Array(64); for (let i = 0; i < 64; i++) {const x = i / 63; d[i] = 255 * (.0 + .62 * ss(.40, .50, x) + .38 * ss(.70, .82, x));} const t = new T.DataTexture(d, 64, 1, T.RedFormat); t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true; return t;})();
const mat = (o = {}) => {const m = new T.MeshToonMaterial({vertexColors: true, gradientMap: grad, side: o.doble ? T.DoubleSide : T.FrontSide}); m.onBeforeCompile = s => {Object.assign(s.uniforms, luzU); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 rim, rimDir; uniform float rimF;').replace('#include <opaque_fragment>', `vec3 vv = normalize(vViewPosition); vec3 rd = normalize((viewMatrix * vec4(rimDir, 0.)).xyz); float fr = 1. - max(0., dot(normal, vv)); float rr = smoothstep(.52, .66, fr) * smoothstep(.02, .35, dot(normal, rd)); outgoingLight += rim * rr * rimF${o.sinRim ? ' * 0.' : ''};\n#include <opaque_fragment>`);}; m.customProgramCacheKey = () => o.sinRim ? 'a' : 'b'; return m;};
export const MAT = mat(), MATP = mat({sinRim: 1});
const tinta = new T.ShaderMaterial({side: T.BackSide, uniforms: {g: luzU.tinta, col: {value: new T.Color(INK)}}, vertexShader: `attribute vec3 hn; attribute float ow; uniform float g; void main() {vec4 p = modelViewMatrix * vec4(position + hn * ow * g, 1.); gl_Position = projectionMatrix * p; if (ow <= .0005) gl_Position.z += .0004 * gl_Position.w;}`, fragmentShader: 'uniform vec3 col; void main() {gl_FragColor = vec4(col, 1.);}'});
export class Masa extends T.Group {
  constructor(max = 9000, o = {}) {
    super(); this.max = max; const g = this.g = new T.BufferGeometry(); for (const [k, n] of [['position', 3], ['normal', 3], ['hn', 3], ['color', 3], ['ow', 1]]) {const a = new T.BufferAttribute(new Float32Array(max * n), n); a.setUsage(T.DynamicDrawUsage); g.setAttribute(k, a);} g.setIndex(new T.BufferAttribute(new Uint32Array(max * 6), 1));
    this.m = new T.Mesh(g, o.mat || MAT); this.m.castShadow = o.sombra !== 0; this.m.receiveShadow = true; this.t = new T.Mesh(g, tinta); this.m.frustumCulled = this.t.frustumCulled = false; this.add(this.m); if (o.tinta !== 0) this.add(this.t); this.lin = o.lin || .034; this.M = new T.Matrix4(); this.reset();
  }
  reset() {this.nv = this.ni = 0; this.M.identity(); this.k = 1; this.duras = []; return this;}
  v(x, y, z, c, ow) {const i = this.nv++; if (i >= this.max) throw new Error('masa llena ' + this.max); const p = _p.set(x, y, z).applyMatrix4(this.M); this.g.attributes.position.setXYZ(i, p.x, p.y, p.z); this.g.attributes.color.setXYZ(i, c.r, c.g, c.b); this.g.attributes.ow.setX(i, ow * this.lin * this.k); return i;}
  tri(a, b, c) {const q = this.g.index.array; q[this.ni++] = a; q[this.ni++] = b; q[this.ni++] = c;}
  /** Piel entre anillos. A[i] = {c, U, V, a, b, col, ow}: centro, ejes, semiejes. forma(θ, i) → [x, y] cambia la sección. */
  loft(A, M = 14, o = {}) {
    const N = A.length, base = this.nv; for (let i = 0; i < N; i++) {const r = A[i], c = col(r.col || o.col), w = r.ow ?? o.ow ?? 1; for (let j = 0; j < M; j++) {const th = j / M * TAU, q = o.forma ? o.forma(th, i, r) : [Math.cos(th), Math.sin(th)], x = q[0] * r.a, y = q[1] * r.b; this.v(r.c.x + r.U.x * x + r.V.x * y, r.c.y + r.U.y * x + r.V.y * y, r.c.z + r.U.z * x + r.V.z * y, c, w);}}
    const s = o.inv ? 1 : 0; for (let i = 0; i < N - 1; i++) for (let j = 0; j < M; j++) {const a = base + i * M + j, b = base + i * M + (j + 1) % M, d = a + M, e = b + M; if (s) {this.tri(a, d, b); this.tri(b, d, e);} else {this.tri(a, b, d); this.tri(b, e, d);}}
    for (const [i, f] of [[0, 1], [N - 1, 0]]) {const r = A[i], c = this.v(r.c.x, r.c.y, r.c.z, col(r.col || o.col), r.ow ?? o.ow ?? 1); for (let j = 0; j < M; j++) {const a = base + i * M + j, b = base + i * M + (j + 1) % M; if (!!f !== !!s) this.tri(c, b, a); else this.tri(c, a, b);}}
  }
  /** Tubo redondo por una línea de puntos, con extremos en cúpula. r y col: valor o función de u (0…1). */
  tubo(P, r, c, o = {}) {
    const n = P.length, R = typeof r === 'function' ? r : () => r, C = typeof c === 'function' ? c : () => c, OW = typeof o.ow === 'function' ? o.ow : () => o.ow ?? 1, L = [0]; for (let i = 1; i < n; i++) L.push(L[i - 1] + P[i].distanceTo(P[i - 1])); const tot = L[n - 1] || 1, A = []; let U = null, ta = null;
    const tan = i => P[Math.min(n - 1, i + 1)].clone().sub(P[Math.max(0, i - 1)]).normalize(), pon = (cn, t, rr, u) => {if (!U) {U = Math.abs(t.y) < .9 ? V(0, 1, 0) : V(1, 0, 0);} U = U.clone().addScaledVector(t, -U.dot(t)).normalize(); A.push({c: cn, U, V: t.clone().cross(U), a: rr * (o.ax || 1), b: rr * (o.ay || 1), col: C(u), ow: OW(u)});};
    const cu = o.cupula ?? .8, K = [.25, .62, .9]; const t0 = tan(0), r0 = R(0); if (cu) for (const k of K) pon(P[0].clone().addScaledVector(t0, -r0 * cu * Math.sqrt(1 - k * k)), t0, r0 * k, 0);
    for (let i = 0; i < n; i++) {ta = tan(i); pon(P[i].clone(), ta, R(L[i] / tot), L[i] / tot);}
    const r1 = R(1); if (cu) for (const k of [.9, .62, .25]) pon(P[n - 1].clone().addScaledVector(ta, r1 * cu * Math.sqrt(1 - k * k)), ta, r1 * k, 1);
    this.loft(A, o.M || 12, o);
  }
  /** Bola deformable: r(dir) da el radio en cada dirección (dir en ejes locales X, Y, Z). */
  bola(c, r, cc, o = {}) {
    const X = o.X || V(1, 0, 0), Y = o.Y || V(0, 1, 0), Z = o.Z || V(0, 0, 1), A = o.A || 20, B = o.B || 14, base = this.nv, d = V(), R = typeof r === 'function' ? r : () => r, C = typeof cc === 'function' ? cc : () => cc;
    for (let i = 0; i <= B; i++) for (let j = 0; j < A; j++) {const f = i / B * Math.PI, g = j / A * TAU; d.set(Math.sin(f) * Math.cos(g), Math.cos(f), Math.sin(f) * Math.sin(g)); const q = R(d), x = d.x * q * (o.sx || 1), y = d.y * q * (o.sy || 1), z = d.z * q * (o.sz || 1); this.v(c.x + X.x * x + Y.x * y + Z.x * z, c.y + X.y * x + Y.y * y + Z.y * z, c.z + X.z * x + Y.z * y + Z.z * z, col(C(d)), o.ow ?? 1);}
    for (let i = 0; i < B; i++) for (let j = 0; j < A; j++) {const a = base + i * A + j, b = base + i * A + (j + 1) % A, e = a + A, f = b + A; if (i) this.tri(a, b, e); if (i < B - 1) this.tri(b, f, e);}
  }
  /** Caja con cantos vivos. c centro, s medidas, giro opcional (matriz). */
  caja(c, s, cc, o = {}) {
    const G = o.R || new T.Matrix4(), base = this.nv, k = col(cc), e = V(), q = o.punta ?? 1; for (const [ax, sg] of [[0, 1], [0, -1], [1, 1], [1, -1], [2, 1], [2, -1]]) {const u = (ax + 1) % 3, w = (ax + 2) % 3, id = []; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {const p = [0, 0, 0]; p[ax] = sg; p[u] = a * sg; p[w] = b; const f = p[1] > 0 ? q : 1; e.set(p[0] * s[0] / 2 * f, p[1] * s[1] / 2, p[2] * s[2] / 2 * f).applyMatrix4(G); id.push(this.v(c.x + e.x, c.y + e.y, c.z + e.z, k, o.ow ?? 1));} this.tri(id[0], id[1], id[2]); this.tri(id[0], id[2], id[3]);}
    this.duras.push([base, this.nv]);
  }
  fin() {
    const g = this.g, P = g.attributes.position.array, N = g.attributes.normal.array, H = g.attributes.hn.array, I = g.index.array; N.fill(0, 0, this.nv * 3);
    for (let i = 0; i < this.ni; i += 3) {const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, x1 = P[b] - P[a], y1 = P[b + 1] - P[a + 1], z1 = P[b + 2] - P[a + 2], x2 = P[c] - P[a], y2 = P[c + 1] - P[a + 1], z2 = P[c + 2] - P[a + 2], nx = y1 * z2 - z1 * y2, ny = z1 * x2 - x1 * z2, nz = x1 * y2 - y1 * x2; for (const q of [a, b, c]) {N[q] += nx; N[q + 1] += ny; N[q + 2] += nz;}}
    for (let i = 0; i < this.nv * 3; i += 3) {const l = Math.hypot(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; H[i] = N[i]; H[i + 1] = N[i + 1]; H[i + 2] = N[i + 2];}
    for (const [a, b] of this.duras) {const mp = new Map(); for (let i = a; i < b; i++) {const k = [0, 1, 2].map(j => P[i * 3 + j].toFixed(4)).join(); if (!mp.has(k)) mp.set(k, []); mp.get(k).push(i);} for (const l of mp.values()) {const s = [0, 1, 2].map(j => l.reduce((q, i) => q + N[i * 3 + j], 0)); for (const i of l) {H[i * 3] = s[0]; H[i * 3 + 1] = s[1]; H[i * 3 + 2] = s[2];}}}
    for (const k of ['position', 'normal', 'hn', 'color', 'ow']) {const a = g.attributes[k]; a.clearUpdateRanges(); a.addUpdateRange(0, this.nv * a.itemSize); a.needsUpdate = true;} g.index.clearUpdateRanges(); g.index.addUpdateRange(0, this.ni); g.index.needsUpdate = true; g.setDrawRange(0, this.ni); return this;
  }
}
const _p = V();

// ---------- revelado: resplandor, contraste, tinte, viñeta y grano ----------
const quad = f => new T.ShaderMaterial({depthTest: false, depthWrite: false, vertexShader: 'varying vec2 u; void main() {u = uv; gl_Position = vec4(position.xy, 0., 1.);}', fragmentShader: 'varying vec2 u;\n' + f, uniforms: {t: {value: null}, b: {value: null}, b2: {value: null}, d: {value: new T.Vector2()}, k: {value: 1}, sat: {value: 1}, sombra: {value: V()}, luz: {value: V(1, 1, 1)}, vin: {value: .5}, seed: {value: 0}, glow: {value: 1}, gris: {value: 0}, expo: {value: 1}, gol: {value: 0}}});
export class Revelado {
  constructor(w, h, muestras = 4) {
    this.r = new T.WebGLRenderer({antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}); this.r.setSize(w, h, false); this.r.shadowMap.enabled = true; this.r.shadowMap.type = T.PCFSoftShadowMap; this.r.toneMapping = T.NoToneMapping; this.r.outputColorSpace = T.LinearSRGBColorSpace; this.w = w; this.h = h;
    const rt = (a, b, s = 0) => new T.WebGLRenderTarget(Math.round(a), Math.round(b), {type: T.HalfFloatType, samples: s}); this.A = rt(w, h, muestras); this.S = rt(w, h); this.b = [rt(w / 4, h / 4), rt(w / 4, h / 4), rt(w / 16, h / 16), rt(w / 16, h / 16)]; this.esc = new T.Scene(); this.q = new T.Mesh(new T.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.esc.add(this.q); this.cam = new T.Camera();
    this.suma = quad('uniform sampler2D t; uniform float k; void main() {vec3 c = texture2D(t, u).rgb; if (!(c.r >= 0. && c.r < 1e3 && c.g >= 0. && c.g < 1e3 && c.b >= 0. && c.b < 1e3)) c = vec3(.2); gl_FragColor = vec4(c * k, 1.);}'); this.suma.blending = T.CustomBlending; this.suma.blendSrc = T.OneFactor; this.suma.blendDst = T.OneFactor; this.suma.transparent = true;
    this.alto = quad('uniform sampler2D t; void main() {vec3 c = texture2D(t, u).rgb; float l = max(c.r, max(c.g, c.b)); gl_FragColor = vec4(min(c, vec3(6.)) * smoothstep(1.12, 1.9, l), 1.);}'); this.baja = quad('uniform sampler2D t; void main() {gl_FragColor = texture2D(t, u);}');
    this.des = quad('uniform sampler2D t; uniform vec2 d; void main() {vec3 s = vec3(0.); float w = 0.; for (float i = -8.; i <= 8.; i++) {float g = exp(-i * i / 22.); s += texture2D(t, u + d * i).rgb * g; w += g;} gl_FragColor = vec4(s / w, 1.);}');
    this.fin = quad(`uniform sampler2D t, b, b2; uniform float sat, vin, seed, glow, gris, expo, gol; uniform vec3 sombra, luz; float h(vec2 p) {return fract(sin(dot(p, vec2(12.9898, 78.233)) + seed) * 43758.5453);}
      void main() {vec3 c = texture2D(t, u).rgb * expo + (texture2D(b, u).rgb * .55 + texture2D(b2, u).rgb * .75) * glow; c = c / (1. + max(vec3(0.), c - .82) * .62); c = pow(max(c, 0.), vec3(1. / 2.2)); float l = dot(c, vec3(.3, .59, .11)); c = mix(vec3(l), c, sat); vec3 s = c * c * (3. - 2. * c); c = mix(c, s, .32); c += sombra * pow(1. - clamp(l, 0., 1.), 2.); c *= mix(vec3(1.), luz, smoothstep(.1, .9, l)); vec2 q = (u - vec2(.5, .53)) * vec2(1.05, .92); c *= 1. - vin * smoothstep(.28, .78, length(q)); c = mix(c, vec3(1., .97, .9), gol); c += (h(u * 917.) - .5) * .028; gl_FragColor = vec4(c, 1.);}`);
  }
  pasa(m, dst, u = {}) {for (const k in u) m.uniforms[k].value = u[k]; this.q.material = m; this.r.setRenderTarget(dst); this.r.render(this.esc, this.cam);}
  /** pinta(i): coloca la escena en la submuestra i y devuelve [escena, cámara]. */
  cuadro(n, pinta, look) {
    const r = this.r; r.autoClear = true; r.setRenderTarget(this.S); r.setClearColor(0, 1); r.clear(); for (let i = 0; i < n; i++) {const [e, c] = pinta(i); r.autoClear = true; r.setRenderTarget(this.A); r.render(e, c); r.autoClear = false; this.pasa(this.suma, this.S, {t: this.A.texture, k: 1 / n});} r.autoClear = true;
    const [p, q, x, y] = this.b, W = p.width, H = p.height; this.pasa(this.alto, p, {t: this.S.texture}); for (let i = 0; i < 1; i++) {this.pasa(this.des, q, {t: p.texture, d: new T.Vector2(1.1 / W, 0)}); this.pasa(this.des, p, {t: q.texture, d: new T.Vector2(0, 1.1 / H)});} this.pasa(this.baja, x, {t: p.texture}); this.pasa(this.des, y, {t: x.texture, d: new T.Vector2(1.6 / x.width, 0)}); this.pasa(this.des, x, {t: y.texture, d: new T.Vector2(0, 1.6 / x.height)});
    this.pasa(this.fin, null, {t: this.S.texture, b: p.texture, b2: x.texture, ...look()});
  }
}
