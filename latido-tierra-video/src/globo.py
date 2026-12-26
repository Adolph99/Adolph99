"""Globo con la fotosíntesis real como luz propia. Trazado por rayos en un solo triángulo; la cámara mira siempre desde fuera."""
import os, math, numpy as np, moderngl
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cache"); R = 6371.; FOV = math.radians(24)
def norm(v): return v / np.linalg.norm(v)
def vec(lon, lat, r=1.): a, b = math.radians(lon), math.radians(lat); return np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)]) * r
class Vista:
    """lon, lat del centro; ancho del encuadre en km; incl = inclinación; (cx, cy) dónde cae el centro en pantalla, en px de 1080×1920"""
    def __init__(s, lon, lat, ancho, incl=0., cx=502., cy=720.):
        s.c = n = vec(lon, lat); e = norm(np.cross([0, 0, 1.], n)); no = np.cross(n, e); s.ancho = ancho; s.der = e; s.d = ancho / 2 / math.tan(FOV / 2) / R; t = math.radians(incl)
        s.ojo = n + (n * math.cos(t) - no * math.sin(t)) * s.d; s.f = norm(n - s.ojo); s.arr = np.cross(s.der, s.f); s.k = 1 / math.tan(FOV / 2); s.asp = 16 / 9; s.dx = cx / 540 - 1; s.dy = 1 - cy / 960
    def pantalla(s, P):
        """puntos (n,3) → px de 1080×1920 y si se ven"""
        P = np.atleast_2d(P); q = P - s.ojo; z = q @ s.f; x = (q @ s.der) * s.k / z + s.dx; y = (q @ s.arr) * s.k / z / s.asp + s.dy
        L = np.linalg.norm(q, axis=1); u = q / L[:, None]; b = u @ s.ojo; D = b * b - (s.ojo @ s.ojo - 1); vis = (D < 0) | (L < -b - np.sqrt(np.maximum(D, 0)) + 2e-3)
        return np.c_[(x + 1) * 540, (1 - y) * 960], vis
VS = "#version 330\nin vec2 p; out vec2 u; void main(){ u = p; gl_Position = vec4(p, 0., 1.); }"
FS = """#version 330
in vec2 u; layout(location=0) out vec4 o; layout(location=1) out vec4 b;
uniform sampler2D base; uniform sampler2DArray gpp; uniform vec3 ojo, der, arr, f, sol; uniform vec2 dd; uniform float k, asp, px, sem, dia, luz, respira;
uniform int np; uniform vec4 pas[12]; uniform vec3 ini[12]; uniform float todo;
const float PI = 3.14159265;
float ha(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float g1(vec2 q, vec2 x, vec2 y, float s, float e){ float a = floor(s); float w = s - a; float p = textureGrad(gpp, vec3(q, mod(a, 46.)), x * e, y * e).r, r = textureGrad(gpp, vec3(q, mod(a + 1., 46.)), x * e, y * e).r; p *= p; r *= r; return mix(p, r, w); }
float gl(vec2 q, float s, float l){ float a = floor(s); float w = s - a; float p = textureLod(gpp, vec3(q, mod(a, 46.)), l).r, r = textureLod(gpp, vec3(q, mod(a + 1., 46.)), l).r; return mix(p * p, r * r, w); }
vec3 rampa(float x){ const vec3 C[6] = vec3[](vec3(0.), vec3(.16,.010,.022), vec3(.50,.030,.045), vec3(.93,.13,.10), vec3(1.05,.42,.27), vec3(1.15,.86,.66)); const float P[6] = float[](0., .10, .30, .56, .80, 1.05);
  vec3 c = C[0]; for (int i = 0; i < 5; i++) c = mix(c, C[i + 1], clamp((x - P[i]) / (P[i + 1] - P[i]), 0., 1.)); return c; }
void main(){ vec3 q = normalize(f + der * (u.x - dd.x) / k + arr * (u.y - dd.y) * asp / k); float B = dot(q, ojo), D = dot(ojo, ojo), S = B * B - (D - 1.), x = length(ojo - q * B) - 1.;
  vec3 c = vec3(.004, .006, .013); vec3 g = q * 210.; vec3 i = floor(g), j = fract(g) - .5; float r = ha(i);
  if (r > .9968) { vec3 of = (vec3(ha(i + 7.), ha(i + 13.), ha(i + 29.)) - .5) * .5; c += vec3(.75, .85, 1.) * smoothstep(.13, 0., length(j - of)) * (r - .9968) * 150.; }
  float at = max(x, 0.); vec3 az = vec3(.13, .36, .72); c += az * (.62 * exp(-at / .010) + .17 * exp(-at / .050)) * (1. + .35 * respira); b = vec4(0.);
  float cub = clamp(.5 - x / (px * 1.0), 0., 1.);
  if (cub > 0.) { vec3 p = normalize(ojo + q * (-B - sqrt(max(S, 0.)))); vec2 t = vec2(atan(p.y, p.x) / 2. / PI + .5, .5 - asin(clamp(p.z, -1., 1.)) / PI); vec2 X = dFdx(t), Y = dFdy(t); X.x -= round(X.x); Y.x -= round(Y.x);
    float lim = 1. / 200.; X = clamp(X, -lim, lim); Y = clamp(Y, -lim, lim); vec4 z = textureGrad(base, t, X * .8, Y * .8); vec3 n = z.rgb; float ti = z.a; float L = dot(n, vec3(.3, .55, .15)); float mu = max(dot(-q, p), 0.);
    float so = dot(p, sol); vec3 mar = vec3(.020, .046, .082) + (n - vec3(.02, .09, .25)) * vec3(.10, .17, .22); vec3 osc = mix(vec3(L), n, .35) * vec3(.27, .285, .33) + vec3(.012, .014, .02); vec3 nat = pow(n, vec3(.95)) * 1.18; vec3 marN = vec3(.030, .085, .150) + (n - vec3(.02, .09, .25)) * vec3(.2, .3, .4);
    vec3 s = mix(mix(mar, osc, ti), mix(marN, nat, ti) * (.55 + .6 * max(so, 0.)), dia); s *= (.50 + .50 * pow(mu, .6)) * (.86 + .22 * so);
    float br = pow(1. - mu, 3.); s = mix(s, az * .95, br * .72);
    // la luz: dato fino + halo ancho que se derrama sobre lo de alrededor
    float v = g1(t, X, Y, sem, 1.), h1 = gl(t, sem, 3.5), h2 = gl(t, sem, 5.5); float rev = todo;
    for (int a = 0; a < np; a++) { float dn = dot(p, pas[a].xyz); vec3 pr = normalize(p - pas[a].xyz * dn); vec3 e2 = cross(pas[a].xyz, ini[a]); float an = atan(dot(pr, e2), dot(pr, ini[a])); rev = max(rev, smoothstep(.235, .215, abs(dn)) * smoothstep(pas[a].w, pas[a].w - .02, an) * step(-1.9, an)); }
    float re = clamp((L + .10) / .20, .72, 1.25); float w = .84 * v * re + .16 * h1; vec3 e = rampa(pow(max(w, 0.), .92) * 1.16) * (.62 + .38 * clamp(L * 5.5, .35, 1.7)) * smoothstep(0., .06, v + .25 * h1); e += vec3(.30, .022, .03) * h2 * .55; e *= rev * luz * (.45 + .55 * pow(mu, .5)); e *= mix(1., .55 + .45 * ti, 1.);
    s *= 1. - .55 * clamp(e.r * rev, 0., 1.); c = mix(c, s, cub); b = vec4(e * cub, 1.); }
  o = vec4(c, 1.); }"""
