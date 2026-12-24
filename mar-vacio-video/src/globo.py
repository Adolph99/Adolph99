"""Globo con el mar a cualquier nivel. Cámara en perspectiva; el terreno y el agua se levantan de verdad (malla sobre el casquete visible)."""
import os, math, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, moderngl
from hornea import ZONAS, CACHE
R = 6371.; FOV = math.radians(24)
def norm(v): return v / np.linalg.norm(v)
def vec(lon, lat, r=1.): a, b = math.radians(lon), math.radians(lat); return np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)]) * r

class Vista:
    """lon, lat del centro; ancho del encuadre en km sobre el suelo; inclinación y rumbo en grados; (dx, dy) desplaza el centro en pantalla (fracción del ancho)"""
    def __init__(s, lon, lat, ancho, incl=0., rumbo=0., dy=0., asp=16 / 9):
        s.c = vec(lon, lat); n = s.c; e = norm(np.cross([0, 0, 1.], n)); no = np.cross(n, e); ru = math.radians(rumbo); s.lon, s.lat, s.ancho = lon, lat, ancho
        ar = no * math.cos(ru) + e * math.sin(ru); s.der = e * math.cos(ru) - no * math.sin(ru); s.d = ancho / 2 / math.tan(FOV / 2) / R; t = math.radians(incl)
        s.ojo = n + (n * math.cos(t) - ar * math.sin(t)) * s.d; s.f = norm(n - s.ojo); s.arr = np.cross(s.der, s.f); s.k = 1 / math.tan(FOV / 2); s.asp = asp; s.dy = dy
        D = np.linalg.norm(s.ojo); near, far = max(1e-5, (D - 1) * .4), D + 1.2; V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = s.der, s.arr, -s.f; V[:3, 3] = -V[:3, :3] @ s.ojo
        P = np.zeros((4, 4)); P[0, 0], P[1, 1] = s.k, s.k / asp; P[1, 2] = -dy; P[2, 2], P[2, 3], P[3, 2] = -(far + near) / (far - near), -2 * far * near / (far - near), -1; s.M = P @ V
        # radio del casquete visible: hasta el horizonte o hasta las esquinas del cuadro, lo que sea menor
        hor = math.acos(min(1, 1 / D)) + .10; r = 0
        for x in (-1.08, 1.08):
            for y in (-1.08, 1.08):
                q = norm(s.f + s.der * x / s.k + s.arr * (y - dy) * asp / s.k); b = q @ s.ojo; dd = b * b - D * D + .97
                r = max(r, math.acos(np.clip(norm(s.ojo + q * (-b - math.sqrt(dd))) @ n, -1, 1)) if dd > 0 and b < 0 else 9)
        s.cap = min(max(hor + (t if t else 0), .02), r * 1.04) if r < 9 else hor + t * .6
    def pantalla(s, P, w):
        """puntos (n,3) → píxeles y si se ven (no tapados por el globo)"""
        q = np.c_[P, np.ones(len(P))] @ s.M.T; u = q[:, :2] / q[:, 3:]; h = w * s.asp; v = s.ojo - P; rr = (P * P).sum(1); vis = (P * v).sum(1) > 0
        return np.c_[(u[:, 0] * .5 + .5) * w, (.5 - u[:, 1] * .5) * h], vis

