"""Cámara, tiempos y contenido de la parte 3. t = segundo de la voz (el vídeo empieza OFF segundos antes).
Los países no se iluminan: solo se dibuja su límite. Todo lo importante va entre x 86-918 e y 346-1344 (de 1080x1920)."""
from motor import *
OFF = .7; DT = json.load(open(f"{RAIZ}/datos/trazos.json")); MAYAS, VOLC = DT["mayas"], DT["volcanes"]
CA = "GTM BLZ SLV HND NIC CRI PAN".split(); PALIDO = (.74, .80, .95); VERDE = (.62, .95, .66)
# ---------- ritmo ----------
def _ritmo():
    """cámara y escenas se marcaron sobre una primera toma de la voz (datos/tiempos_guia.json); esta curva suave las lleva al ritmo de la toma definitiva"""
    import difflib; from scipy.interpolate import UnivariateSpline
    A, B = (json.load(open(f"{RAIZ}/{q}")) for q in ("datos/tiempos_guia.json", "datos/palabras_cuerpo.json")); n = lambda P: [q["p"].strip(".,;:¿?").lower() for q in P]; g, v = [], []
    for a, b, l in difflib.SequenceMatcher(None, n(A), n(B), autojunk=False).get_matching_blocks():
        for i in range(l): g.append(A[a + i]["a"]); v.append(B[b + i]["a"])
    v, g = np.array(v), np.array(g); k = np.r_[True, np.diff(v) > .02]; v, g = v[k], g[k]; f = UnivariateSpline(v, g - v, k=3, s=len(v) * .075 ** 2); x = np.arange(v[0], v[-1], .05); return x, x + f(x), v, g
RX, RY, _RV, _RG = _ritmo()
def _g(t): return RY[0] + t - RX[0] if t < RX[0] else RY[-1] + t - RX[-1] if t > RX[-1] else float(np.interp(t, RX, RY))
def _pero(P): return next(i for i in range(len(P)) if P[i]["p"] == "Pero" and P[i + 1]["p"] == "antes")
VOZ, CUERPO = (json.load(open(f"{RAIZ}/{q}")) for q in ("publicar/palabras.json", "datos/palabras_cuerpo.json")); IG = _pero(VOZ)
DELTA = round((VOZ[IG]["a"] - CUERPO[_pero(CUERPO)]["a"]) * 60) / 60; DUR = round((176. + DELTA) * 10) / 10      # cuánto se retrasa el cuerpo del vídeo por el gancho nuevo
def guia(t): return _g(t - DELTA)
def dice(frase, fin=False):
    """segundo (en tiempo de guía) en que el gancho dice esa frase, o en que la termina"""
    F = frase.split(); n = [q["p"].strip(".,;:¿?…") for q in VOZ[:IG]]; i = next(i for i in range(len(n)) if n[i:i + len(F)] == F); return guia(VOZ[i + len(F) - 1]["b"] if fin else VOZ[i]["a"])