class Globo:
    def __init__(s, w, h):
        s.w, s.h = w, h; c = s.c = moderngl.create_standalone_context(backend="egl"); s.p = c.program(vertex_shader=VS, fragment_shader=FS); s.va = c.vertex_array(s.p, [(c.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes()), "2f", "p")])
        B = np.load(C + "/base.npy", mmap_mode="r"); G = np.load(C + "/brillo.npy", mmap_mode="r"); esc = 1 if w > 700 else 2
        if esc == 2: import cv2; B = np.vstack([cv2.resize(np.asarray(B[y:y + 2048]), (8192, 1024), interpolation=cv2.INTER_AREA) for y in range(0, 8192, 2048)])
        a = s.a = c.texture((B.shape[1], B.shape[0]), 4, B.tobytes()); g = s.g = c.texture_array((G.shape[2], G.shape[1], 46), 1, G.tobytes())
        for t in (a, g): t.build_mipmaps(); t.filter = moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR; t.repeat_x = True; t.repeat_y = False
        a.anisotropy = 4.; a.use(0); g.use(1); s.p["base"].value = 0; s.p["gpp"].value = 1; s.t = [c.texture((w, h), 3, dtype="f2") for _ in "ab"]; s.fb = c.framebuffer(s.t)
    def dibuja(s, v, sem, dia=0., luz=1., respira=0., pasadas=None, todo=0.):
        """→ fondo y brillo, (h, w, 3) en coma flotante. pasadas: [(normal, inicio, ángulo recorrido)] o None = todo encendido"""
        p = s.p
        for a, x in dict(ojo=v.ojo, der=v.der, arr=v.arr, f=v.f, sol=norm(v.c * .8 - v.der * .45 + v.arr * .4), dd=(v.dx, v.dy), k=v.k, asp=v.asp, px=2 / s.w / v.k * np.linalg.norm(v.ojo), sem=sem % 46, dia=dia, luz=luz, respira=respira, todo=1. if pasadas is None else todo).items(): p[a].value = tuple(map(float, x)) if hasattr(x, "__len__") else float(x)
        q = pasadas or []; p["np"].value = len(q); p["pas"].value = [(*map(float, q[i][0]), float(q[i][2])) if i < len(q) else (0., 0., 1., -9.) for i in range(12)]; p["ini"].value = [tuple(map(float, q[i][1])) if i < len(q) else (1., 0., 0.) for i in range(12)]
        s.fb.use(); s.va.render(); return [np.nan_to_num(np.frombuffer(t.read(), np.float16).reshape(s.h, s.w, 3)[::-1].astype(np.float32)) for t in s.t]
if __name__ == "__main__":
    import sys, time, cv2
    G = Globo(540, 960); o = []
    for a in [((-85, 22, 17150), 2), ((-85, 22, 17150), 23), ((30, 45, 17150), 14), ((30, 45, 17150), 23), ((-82, 18, 11000), 23.5), ((-62, -5, 5200, 25), 23), ((-20, -20, 17150), 2), ((-62, -5, 5200, 25), 23, 1., 0.)]:
        t = time.time(); b, e = G.dibuja(Vista(*a[0]), a[1], *a[2:]); print(a, round(time.time() - t, 2)); e2 = e + .55 * cv2.GaussianBlur(e, (0, 0), 7) + .35 * cv2.GaussianBlur(e, (0, 0), 24); o.append(b + e2)
    im = np.vstack([np.hstack(o[:4]), np.hstack(o[4:])]); cv2.imwrite(sys.argv[1], (255 * np.clip(1 - np.exp(-1.35 * np.clip(im, 0, None)), 0, 1) ** .92)[..., ::-1].astype(np.uint8))