VS = """#version 330
in vec2 p; uniform mat4 M; uniform vec3 C, E, N; uniform float cap, ex, nivel, wz; uniform sampler2D hm, hz; uniform vec4 zb; out vec3 n; out float fr;
const float PI = 3.14159265;
float alt(vec3 q, float lod){ vec2 g = vec2(atan(q.y, q.x), asin(clamp(q.z, -1., 1.))); float h = textureLod(hm, vec2(g.x / 2. / PI + .5, .5 - g.y / PI), lod).r; vec2 d = degrees(g); if (d.x < zb.x) d.x += 360.; vec2 z = (vec2(d.x, d.y) - zb.xy) / (zb.zw - zb.xy);
  if (wz > 0. && all(greaterThan(z, vec2(0.))) && all(lessThan(z, vec2(1.)))) { vec2 b = smoothstep(vec2(0.), vec2(.08), z) * smoothstep(vec2(0.), vec2(.08), 1. - z); h = mix(h, textureLod(hz, vec2(z.x, 1. - z.y), lod).r, wz * b.x * b.y); } return h; }
uniform float lodv;
void main(){ float r = length(p); float a = r * cap; vec2 u = r > 0. ? p / r : vec2(1., 0.); n = normalize(C * cos(a) + (E * u.x + N * u.y) * sin(a)); float h = alt(n, lodv); float s = max(h, nivel); if (h > 0. ) s = max(h, nivel); fr = 1. + s * ex; gl_Position = M * vec4(n * fr, 1.); }"""
FS = """#version 330
in vec3 n; in float fr; out vec4 o; uniform sampler2D cm, hm, cz, hz; uniform vec4 zb; uniform float nivel, wz, noche, wc, lk; uniform vec3 ojo, sol; uniform float mojado;
const float PI = 3.14159265;
vec3 agua(float d){ const float P[9] = float[](0., 30., 160., 700., 1800., 3200., 4600., 6200., 9000.); const vec3 C[9] = vec3[](vec3(38,88,106), vec3(29,74,95), vec3(20,58,82), vec3(14,46,70), vec3(10,37,60), vec3(7,28,49), vec3(5,20,38), vec3(4,14,28), vec3(2,8,18));
  vec3 c = C[0]; for (int i = 0; i < 8; i++) c = mix(c, C[i + 1], clamp((d - P[i]) / (P[i + 1] - P[i]), 0., 1.)); return c / 255.; }
void main(){ vec3 q = normalize(n); vec2 g = vec2(atan(q.y, q.x), asin(clamp(q.z, -1., 1.))); vec2 u = vec2(g.x / 2. / PI + .5, .5 - g.y / PI); vec2 dx = dFdx(u), dy = dFdy(u); dx.x -= round(dx.x); dy.x -= round(dy.x);
  float cl = max(cos(g.y), .02); float lod = max(0., log2(max(length(dx * vec2(16384. * cl, 8192.)), length(dy * vec2(16384. * cl, 8192.))))) - .35; vec4 c = textureGrad(cm, u, dx, dy); float h = textureGrad(hm, u, dx, dy).r;
  vec2 d = degrees(g); if (d.x < zb.x) d.x += 360.; vec2 z = (d - zb.xy) / (zb.zw - zb.xy);
  if (wz > 0. && all(greaterThan(z, vec2(0.))) && all(lessThan(z, vec2(1.)))) { vec2 b = smoothstep(vec2(0.), vec2(.08), z) * smoothstep(vec2(0.), vec2(.08), 1. - z); float w = wz * b.x * b.y; vec2 k = vec2(360., -180.) / (zb.zw - zb.xy); vec2 zz = vec2(z.x, 1. - z.y); vec2 gx = dx * vec2(k.x, -k.y), gy = dy * vec2(k.x, -k.y); c = mix(c, textureGrad(cz, zz, gx, gy), w); h = mix(h, textureGrad(hz, zz, gx, gy).r, w); }
  float s = c.a * 255. / 128.; float d0 = nivel - h; float aa = max(fwidth(h) * .75, .15); float w = nivel > -.01 ? smoothstep(-.6, .6, -h) : smoothstep(-aa, aa, d0); if (h > .5) w = 0.;
  // recién salido del agua: el lecho está oscuro y húmedo y se va aclarando
  float lecho = smoothstep(.5, -1.5, h); float hum = lecho * exp(-max(-d0, 0.) / mojado); vec3 suelo = c.rgb * (1. - .42 * hum); suelo *= s;
  vec3 a = agua(max(d0, 0.)); float rel = mix(1., s, .40 * exp(-max(d0, 0.) / 5000.)); a *= rel; float tr = exp(-max(d0, 0.) / 14.); a = mix(a, suelo * vec3(.62, .84, .90), tr * .55);
  vec3 r = mix(suelo, a, w); float orilla = exp(-abs(d0) / (aa * 2.2)) * lecho * step(nivel, -1.); r += vec3(.10, .15, .16) * orilla * .55;
  vec3 v = normalize(ojo - q * fr); float mu = max(dot(v, q), 0.); float dif = .80 + .28 * dot(q, sol); r *= dif * mix(1., .42 + .58 * pow(mu, .55), lk); r = pow(max(r, vec3(0.)), vec3(.97)) * 1.06;
  float br = pow(1. - mu, 3.2) * lk; r = mix(r, vec3(.20, .42, .66) * dif, br * .75); o = vec4(r, 1.); }"""
FB = """#version 330
in vec2 u; out vec4 o; uniform vec3 ojo, der, arr, f; uniform float k, asp, dy, rad;
float ha(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
void main(){ vec3 q = normalize(f + der * u.x / k + arr * (u.y - dy) * asp / k); float b = dot(q, ojo); float d = length(ojo - q * b); float x = d - rad; vec3 c = vec3(.006, .010, .020);
  vec3 g = q * 210.; vec3 i = floor(g), j = fract(g) - .5; float r = ha(i); if (r > .9965) { vec3 of = (vec3(ha(i + 7.), ha(i + 13.), ha(i + 29.)) - .5) * .5; float dd = length(j - of); c += vec3(.75, .85, 1.) * smoothstep(.13, .0, dd) * (r - .9965) * 170.; }
  if (x > -.05 && b < 0.) { float y = max(x, 0.); c += vec3(.16, .40, .72) * (.75 * exp(-y / .010) + .22 * exp(-y / .045)); } o = vec4(c, 1.); }"""
