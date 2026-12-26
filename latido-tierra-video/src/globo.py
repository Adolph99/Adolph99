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
uniform int np; uniform vec4 pas[12]; uniform vec3 ini[12]; uniform float todo; uniform sampler2D gas; uniform vec4 zg; uniform float kg, ter, verde; uniform sampler2D rel, ciu;
const float PI = 3.14159265;
float ha(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float g1(vec2 q, vec2 x, vec2 y, float s, float e){ float a = floor(s); float w = s - a; float p = textureGrad(gpp, vec3(q, mod(a, 46.)), x * e, y * e).r, r = textureGrad(gpp, vec3(q, mod(a + 1., 46.)), x * e, y * e).r; p *= p; r *= r; return mix(p, r, w); }
float gl(vec2 q, float s, float l){ float a = floor(s); float w = s - a; float p = textureLod(gpp, vec3(q, mod(a, 46.)), l).r, r = textureLod(gpp, vec3(q, mod(a + 1., 46.)), l).r; return mix(p * p, r * r, w); }
vec3 rampa(float x){ const vec3 C[6] = vec3[](vec3(0.), vec3(.16,.010,.022), vec3(.50,.030,.045), vec3(.93,.13,.10), vec3(1.05,.42,.27), vec3(1.15,.86,.66)); const float P[6] = float[](0., .10, .30, .56, .80, 1.05);
  vec3 c = C[0]; for (int i = 0; i < 5; i++) c = mix(c, C[i + 1], clamp((x - P[i]) / (P[i + 1] - P[i]), 0., 1.)); return c; }
vec3 rverde(float x){ const vec3 C[6] = vec3[](vec3(0.), vec3(.008,.055,.030), vec3(.020,.21,.085), vec3(.10,.60,.17), vec3(.50,.98,.30), vec3(1.02,1.12,.66)); const float P[6] = float[](0., .10, .30, .56, .80, 1.05);
  vec3 c = C[0]; for (int i = 0; i < 5; i++) c = mix(c, C[i + 1], clamp((x - P[i]) / (P[i + 1] - P[i]), 0., 1.)); return c; }
vec3 rgas(float x){ const vec3 C[6] = vec3[](vec3(.10,.012,.030), vec3(.30,.020,.040), vec3(.78,.055,.070), vec3(1.05,.20,.16), vec3(1.10,.55,.44), vec3(1.15,.95,.86)); const float P[6] = float[](0., .14, .36, .60, .82, 1.);
  vec3 c = C[0]; for (int i = 0; i < 5; i++) c = mix(c, C[i + 1], clamp((x - P[i]) / (P[i + 1] - P[i]), 0., 1.)); return c; }
float fg(vec2 g, float l){ vec2 z = (g - zg.xy) / (zg.zw - zg.xy); z.y = 1. - z.y; vec2 b = smoothstep(vec2(0.), vec2(.05), z) * smoothstep(vec2(0.), vec2(.05), 1. - z); return textureLod(gas, z, l).r * b.x * b.y; }
void main(){ vec3 q = normalize(f + der * (u.x - dd.x) / k + arr * (u.y - dd.y) * asp / k); float B = dot(q, ojo), D = dot(ojo, ojo), S = B * B - (D - 1.), x = length(ojo - q * B) - 1.;
  vec3 c = vec3(.004, .006, .013); vec3 g = q * 210.; vec3 i = floor(g), j = fract(g) - .5; float r = ha(i);
  if (r > .9968) { vec3 of = (vec3(ha(i + 7.), ha(i + 13.), ha(i + 29.)) - .5) * .5; c += vec3(.75, .85, 1.) * smoothstep(.13, 0., length(j - of)) * (r - .9968) * 150.; }
  float at = max(x, 0.); vec3 az = vec3(.13, .36, .72); b = vec4(0.); vec3 pl = normalize(ojo - q * B); float ls = dot(pl, sol);
  { float dd2 = smoothstep(-.55, .50, ls); vec3 ca = mix(vec3(.24, .17, .22), az, smoothstep(-.42, .12, ls)); c += ca * (.62 * exp(-at / .009) + .15 * exp(-at / .034)) * (.12 + 1.02 * dd2) * (1. + .35 * respira); c += az * .20 * exp(-at / .13) * pow(max(ls, 0.), 2.); }
  float cub = clamp(.5 - x / (px * 1.0), 0., 1.);
  if (cub > 0.) { vec3 p = normalize(ojo + q * (-B - sqrt(max(S, 0.)))); vec2 t = vec2(atan(p.y, p.x) / 2. / PI + .5, .5 - asin(clamp(p.z, -1., 1.)) / PI); vec2 X = dFdx(t), Y = dFdy(t); X.x -= round(X.x); Y.x -= round(Y.x);
    float lim = 1. / 200.; X = clamp(X, -lim, lim); Y = clamp(Y, -lim, lim); vec4 z = textureGrad(base, t, X * .8, Y * .8); vec3 n = z.rgb; float ti = z.a; float L = dot(n, vec3(.3, .55, .15)); float mu = max(dot(-q, p), 0.);
    // ---- terreno: normal real, sol con penumbra, sombra que proyectan las montañas, cielo
    vec3 E = normalize(vec3(-p.y, p.x, 1e-5)), N = cross(p, E); float cl = max(length(p.xy), .12); float so = dot(p, sol); vec4 r4 = textureGrad(rel, t, X, Y); vec2 pe = r4.xy * 2. - 1.; pe = sign(pe) * pe * pe * 2.5 * mix(.35, 1., ti); vec3 nn = normalize(p - E * pe.x - N * pe.y);
    vec3 TS = sol - p * so; float ts = max(length(TS), 1e-3); vec2 su = vec2(dot(TS, E), dot(TS, N)) / ts; float lr = max(0., log2(max(length(X) * 8192., length(Y) * 4096.))); float sh = 1.;
    if (so > -.05 && ti > .02) { float h0 = r4.z * r4.z * .0150, tg = max(so, .02) / ts; for (int a = 1; a <= 10; a++) { float d = .0011 * float(a) * (1. + .16 * float(a)); vec2 o2 = d * su / vec2(cl * 2. * PI, -PI); float h = textureLod(rel, t + o2, lr).z; h = h * h * .0150; sh = min(sh, 1. - clamp((h - h0 - d * tg - .0002) * 1100., 0., 1.)); } }
    float de = smoothstep(-.16, .26, so); float df = clamp(dot(nn, sol) * 1.05 + .10, 0., 1.35) * de; float oc = mix(1., clamp(.45 + 1.1 * r4.w, .35, 1.3), ti); vec3 cs = mix(vec3(1.30, .58, .30), vec3(1.14, 1.05, .94), smoothstep(-.02, .42, so));
    vec3 cie = vec3(.62, .80, 1.12) * mix(mix(.22, .10, ter), .38, smoothstep(-.25, .5, so)) * oc * (.75 + .25 * dot(nn, p));
    // sombra del gas y su posición
    vec2 gg = degrees(vec2(atan(p.y, p.x), asin(clamp(p.z, -1., 1.)))); float lg = max(0., log2(max(length(X) * 3600., length(Y) * 1800.))); vec2 sg = su / vec2(cl, 1.); float sgas = 1.; if (kg > 0.) sgas = 1. - .72 * kg * smoothstep(.06, .55, fg(gg + sg * 1.5, lg + 1.6));
    vec3 luzs = cs * df * mix(.30, 1., sh) * sgas * 1.12 + cie; float rl = clamp(1. + dot(nn - p, sol + p * .3) * 1.5, .55, 1.5);
    vec3 mar = vec3(.020, .046, .082) + (n - vec3(.02, .09, .25)) * vec3(.10, .17, .22); vec3 osc = mix(vec3(L), n, .35) * vec3(.31, .325, .37) + vec3(.012, .014, .02); vec3 nat = pow(n, vec3(1.02)) * 1.42; nat = mix(nat, vec3(.030, .105, .175), smoothstep(.075, .045, L) * step(n.g, n.b + .012)); vec3 marN = vec3(.030, .085, .150) + (n - vec3(.02, .09, .25)) * vec3(.2, .3, .4);
    mar = max(mar, vec3(.012, .030, .055)); marN = max(marN, vec3(.020, .065, .115));
    vec3 s = mix(mix(mar, osc, ti), mix(marN, nat, ti), dia) * luzs; if (kg > 0.) s = mix(s, s * vec3(1.75, .56, .54) + vec3(.040, .004, .010) * (.4 + .9 * de), .75 * kg * (1. - .5 * ter));
    vec3 hv = normalize(sol - q); float es = max(dot(p, hv), 0.); s += cs * (.040 * pow(es, 200.) + .030 * pow(es, 22.)) * (1. - ti) * de * sgas * vec3(.75, .88, 1.);
    // ---- la fotosíntesis: dato fino + halo; el halo alumbra las laderas que lo miran
    float rev = todo; for (int a = 0; a < np; a++) { float dn = dot(p, pas[a].xyz); vec3 pr = normalize(p - pas[a].xyz * dn); vec3 e2 = cross(pas[a].xyz, ini[a]); float an = atan(dot(pr, e2), dot(pr, ini[a])); rev = max(rev, smoothstep(.235, .215, abs(dn)) * smoothstep(pas[a].w, pas[a].w - .02, an) * step(-1.9, an)); }
    vec3 e = vec3(0.);
    if (luz > 0.) { float v = g1(t, X, Y, sem, 1.), h1 = gl(t, sem, 3.5), h2 = gl(t, sem, 5.5); vec2 gr = vec2(gl(t + vec2(.005, 0.), sem, 4.5) - gl(t - vec2(.005, 0.), sem, 4.5), gl(t - vec2(0., .01), sem, 4.5) - gl(t + vec2(0., .01), sem, 4.5)); float la = clamp(1. - dot(pe, gr) * 9., .35, 2.2);
      float re = clamp((L + .10) / .20, .72, 1.25); float w = .84 * v * re + .16 * h1; float xx = pow(max(w, 0.), 1.02) * mix(1.10, 1.0, verde); e = mix(rampa(xx), rverde(xx), verde) * (.62 + .38 * clamp(L * 5.5, .35, 1.7)) * smoothstep(0., .06, v + .25 * h1) * mix(1., rl * mix(.80, 1.10, de) * mix(.72, 1., sh), .85) * mix(1., clamp(oc, .6, 1.15), .7);
      e += mix(vec3(.30, .022, .03), vec3(.03, .20, .07), verde) * h2 * .70 * la * mix(.6, 1., ti); e *= mix(1., .84, verde) * rev * luz * (.40 + .60 * pow(mu, .55)) * mix(1., .55 + .45 * ti, 1.); s *= 1. - .55 * clamp(max(e.r, e.g) * rev, 0., 1.); }
    // ---- ciudades de noche (Black Marble)
    if (ter > 0.) { float cy = textureGrad(ciu, t, X, Y).r; e += vec3(1., .66, .32) * cy * cy * .75 * ter * (1. - smoothstep(-.14, .04, so)); }
    // ---- el CO₂: capa con volumen; cada punto recibe el sol que deja pasar el gas que tiene delante
    if (kg > 0.) { float a4 = fg(gg, lg + 3.6); vec2 ga = vec2(fg(gg + vec2(1.4 / cl, 0.), lg + 3.) - fg(gg - vec2(1.4 / cl, 0.), lg + 3.), fg(gg + vec2(0., 1.4), lg + 3.) - fg(gg - vec2(0., 1.4), lg + 3.)); s += vec3(.62, .060, .055) * a4 * .42 * kg * clamp(1. - dot(pe, ga) * 3., .4, 2.) * oc;
      if (a4 > .002) { vec3 vt = -q - p * mu; vec2 of = degrees(vec2(dot(vt, E) / cl, dot(vt, N)) / max(mu, .28)) * .020; const int NP = 12; float T = 1.; vec3 A = vec3(0.), G = vec3(0.); float ji = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))));
        for (int a = NP - 1; a >= 0; a--) { float zz = (float(a) + ji) / float(NP); vec2 g2 = gg + of * zz; float d = fg(g2, lg); float de2 = smoothstep(zz * .80 + .02, zz * .80 + .42, d); if (de2 < .004) continue; float al = 1. - exp(-de2 * 5.2 / float(NP) * 2.2); float s1 = fg(g2 + sg * .45, lg + .5), s2 = fg(g2 + sg * 1.3, lg + 1.2); float som = exp(-1.1 * max(s1 - zz * .80 - .10, 0.) - 2.0 * max(s2 - zz * .80 - .25, 0.));
          vec3 co = rgas(pow(d, .90) * .96); A += T * al * co * (.16 + cs * .80 * som * de + vec3(.10, .11, .16) * de) * mix(.62, 1.1, zz); G += T * al * co * mix(.26, .62, zz) * mix(.55, 1., som) * mix(1.12, .80, de); T *= 1. - al; if (T < .02) break; }
        s = s * mix(1., T, .95 * kg) + A * .62 * kg * (.45 + .55 * mu); e = e * mix(1., T, kg) + G * .86 * kg * (.5 + .5 * pow(mu, .5)); } }
    float br = pow(1. - mu, 3.2); vec3 cb = mix(vec3(.40, .22, .20), az * 1.05, smoothstep(-.18, .28, so)); s = mix(s, cb, br * .80 * (.12 + .88 * smoothstep(-.35, .40, so))); s += mix(az, vec3(.30, .16, .28), .7 * kg * (1. - ter)) * .045 * smoothstep(-.1, .6, so) * (1. - mu * .5); c = mix(c, s, cub); b = vec4(e * cub, 1.); }
  o = vec4(c, 1.); }"""
class Globo:
    def __init__(s, w, h):
        s.w, s.h = w, h; c = s.c = moderngl.create_standalone_context(backend="egl"); s.p = c.program(vertex_shader=VS, fragment_shader=FS); s.va = c.vertex_array(s.p, [(c.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes()), "2f", "p")])
        B = np.load(C + "/base.npy", mmap_mode="r"); G = np.load(C + "/brillo.npy", mmap_mode="r"); esc = 1 if w > 700 else 2
        if esc == 2: import cv2; B = np.vstack([cv2.resize(np.asarray(B[y:y + 2048]), (8192, 1024), interpolation=cv2.INTER_AREA) for y in range(0, 8192, 2048)])
        E = np.load(C + "/relieve3d.npy"); K = np.load(C + "/ciudades.npy"); s.re, s.ci = c.texture((E.shape[1], E.shape[0]), 4, E.tobytes()), c.texture((K.shape[1], K.shape[0]), 1, K.tobytes())
        for i, q in ((3, s.re), (4, s.ci)): q.build_mipmaps(); q.filter = moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR; q.repeat_x = True; q.repeat_y = False; q.use(i)
        a = s.a = c.texture((B.shape[1], B.shape[0]), 4, B.tobytes()); g = s.g = c.texture_array((G.shape[2], G.shape[1], 46), 1, G.tobytes())
        for t in (a, g): t.build_mipmaps(); t.filter = moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR; t.repeat_x = True; t.repeat_y = False
        a.anisotropy = 4.; a.use(0); g.use(1); s.gt = c.texture((1600, 1460), 1, alignment=1); s.gt.filter = moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR; s.gt.repeat_x = s.gt.repeat_y = False; s.p["gas"].value = 2; s.p["rel"].value = 3; s.p["ciu"].value = 4; s.p["zg"].value = (-170., -62., -10., 84.); s.p["base"].value = 0; s.p["gpp"].value = 1; s.t = [c.texture((w, h), 3, dtype="f2") for _ in "ab"]; s.fb = c.framebuffer(s.t)
    def foco(s, v): return norm(v.c * .52 + v.der * .60 + v.arr * .52)      # sol del estudio: arriba a la derecha
    def dibuja(s, v, sem, dia=0., luz=1., respira=0., pasadas=None, todo=0., gas=None, kg=0., astro=None, ter=0., verde=0.):
        """→ fondo y brillo, (h, w, 3) en coma flotante. pasadas: [(normal, inicio, ángulo recorrido)] o None = todo encendido"""
        p = s.p
        for a, x in dict(ojo=v.ojo, der=v.der, arr=v.arr, f=v.f, sol=norm(s.foco(v) * (1 - ter) + (astro if astro is not None else v.c) * ter), dd=(v.dx, v.dy), k=v.k, asp=v.asp, px=2 / s.w / v.k * np.linalg.norm(v.ojo), sem=sem % 46, dia=dia, luz=luz, respira=respira, todo=1. if pasadas is None else todo).items(): p[a].value = tuple(map(float, x)) if hasattr(x, "__len__") else float(x)
        q = pasadas or []; p["np"].value = len(q); p["pas"].value = [(*map(float, q[i][0]), float(q[i][2])) if i < len(q) else (0., 0., 1., -9.) for i in range(12)]; p["ini"].value = [tuple(map(float, q[i][1])) if i < len(q) else (1., 0., 0.) for i in range(12)]
        if gas is not None: s.gt.write(gas.tobytes()); s.gt.build_mipmaps(); s.gt.use(2)
        for a, x in dict(kg=kg if gas is not None else 0., ter=ter, verde=verde).items(): p[a].value = float(x)
        s.fb.use(); s.va.render(); return [np.nan_to_num(np.frombuffer(t.read(), np.float16).reshape(s.h, s.w, 3)[::-1].astype(np.float32)) for t in s.t]
if __name__ == "__main__":
    import sys, time, cv2
    G = Globo(540, 960); o = []
    for a in [((-85, 22, 17150), 2), ((-85, 22, 17150), 23), ((30, 45, 17150), 14), ((30, 45, 17150), 23), ((-82, 18, 11000), 23.5), ((-62, -5, 5200, 25), 23), ((-20, -20, 17150), 2), ((-62, -5, 5200, 25), 23, 1., 0.)]:
        t = time.time(); b, e = G.dibuja(Vista(*a[0]), a[1], *a[2:]); print(a, round(time.time() - t, 2)); e2 = e + .55 * cv2.GaussianBlur(e, (0, 0), 7) + .35 * cv2.GaussianBlur(e, (0, 0), 24); o.append(b + e2)
    im = np.vstack([np.hstack(o[:4]), np.hstack(o[4:])]); cv2.imwrite(sys.argv[1], (255 * np.clip(1 - np.exp(-1.35 * np.clip(im, 0, None)), 0, 1) ** .92)[..., ::-1].astype(np.uint8))
