// Motor de imagen: escena HDR → profundidad de campo → resplandor → color, grano, textos.
import * as THREE from 'three';
const FS = (u, f) => ({uniforms: u, vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'precision highp float; varying vec2 v;\n' + f, depthTest: false, depthWrite: false});
export class Motor {
  constructor(W, H) {
    this.W = W; this.H = H; const r = this.r = new THREE.WebGLRenderer({antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'});
    r.setPixelRatio(1); r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.toneMapping = THREE.NoToneMapping; document.body.append(r.domElement);
    const rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(Math.round(w), Math.round(h), {type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o});
    this.main = rt(W, H, {samples: 4}); this.main.depthTexture = new THREE.DepthTexture(W, H, THREE.UnsignedIntType);
    this.refl = rt(W / 2, H / 2, {generateMipmaps: false}); this.dof = rt(W, H); this.mips = []; for (let i = 0, k = 2; i < 5; i++, k *= 2) this.mips.push([rt(W / k, H / k), rt(W / k, H / k)]);
    this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.qs = new THREE.Scene(); this.qs.add(this.q); this.qc = new THREE.Camera();
    const M = (u, f) => new THREE.ShaderMaterial(FS(u, f)), t = () => ({value: null});
    this.mDof = M({c: t(), d: t(), n: {value: .1}, f: {value: 100}, foco: {value: 3}, ap: {value: .02}, mx: {value: .02}, asp: {value: W / H}}, `
      uniform sampler2D c, d; uniform float n, f, foco, ap, mx, asp;
      float z(vec2 p){ float k = texture2D(d, p).x * 2. - 1.; return 2. * n * f / (f + n - k * (f - n)); }
      float coc(float Z){ return clamp(ap * (Z - foco) / Z, -mx, mx); }
      float h(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
      void main(){ float Z = z(v), C = abs(coc(Z)); vec3 s = texture2D(c, v).rgb; float w = 1.; float a = h(gl_FragCoord.xy) * 6.2831;
        for (int i = 1; i < 56; i++) { float r = sqrt(float(i) / 56.) * mx, g = float(i) * 2.39996 + a * .25; vec2 o = vec2(cos(g), sin(g) * asp) * r / asp; float Zs = z(v + o), Cs = coc(Zs), A = abs(Cs);
          if (Zs > Z) A = min(A, C * 1.5); float k = smoothstep(r - .0012, r + .0012, A); vec3 t = min(texture2D(c, v + o).rgb, vec3(9.)); k *= 1. + .25 * dot(t, vec3(.33)); s += t * k; w += k; }
        gl_FragColor = vec4(s / w, 1.); }`);
    this.mUp = M({c: t(), px: {value: new THREE.Vector2()}, um: {value: 0}}, `uniform sampler2D c; uniform vec2 px; uniform float um; void main(){ vec3 s = vec3(0.); for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) { float w = (x == 0 ? 2. : 1.) * (y == 0 ? 2. : 1.); s += w * min(texture2D(c, v + vec2(x, y) * px).rgb, vec3(12.)); } s /= 16.; float l = max(s.r, max(s.g, s.b)); s *= um > 0. ? smoothstep(um, um * 2.2, l) : 1.; gl_FragColor = vec4(s, 1.); }`);
    this.mBl = M({c: t(), px: {value: new THREE.Vector2()}}, `uniform sampler2D c; uniform vec2 px; void main(){ vec3 s = vec3(0.); float W = 0.; for (int i = -5; i < 6; i++) { float w = exp(-float(i * i) / 11.); s += w * texture2D(c, v + px * float(i)).rgb; W += w; } gl_FragColor = vec4(s / W, 1.); }`);
    this.mFin = M({c: t(), b0: t(), b1: t(), b2: t(), b3: t(), b4: t(), tx: t(), br: {value: 1}, ex: {value: 1}, neg: {value: 0}, sat: {value: 1.05}, vi: {value: .55}, t: {value: 0}, som: {value: new THREE.Color('#0b1230')}, luz: {value: new THREE.Color('#ffe9d0')}, asp: {value: W / H}, sub: {value: 1}}, `
      uniform sampler2D c, b0, b1, b2, b3, b4, tx; uniform float br, ex, neg, sat, vi, t, asp, sub; uniform vec3 som, luz;
      float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      void main(){ vec3 s = texture2D(c, v).rgb; s += br * (.10 * texture2D(b0, v).rgb + .13 * texture2D(b1, v).rgb + .16 * texture2D(b2, v).rgb + .17 * texture2D(b3, v).rgb + .15 * texture2D(b4, v).rgb); s *= ex;
        s = mix(s, 1. - exp(-s), smoothstep(.55, 1.6, s)); // hombro suave en las luces
        float l = dot(s, vec3(.2126, .7152, .0722)); s = mix(vec3(l), s, sat); s = s * mix(vec3(1.), luz, smoothstep(.2, .9, l)) + som * .10 * (1. - smoothstep(0., .35, l));
        vec2 p = (v - .5) * vec2(asp * 1.25, 1.); s *= 1. - vi * smoothstep(.22, .78, length(p)); s = clamp(s, 0., 1.);
        s = mix(12.92 * s, 1.055 * pow(max(s, vec3(1e-5)), vec3(1. / 2.4)) - .055, step(.0031308, s)); s = mix(s, s * s * (3. - 2. * s), .22);
        s += (h(v * vec2(asp, 1.) * 700. + fract(t * 7.31)) - .5) * .028; s *= 1. - neg;
        vec4 T = texture2D(tx, v); s = s * (1. - T.a) + T.rgb; gl_FragColor = vec4(s, 1.); }`);
    this.cv = document.createElement('canvas'); this.cv.width = W; this.cv.height = H; this.g = this.cv.getContext('2d'); this.tx = new THREE.CanvasTexture(this.cv); this.tx.premultiplyAlpha = true; this.tx.minFilter = THREE.LinearFilter; this.tx.generateMipmaps = false;
    this.rc = new THREE.PerspectiveCamera(); this.rm = new THREE.Matrix4();
  }
  paso(m, dst) { this.q.material = m; this.r.setRenderTarget(dst); this.r.render(this.qs, this.qc); }
  render(sc, cam, o) {
    const r = this.r; cam.aspect = this.W / this.H; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
    if (o.suelo) { // reflejo del suelo (plano y=0)
      const c = this.rc; c.copy(cam, false); c.matrixAutoUpdate = false; const S = new THREE.Matrix4().makeScale(1, -1, 1); // cámara espejada; se invierte también Y local para no cambiar el orden de los triángulos
      c.matrix.copy(S).multiply(cam.matrixWorld).multiply(S); c.matrixWorld.copy(c.matrix); c.matrixWorldInverse.copy(c.matrixWorld).invert(); c.matrixWorldAutoUpdate = false;
      o.suelo.visible = false; r.setRenderTarget(this.refl); r.clear(); r.render(sc, c); o.suelo.visible = true;
      const u = o.suelo.material.userData.u; u.refl.value = this.refl.texture; u.rm.value.copy(c.projectionMatrix).multiply(c.matrixWorldInverse); u.tt.value = o.t;
      r.shadowMap.autoUpdate = false;
    }
    r.setRenderTarget(this.main); r.clear(); r.render(sc, cam); r.shadowMap.autoUpdate = true;
    const U = this.mDof.uniforms; U.c.value = this.main.texture; U.d.value = this.main.depthTexture; U.n.value = cam.near; U.f.value = cam.far; U.foco.value = o.foco; U.ap.value = o.ap ?? .02; U.mx.value = o.mx ?? .016; this.paso(this.mDof, this.dof);
    let src = this.dof; this.mips.forEach(([a, b], i) => { const u = this.mUp.uniforms; u.c.value = src.texture; u.px.value.set(1 / src.width, 1 / src.height); u.um.value = i ? 0 : (o.um ?? .62); this.paso(this.mUp, a); const k = this.mBl.uniforms; k.c.value = a.texture; k.px.value.set(1 / a.width, 0); this.paso(this.mBl, b); k.c.value = b.texture; k.px.value.set(0, 1 / a.height); this.paso(this.mBl, a); src = a; });
    const F = this.mFin.uniforms; F.c.value = this.dof.texture; this.mips.forEach(([a], i) => (F['b' + i].value = a.texture)); F.br.value = o.brillo ?? 1; F.ex.value = o.ex ?? 1; F.neg.value = o.negro ?? 0; F.sat.value = o.sat ?? 1.05; F.vi.value = o.vi ?? .55; F.t.value = o.t; this.tx.needsUpdate = true; F.tx.value = this.tx; this.paso(this.mFin, null);
  }
}