Z1, Z2, Z3, Z4 = dice("En esta zona"), dice("En esta se"), dice("Y en esta"), dice("Qué les")
CAM = Cam([(dice("No mires") - 2, -83.2, 12.6, 21.5), (dice("está en lo"), -83.3, 12.4, 19.6), (Z1 + .75, -85.3, 11.75, 6.6), (Z2 - .1, -85.3, 11.7, 5.8), (Z2 + 1.0, -77.35, 8.1, 6.8), (Z3 - .1, -77.3, 8.05, 6.0), (Z3 + 1.2, -89.7, 18.1, 9.6), (Z4 + .5, -89.8, 17.9, 8.4), (12.6, -84.1, 11.7, 20), (13.8, -84.1, 11.7, 19.6),
 (17.3, -69.07, -24.35, 3.2), (20.8, -69.07, -24.245, .62), (22.7, -69.07, -24.26, .72), (25.9, -76.0, 6.6, 11.5), (28.6, -77.5, 7.9, 5.6), (30.6, -77.4, 7.75, 5.4), (35.9, -77.25, 7.95, 3.6),
 (37.5, -79.7, 8.1, 8.6), (39.0, -79.75, 9.0, 1.75), (47.2, -79.72, 9.0, 1.5), (48.9, -84.0, 9.35, 5.4), (50.2, -84.0, 9.35, 5.2), (52.0, -84.03, 9.95, 1.9), (54.5, -84.03, 9.97, 1.65),
 (56.4, -85.2, 12.3, 7.4), (58.0, -85.1, 11.3, 4.0), (62.5, -84.55, 11.1, 3.4), (64.2, -85.57, 11.47, 1.05), (67.3, -85.57, 11.47, .82), (69.3, -84.1, 11.7, 20), (79.9, -84.1, 11.9, 18.6),
 (82.1, -84.3, 13.9, 6.2), (89.1, -84.6, 14.2, 6.0), (90.9, -86.2, 14.2, 8.6), (92.6, -87.15, 14.0, 2.6), (93.6, -87.15, 14.0, 2.4), (95.7, -87.98, 15.45, 2.5), (98.2, -87.98, 15.47, 2.2),
 (99.6, -88.85, 13.45, 3.7), (105.6, -88.85, 13.45, 3.2), (107.0, -87.7, 14.1, 9.0), (108.6, -87.7, 14.1, 8.8), (110.0, -90.1, 15.4, 6.0), (111.6, -90.5, 14.55, 1.9), (113.4, -90.5, 14.55, 1.75),
 (115.6, -89.9, 16.8, 4.6), (117.2, -89.75, 17.05, 3.0), (118.8, -89.75, 17.05, 2.8), (124.3, -89.75, 17.05, 2.6), (126.8, -89.5, 19.15, 8.8), (138.8, -89.5, 18.7, 7.9), (141.6, -90.2, 15.2, 6.0), (144.4, -91.25, 14.75, 2.0), (146.0, -91.25, 14.75, 1.85),
 (148.0, -88.45, 16.9, 4.4), (150.8, -88.4, 16.9, 4.1), (152.4, -88.1, 17.3, 2.7), (154.4, -88.2, 17.3, 2.3), (156.6, -88.55, 17.28, 1.45), (158.2, -88.6, 17.26, 1.25), (161.0, -71.2, 18.3, 9.4), (169., -71.2, 18.4, 8.2)])
def suave(P, n=12):
    """curva Catmull-Rom por los puntos"""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); r = []
    for i in range(1, len(Q) - 2):
        for u in np.linspace(0, 1, n, endpoint=False): r.append(.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * u + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * u * u + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * u ** 3))
    return np.array(r + [P[-1]])