class Globo:
    def __init__(s, w, h, malla=640):
        s.w, s.h = w, h; c = s.c = moderngl.create_standalone_context(backend="egl"); s.p = c.program(vertex_shader=VS, fragment_shader=FS); s.b = c.program(vertex_shader="#version 330\nin vec2 p; out vec2 u; void main(){ u = p; gl_Position = vec4(p, 0., 1.); }", fragment_shader=FB)
        g = np.linspace(-1, 1, malla); X, Y = np.meshgrid(g, g); r = np.maximum(abs(X), abs(Y)); L = np.hypot(X, Y) + 1e-9; P = np.stack([X * r / L, Y * r / L], -1).astype("f4").reshape(-1, 2); i = np.arange(malla * malla, dtype="u4").reshape(malla, malla); a, b_, d, e = i[:-1, :-1], i[:-1, 1:], i[1:, :-1], i[1:, 1:]
        s.va = c.vertex_array(s.p, [(c.buffer(P.tobytes()), "2f", "p")], c.buffer(np.stack([a, b_, d, b_, e, d], -1).astype("u4").tobytes())); s.vb = c.vertex_array(s.b, [(c.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes()), "2f", "p")])
        s.cr, s.dr = c.texture((w, h), 3, dtype="f2"), c.depth_renderbuffer((w, h)); s.fb = c.framebuffer([s.cr], s.dr); s.t = {}; s.sube("mundo", 0); s.zona = None; s.malla = malla
        for k, v in dict(cm=0, hm=1, cz=2, hz=3).items():
            if k in s.p: s.p[k].value = v
    def sube(s, z, u):
        C, H = (np.load(f"{CACHE}/{z}_{k}.npy", mmap_mode="r") for k in "ch"); h, w = H.shape; a = s.c.texture((w, h), 4, C.tobytes()); b = s.c.texture((w, h), 1, H.tobytes(), dtype="f2", alignment=1)
        for t in (a, b): t.build_mipmaps(); t.filter = moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR; t.repeat_x = z == "mundo"; t.repeat_y = False
        a.anisotropy = 4.; a.use(u); b.use(u + 1); s.t[u] = (a, b)
    def pon(s, z):
        if z == s.zona: return
        if 2 in s.t: [t.release() for t in s.t.pop(2)]
        s.sube(z, 2); s.zona = z
    def dibuja(s, v, nivel, mojado=200.):
        """una pasada; devuelve RGB en coma flotante (h, w, 3)"""
        w = float(np.clip((3600 - v.ancho) / 1400, 0, 1)); z = None
        if w > 0:
            z = max(ZONAS, key=lambda q: -9 if q == "mundo" else float(vec((ZONAS[q][0] + ZONAS[q][2]) / 2, (ZONAS[q][1] + ZONAS[q][3]) / 2) @ v.c)); s.pon(z)
        ex = exagera(v.ancho) / R / 1000; s.fb.use(); s.fb.clear(0, 0, 0, 1, depth=1.)
        def u(p, **k):
            for a, x in k.items():
                if a in p: p[a].value = tuple(map(float, x)) if hasattr(x, "__len__") else float(x)
        s.c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); u(s.b, ojo=v.ojo, der=v.der, arr=v.arr, f=v.f, k=v.k, asp=v.asp, dy=v.dy, rad=1 + nivel * ex); s.vb.render()
        s.c.enable(moderngl.DEPTH_TEST); e = v.der; n = np.cross(v.c, e); s.p["M"].write(v.M.T.astype("f4").tobytes()); zb = ZONAS[z][:4] if z else (0, 0, 1, 1); km = v.cap * R * 2 / s.malla
        lk = float(np.clip((v.ancho - 2500) / 6000, 0, 1)); u(s.p, C=v.c, E=e, N=n, cap=v.cap, ex=ex, nivel=nivel, wz=w, zb=zb, ojo=v.ojo, sol=norm(v.c * .75 - v.der * .45 + v.arr * .45), lodv=max(0, math.log2(km / 2.45)) if w <= 0 else max(0, math.log2(km / .5)), lk=lk, mojado=mojado)
        s.va.render(); im = np.frombuffer(s.fb.read(components=3, dtype="f2"), np.float16).reshape(s.h, s.w, 3)[::-1].astype(np.float32)
        for y, x in np.argwhere(~np.isfinite(im).all(2)): im[y, x] = np.nan_to_num(im[y, x - 3 if x > 3 else x + 3])      # el centro de la malla puede dar un píxel no válido
        return im
def exagera(ancho): return .62 * (max(ancho, 60) / 60) ** .70
if __name__ == "__main__":
    import time, cv2
    G = Globo(540, 960); o = []
    for a in [(-20, 25, 15500, 0, 0, 0), (0, 51.5, 1050, 20, 0, -44), (190, 65, 1700, 20, 0, -55), (-64, -50.5, 1500, 20, 0, -165), (-5.6, 35.9, 560, 25, 0, -310), (-30, 5, 11500, 0, 0, -3000), (142.4, 13, 2600, 15, 0, -8000), (142.4, 11.4, 420, 15, 0, -10600)]:
        t = time.time(); im = G.dibuja(Vista(*a[:5]), a[5]); print(a, round(time.time() - t, 2)); o.append(im)
    cv2.imwrite(sys.argv[1], np.clip(np.vstack([np.hstack(o[:4]), np.hstack(o[4:])])[..., ::-1] * 255, 0, 255).astype(np.uint8))