CANAL, RIO = suave(DT["canal"], 4), np.array(DT["rio"]); LAGO = [np.array(q) for q in DT["lago"]]; NORTE, SUR_ = np.array(DT["norte"]), np.array(DT["sur"])
TIBURON = np.vstack([RIO, suave([RIO[-1], (-85.0, 11.22), (-85.25, 11.42)])[1:]])
AVION = suave([(-86.79, 15.76), (-85.9, 16.02), (-84.8, 15.86), (-83.79, 15.29)]); HATTIE = suave([(-86.2, 18.0), (-87.0, 17.72), (-87.7, 17.5), (-88.2, 17.35)])
PACIFICO = [(-92.0, 15.0), (-91.0, 14.6), (-90.0, 14.2), (-89.0, 13.7), (-88.0, 13.5), (-87.0, 12.8), (-86.2, 12.1), (-85.5, 11.0), (-84.6, 10.1), (-83.6, 9.5), (-82.4, 8.6), (-81.0, 8.2), (-79.8, 8.8)]
CARIBE = [(-89.0, 16.0), (-86.5, 15.4), (-84.9, 15.2), (-84.1, 14.3), (-84.1, 13.2), (-84.2, 12.1), (-83.9, 11.0), (-83.2, 10.0), (-82.0, 9.0)]
COSTA = [(-88.3, 18.0), (-88.35, 17.0), (-88.7, 16.0), (-87.8, 15.85), (-86.5, 15.8), (-85.2, 15.95), (-84.0, 15.6), (-83.2, 15.0), (-83.4, 14.0), (-83.55, 13.0), (-83.7, 12.0), (-83.7, 11.0)]; COSTA = suave(COSTA, 5)
AV = np.array([(0, -30), (4, -20), (5, -8), (30, 8), (30, 13), (5, 6), (3.5, 20), (11, 27), (11, 31), (0, 28), (-11, 31), (-11, 27), (-3.5, 20), (-5, 6), (-30, 13), (-30, 8), (-5, -8), (-4, -20)], float)
def _ciclon(n=512):
    """nubes de un huracán visto desde arriba: brazos en espiral deshilachados y ojo; premultiplicado"""
    y, x = np.mgrid[:n, :n].astype(np.float32); x, y = (x - n / 2) / (n / 2), (n / 2 - y) / (n / 2); r = np.hypot(x, y) + 1e-4; th = np.arctan2(y, x); g = np.random.default_rng(61); ru = np.zeros((n, n), np.float32)
    for m, w in ((8, .4), (16, .3), (32, .2), (64, .1)): u = cv2.resize(g.random((m * 2, m), np.float32), (512, 512), interpolation=cv2.INTER_CUBIC); u = np.hstack([u, u[:, :1]]); ph = (th + 2.6 * np.log(r)) % (2 * np.pi) / (2 * np.pi) * 512; ru += w * cv2.remap(u, ph.astype(np.float32), np.clip(r * 511, 0, 511).astype(np.float32), cv2.INTER_LINEAR)
    br = .5 + .5 * np.cos(2 * (th + 2.6 * np.log(r)) + 2.2 * (ru - .5)); den = np.clip(np.exp(-(r / .30) ** 2) * 1.15 + br ** 1.5 * np.exp(-(r / .58) ** 2) * 1.05, 0, 1) * (.45 + 1.0 * ru) * np.clip((1 - r) / .25, 0, 1); den *= np.clip((r - .028) / .035, 0, 1); den = np.clip(G(den, 1.2), 0, .97); lu = .62 + .38 * np.clip(ru * 1.5 - .1, 0, 1); return np.dstack([den * lu * .90, den * lu * .95, den * lu, den]).astype(np.float32)
CICLON = _ciclon()
@functools.lru_cache(256)
def sprite_avion(ang, k):
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang)); q = AV @ np.array([[c, s_], [-s_, c]]) * k * ESC; m = int(38 * k * ESC) + 4; z = np.zeros((2 * m, 2 * m), np.uint8); cv2.fillPoly(z, [np.round((q + m) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); z = z.astype(np.float32) / 255; b = np.clip(G(z, 4 * ESC), 0, 1) * .7; return np.dstack([np.repeat(z[..., None], 3, 2), z + b * (1 - z)]).astype(np.float32)
def avion(f, c, ang, a, k=1.): im = sprite_avion(round(ang / 3) * 3, k); f.sprite(im, c[0], c[1], a)
def txt(f, s, lon, lat, a, tam=40, col=BLANCO, dy=0, peso=800):
    if a > .003: f.sprite(sprite_txt(s, tam * 1.18, col, peso), *(f.v.ll(lon, lat)[0] + [0, dy * ESC]), a)
TRES = ((-85.35, 11.55), (-77.3, 8.0), (-89.9, 17.15))
def gancho(f, t, L):
    """«No mires las luces»: se atenúan y quedan marcadas las tres zonas oscuras que el vídeo explica después"""
    ini = dice("No mires"); a = vis(t, ini - 1.2, dice("Lo más") + .5, .5); f.sprite(sprite_txt("Centroamérica de noche", 66, BLANCO), W / 2, H * .205, a); f.sprite(sprite_txt("Parte 3", 54, ORO), W / 2, H * .205 + 66 * ESC, a)
    x = dice("luces"); f.gana = 1 - .72 * ss(t, x + .1, x + .9) * (1 - ss(t, dice("recorriendo") - .4, dice("recorriendo") + .8)); m = dice("inquietante")
    for i, (lo, la) in enumerate(TRES): f.aro(lo, la, 62, vis(t, m + .22 * i, Z1 + .25, .4), pulso=m + .22 * i)
    # el lago
    f.aro(-85.35, 11.5, 235, vis(t, Z1 + .25, Z2 + .35, .4), pulso=Z1 + .3); k = dice("tiburones"); a = vis(t, k - .3, Z2 + .3, .4); f.trazo(np.vstack([LAGO[0], LAGO[0][:1]]), a * .7, 1.8, CIAN, ss(t, k - .3, k + .7), brillo=.6)
    # la carretera
    if Z2 - .2 < t < Z3 + .8:
        k = dice("corta"); L("PAN", Z2 + .1, Z3 + .4, .5, col=PALIDO, k=.55); L("COL", Z2 + .1, Z3 + .4, .5, col=PALIDO, k=.55); a = vis(t, Z2 + .3, Z3 + .4, .4)
        f.trazo(SUR_[::-1], a, 5., ORO, ss(t, Z2 + .3, k + .7), brillo=1.); f.trazo(NORTE, a, 5., ORO, ss(t, Z2 + .3, k + .7), brillo=1.) if NORTE[0][0] < NORTE[-1][0] else f.trazo(NORTE[::-1], a, 5., ORO, ss(t, Z2 + .3, k + .7), brillo=1.)
        f.trazo([SUR_[0], NORTE[-1]], a, 4.5, ROJO, ss(t, k + .6, k + 1.4), guion=13, brillo=.9)
    # las ciudades mayas se encienden y se apagan
    k, q = dice("vivían"), dice("hasta"); e = dice("apagaron", True)
    for i, c in enumerate(MAYAS):
        n = i * 7 % 25 / 25; a = ss(t, k - .1 + 1.0 * n, k + .3 + 1.0 * n) * (1 - ss(t, q + .3 + (e - q - .5) * n, q + .7 + (e - q - .5) * n))
        if a > .003: p = f.v.ll(*MAYAS[c])[0]; f.disco(p, 30, a * .10, ORO); f.disco(p, 17, a * .25, ORO); f.disco(p, 8, a, (1., .88, .50))
    f.aro(-90.0, 17.15, 190, vis(t, Z4 - .3, dice("recorriendo") + .3, .5), pulso=Z4 - .2)
def pinta(f, t):
    v = f.v; g = v.w * 360; L = lambda c, a, b, d=.8, tz=None, col=ORO, k=1.: f.limite(c, vis(t, a, b, d) * k, 1. if tz is None else ss(t, a, a + tz), col)
    if t < 13: gancho(f, t, L)
    if 10.5 < t < 15.2: [L(c, 11.2 + .16 * i, 14.4, .7, 1.4) for i, c in enumerate(CA)]
    # Atacama
    if 15 < t < 24.5:
        r = min(1.5, .95 * g) * ss(t, 17.9, 19.2); z = 1 - ss(t, 21.3, 22.5)
        if r > .01 and z > 0: f.amanece(f.onda(-69.07, -24.27, r, .35 + r * .8) * ss(r, 0, .30) * z)
        f.aro(-69.07, -24.27, 120, vis(t, 16.6, 18.4, .4), pulso=16.7); txt(f, "Mina Escondida", -69.07, -24.27, vis(t, 18.9, 22.2), 58, dy=-330); txt(f, "Chile", -69.07, -24.27, vis(t, 18.9, 22.2), 42, ORO, -272)
    # Darién: la carretera se dibuja y se corta
    if 24.4 < t < 37.6:
        L("PAN", 27.6, 37.4, .8, col=PALIDO, k=.55); L("COL", 25.2, 36.6, .8, col=PALIDO, k=.55)
        a = vis(t, 29.5, 36.7, .5); f.trazo(SUR_[::-1], a, 5., ORO, ss(t, 29.6, 31.6), brillo=1.); f.trazo(NORTE[::-1], a, 5., ORO, ss(t, 31.0, 33.0), brillo=1.)
        b = vis(t, 32.9, 36.7, .5); f.trazo([SUR_[0], NORTE[-1]], b, 4.5, ROJO, ss(t, 33.0, 34.6), guion=13, brillo=.9)
        f.rotulo("Yaviza", *NORTE[-1], -58, -62, b, tam=42); f.rotulo("Turbo", *SUR_[0], 62, -50, b, tam=42)
    # Panamá
    if 36 < t < 48.4:
        L("PAN", 36.7, 39.2, .6, 1.2); f.rotulo("Colón", -79.8986, 9.3572, 96, -40, vis(t, 38.6, 47.3), tam=46); f.rotulo("Ciudad de Panamá", -79.535, 8.965, 0, 165, vis(t, 38.9, 41.8, .4), tam=44)
        a = vis(t, 40.2, 47.4, .5); f.trazo(CANAL, a * .85, 4.5, CIAN, ss(t, 40.2, 41.6), brillo=1.2)
        h = ss(t, 42.6, 44.7)
        if h > 0: f.disco(corta(v.ll(CANAL[:, 0], CANAL[:, 1]), 0, max(h, .004))[-1], 10, vis(t, 42.5, 47.4, .4), BLANCO)
        p, q = v.ll(*CANAL[0])[0], v.ll(*CANAL[-1])[0]; y = q[1] + 62 * ESC; a = vis(t, 44.9, 47.4, .4)
        if a > 0:
            for x, y0 in ((p[0], p[1]), (q[0], q[1])): f.lineas.append((np.array([[x, y0 + 14 * ESC], [x, y]]), round(a * .5, 2), 2.2, BLANCO, 0., 7, 0))
            u = ss(t, 45.8, 47.0); x = p[0] + (q[0] - p[0]) * u; f.lineas.append((np.array([[p[0], y], [max(x, p[0] + 1), y]]), a, 5., ORO, .8, None, 0)); f.lineas.append((np.array([[x - 15 * ESC, y - 13 * ESC], [x, y], [x - 15 * ESC, y + 13 * ESC]]), a * min(1, u * 5), 5., ORO, .8, None, 0))
            f.sprite(sprite_txt("Oeste", 54, PALIDO), p[0] - 82 * ESC, y, a); f.sprite(sprite_txt("Este", 58, ORO), q[0] + 72 * ESC, y, a * ss(t, 46.5, 47.0))
    # Costa Rica
    if 47 < t < 56:
        L("CRI", 47.8, 51.3, .6, 1.3); f.rotulo("San José", -84.08, 9.93, -64, 92, vis(t, 51.2, 54.6), tam=46)
        for i, (n, k) in enumerate((("Poás", "Poás Volcano"), ("Barva", "Barva Volcano"), ("Irazú", "Irazú Volcano"), ("Turrialba", "Turrialba Volcano"))): a = vis(t, 53.0 + .15 * i, 54.9, .3); f.volcan(*VOLC[k], a, 20); txt(f, n, *VOLC[k], a, 38, dy=-46 if n != "Irazú" else 48)
    # Nicaragua: el lago
    if 54.5 < t < 69:
        L("NIC", 55.3, 59.0, .7, 1.4); r = 3.3 * ss(t, 57.3, 59.0); z = 1 - ss(t, 62.5, 63.7)
        if r > .02 and z > 0: f.amanece(f.onda(-85.0, 11.4, r, .6 + r * .8) * ss(r, 0, .6) * z)
        a = vis(t, 56.4, 59.0, .9); [f.trazo(np.vstack([q, q[:1]]), a * .8, 1.8, CIAN, ss(t, 56.4, 57.8), brillo=.8) for q in LAGO[:1]]
        txt(f, "Lago Cocibolca", -85.4, 11.95, vis(t, 58.4, 62.4), 46, dy=-64)
        h = ss(t, 60.6, 62.5); a = vis(t, 60.5, 63.0, .35)
        if h > 0: f.trazo(TIBURON, a, 3.2, BLANCO, h, max(0, h - .5), brillo=1.); f.disco(corta(v.ll(TIBURON[:, 0], TIBURON[:, 1]), 0, max(h, .004))[-1], 9, a, BLANCO); txt(f, "Río San Juan", -84.2, 10.75, vis(t, 60.7, 62.9, .35), 38, CIAN, 34)
        r = .85 * ss(t, 65.3, 66.5); z = 1 - ss(t, 67.3, 68.3)
        if r > .01 and z > 0: f.amanece(f.onda(-85.565, 11.49, r, .15 + r * .8) * ss(r, 0, .15) * z)
        for i, (n, k, dy) in enumerate((("Concepción", "Concepción (volcano)", -56), ("Maderas", "Maderas", 62))): a = vis(t, 66.0 + .5 * i, 67.9, .35); f.volcan(*VOLC[k], a, 24); txt(f, n, *VOLC[k], a, 46, dy=dy)
        f.aro(-85.57, 11.49, 235, vis(t, 63.6, 65.6, .4), pulso=63.7); f.gana = 1 + 1.6 * vis(t, 62.9, 66.2, .7)
    # el patrón
    if 67.4 < t < 82:
        [L(c, 68.6 + .06 * i, 80.3, .8, col=PALIDO, k=.6) for i, c in enumerate(CA)]
        a = vis(t, 69.2, 76.4, .9)
        if a > 0: f.tinte(f.mancha(PACIFICO, 1.15, a), (1., .52, .16), .20)
        txt(f, "Pacífico", -89.4, 10.6, vis(t, 70.6, 80.2), 54, CIAN); txt(f, "Caribe", -80.4, 13.6, vis(t, 76.6, 80.2), 54, CIAN)
        for i, k in enumerate(VOLC): f.volcan(*VOLC[k], vis(t, 74.7 + .06 * i, 77.4, .3), 14)
        a = vis(t, 76.7, 80.6, .9)
        if a > 0: f.amanece(f.mancha(CARIBE, 1.9, a))
    # Mosquitia y Honduras
    if 79.8 < t < 99:
        L("HND", 81.2, 88.6, .8, col=PALIDO, k=.7); L("NIC", 81.2, 88.6, .8, col=PALIDO, k=.7); f.aro(-84.15, 14.75, 215, vis(t, 81.3, 85.4, .5), pulso=81.4); txt(f, "La Mosquitia", -84.15, 14.75, vis(t, 81.9, 85.6), 56, dy=-268)
        f.rotulo("Puerto Lempira", -83.7667, 15.2667, 0, 58, vis(t, 85.9, 89.2), tam=40); f.rotulo("Puerto Cabezas", -83.3808, 14.0281, -52, 52, vis(t, 86.2, 89.2), tam=40)
        h = ss(t, 86.9, 88.9); a = vis(t, 86.8, 89.3, .35)
        if h > 0 and a > 0: Q = v.ll(AVION[:, 0], AVION[:, 1]); f.trazo(AVION, a * .8, 3., BLANCO, h, guion=12, brillo=.2); q = corta(Q, 0, max(h, .01)); d = q[-1] - q[max(0, len(q) - 4)]; avion(f, q[-1], math.degrees(math.atan2(d[0], -d[1])), a, 1.0)
        L("HND", 89.5, 93.0, .7, 1.4); L("HND", 93.4, 95.6, .5)
        f.rotulo("Tegucigalpa", -87.2047, 14.09, 0, -150, vis(t, 91.6, 94.0, .4), tam=52, punto=False); f.aro(-87.2, 14.08, 92, vis(t, 91.3, 94.0, .4), pulso=91.4)
        f.rotulo("San Pedro Sula", -88.02, 15.50, 0, 178, vis(t, 95.3, 98.4), tam=52, punto=False); f.aro(-88.0, 15.5, 122, vis(t, 94.6, 98.4), pulso=94.7); txt(f, "Mar Caribe", -87.8, 16.12, vis(t, 94.9, 98.4), 42, CIAN)
    # El Salvador
    if 97.8 < t < 109.4:
        L("SLV", 98.7, 109.0, .7, 1.6); f.rotulo("San Salvador", -89.19, 13.70, 0, 170, vis(t, 103.2, 106.), tam=46)
        a = vis(t, 106.3, 109.0, .6)
        if a > 0: f.tinte(f.mancha(COSTA, .34, a), (.20, .72, 1.), .42); txt(f, "Caribe", -86.0, 17.0, a, 50, CIAN)
    # Guatemala y Petén
    if 108.6 < t < 120:
        L("GTM", 109.2, 117.4, .7, 1.4); f.rotulo("Ciudad de Guatemala", -90.52, 14.62, 0, -205, vis(t, 110.8, 113.7), tam=52, punto=False); f.aro(-90.53, 14.61, 148, vis(t, 110.6, 113.7), pulso=110.7)
        txt(f, "Petén", -89.95, 17.3, vis(t, 115.9, 118.9), 66, ORO, -120); f.aro(-89.95, 17.12, 250, vis(t, 114.3, 116.9, .5), pulso=114.4)
    if 116.8 < t < 135.2:
        f.rotulo("Tikal", *MAYAS["Tikal"], -62, -44, vis(t, 117.4, 125.2), tam=48)
        # el avión con láser barre de oeste a este y aparecen las ciudades
        u = clamp((t - 119.2) / 4.0); xa = -91.15 + 2.95 * u; a = vis(t, 119.1, 123.7, .4)
        if a > 0:
            c = v.ll(xa, 17.15)[0]; X = np.arange(W, dtype=np.float32)[None]; Y = np.arange(H, dtype=np.float32)[:, None]; fr = np.exp(-((Y - c[1]) / (330 * ESC)) ** 4); cola = np.clip(1 - (c[0] - X) / (520 * ESC), 0, 1) * (X < c[0]); f.tinte(fr * np.exp(-((X - c[0]) / (7 * ESC)) ** 2) * a, (.35, .95, 1.), .75); f.tinte(fr * cola ** 2 * a, (.10, .55, .60), .22); avion(f, c, 90, a, 1.35)
        d = ss(t, 122.5, 123.6); z = 1 - ss(t, 124.7, 125.9)
        if d > .01 and z > 0: f.amanece(f.onda(-89.75, 17.0, 2.1 * d, .5 + 1.4 * d) * ss(d, 0, .4) * z)
        for i, k in enumerate(MAYAS):
            lo, la = MAYAS[k]; cerca = -90.95 < lo < -88.5 and 16.2 < la < 18.3; ini = 119.2 + 4.0 * (lo + 91.15) / 2.95 if cerca else 126.4 + .1 * (i % 9); a = ss(t, ini, ini + .35) * (1 - ss(t, 132.7 + (i * 7 % 25) * .055, 133.5 + (i * 7 % 25) * .055))
            if a > .003: c = v.ll(lo, la)[0]; f.disco(c, 13, a * .28, ORO); f.disco(c, 6.2, a, (1., .86, .45))
        txt(f, "Ciudades mayas", -89.4, 21.98, vis(t, 127.2, 132.6), 50, ORO)
        for c in ("GTM", "BLZ", "MEX"): L(c, 126.0, 133.6, .8, col=PALIDO, k=.6)
        txt(f, "México", -90.4, 18.9, vis(t, 127.2, 132.4), 42, PALIDO)
    if 138.5 < t < 147.4:
        L("GTM", 139.2, 144.6, .8); f.rotulo("Quetzaltenango", -91.5167, 14.8333, 10, 120, vis(t, 143.4, 146.2, .4), tam=44); f.rotulo("Totonicapán", -91.3606, 14.9108, 60, -110, vis(t, 143.7, 146.2, .4), tam=44)
    # Belice
    if 146 < t < 159.6:
        L("BLZ", 146.7, 156.2, .7, 1.5); f.rotulo("Ciudad de Belice", -88.1886, 17.4986, 0, -120, vis(t, 151.9, 156.3), tam=46)
        a = vis(t, 151.0, 154.6, .5)
        if a > 0:
            h = ss(t, 151.0, 154.3); q = HATTIE[min(len(HATTIE) - 1, int(h * (len(HATTIE) - 1)))]; e = h * (len(HATTIE) - 1); i = min(len(HATTIE) - 2, int(e)); q = HATTIE[i] + (HATTIE[i + 1] - HATTIE[i]) * (e - i); c = v.ll(*q)[0]; R0 = .52 * v.px_grado(); f.tinte(f.mancha([q], .5, a), (.5, .62, .8), .10)
            k = 2 * R0 * 1.25 / 512; q = np.radians(t * 95); C, S_ = k * math.cos(q), k * math.sin(q); Z = np.float32([[C, S_, c[0] - 256 * (C + S_)], [-S_, C, c[1] - 256 * (C - S_)]]); f.sp.append((cv2.warpAffine(CICLON, Z, (W, H), flags=cv2.INTER_LINEAR if k > .5 else cv2.INTER_AREA), 0, 0, a * .82))      # gira al revés que el reloj, como en el hemisferio norte
            f.sprite(sprite_txt("Huracán Hattie, 1961", 52, BLANCO), W * .64, H * .553, vis(t, 151.6, 154.5, .4))
        f.trazo([(-88.1886, 17.4986), (-88.7639, 17.2522)], vis(t, 154.4, 157.6, .5), 4., BLANCO, ss(t, 154.6, 156.1), guion=13, brillo=.3); f.rotulo("Belmopán", -88.7639, 17.2522, 0, 122, vis(t, 156.7, 158.8, .4), tam=54, punto=False); f.aro(-88.7639, 17.2522, 60, vis(t, 156.1, 158.8, .4), pulso=156.2)
    # avance de la parte 4
    if t > 158.6:
        L("HTI", 160.8, 190, .8, 1.6); L("DOM", 160.8, 190, .8, 1.6); f.sprite(sprite_txt("Sígueme para la parte 4", 72, ORO), W / 2, H * .545, ss(t, 165.3, 165.9))

# ---------- subtítulos ----------
def _grupos():
    P = json.load(open(f"{RAIZ}/publicar/palabras.json")); g = [[]]
    for p in P:
        n = " ".join(q["p"] for q in g[-1] + [p])
        if g[-1] and (len(g[-1]) >= 4 or len(n) > 22 or g[-1][-1]["p"][-1] in ".,:;?"): g.append([])
        g[-1].append(p)
    r = []
    for i, q in enumerate(g): fin = q[-1]["b"] + .30; r.append((q[0]["a"], min(fin, g[i + 1][0]["a"]) if i + 1 < len(g) else fin, [(w["p"].strip(".,;:…"), w["a"]) for w in q]))
    return r
GRUPOS = _grupos(); YSUB = .625
def subtitulo(f, t):
    for a, b, q in GRUPOS:
        if a - .02 <= t < b - .02:
            tam = 80; fu = fuente(800, max(6, round(tam * ESC))); esp = 19 * ESC; an = [ancho_txt(w, fu, 0) for w, _ in q]; x = (W - sum(an) - esp * (len(q) - 1)) / 2; act = max(i for i, (_, u) in enumerate(q) if t >= u - .02 or i == 0)
            for i, (w, u) in enumerate(q):
                if t >= u - .02: f.sprite(sprite_txt(w, tam, ORO if i == act else BLANCO, 800, 0, 1.15), x + an[i] / 2, H * YSUB, clamp((t - u + .06) / .10))
                x += an[i] + esp
def cuadro(n, fps=FPS):
    T = n / fps; t = T - OFF; g = guia(t); f = Cuadro(CAM.at(g), g); pinta(f, g); subtitulo(f, t); o = compone(f, n); k = min(1, .35 + T / .5) * (1 - ss(T, DUR - .5, DUR)); return o if k >= 1 else (o * k).astype(np.uint8)
