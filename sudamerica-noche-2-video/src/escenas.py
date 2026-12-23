"""Cámara, tiempos y contenido. t = segundo de la voz (el vídeo empieza OFF segundos antes)."""
from motor import *
OFF, DUR = .7, 170.; RIM = json.load(open(f"{RAIZ}/datos/rimac.json"))
# el país entero siempre a la vista: la cámara solo respira un poco dentro de cada uno
# el país entero siempre a la vista: la cámara solo respira un poco dentro de cada uno
CAM = Cam([(-2, -60, -17, 56), (.1, -60, -17, 54), (3.3, -63.7, -16.7, 17), (17.7, -63.8, -16.7, 15.9), (30.5, -63.7, -16.7, 15.5), (37.8, -63.5, -16.7, 15.9),
 (41.5, -75.3, -9.4, 20.4), (57.7, -75.4, -9.4, 19.0), (60.7, -78.5, -1.7, 10.8), (79.9, -78.3, -1.6, 10.0), (83.2, -83.4, -1.3, 20.2), (86.8, -83.4, -1.3, 19.4),
 (89.9, -74.0, 3.5, 20), (104., -74.1, 3.5, 18.9), (123.9, -74.2, 3.5, 18.4), (127.5, -53.1, 4.0, 9.8), (133.4, -52.9, 4.1, 8.8), (136.4, -51.7, 4.2, 10.6), (138.7, -51.6, 4.2, 10.8),
 (142., -56., -32.7, 10.2), (157.2, -55.9, -32.6, 9.2), (161.1, -71.4, -33.8, 39.5), (166.8, -71.2, -33.6, 38), (170., -71.2, -33.6, 37.6)])
ANDES_E = [(-77.72, .81), (-78.12, .35), (-78.3, .05), (-78.49, -.2), (-78.55, -.55), (-78.62, -.93), (-78.62, -1.25), (-78.65, -1.67), (-78.85, -2.2), (-78.97, -2.6), (-79.0, -2.9), (-79.2, -3.5), (-79.2, -4.0)]
SUBIDA = [(-74.2, 11.24), (-74.45, 10.4), (-74.3, 9.6), (-73.85, 8.9), (-73.75, 8.0), (-73.87, 7.06), (-73.8, 6.4), (-73.67, 5.95), (-73.75, 5.3), (-74.08, 4.65)]
ANDES_C = [(-77.3, 1.2), (-76.6, 2.4), (-75.9, 3.6), (-75.5, 4.8), (-75.6, 6.2), (-75.9, 7.), (-74.1, 4.6), (-73.4, 5.6), (-73.0, 6.6), (-72.8, 7.4), (-75.2, 2.8), (-74.6, 3.7)]
CARIBE = [(-76.6, 8.6), (-75.5, 10.3), (-74.8, 10.9), (-74.1, 11.2), (-72.9, 11.5)]
def suave(P, n=12):
    """curva Catmull-Rom por los puntos"""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); r = []
    for i in range(1, len(Q) - 2):
        for u in np.linspace(0, 1, n, endpoint=False): r.append(.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * u + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * u * u + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * u ** 3))
    return np.array(r + [P[-1]])
VALLE = suave([(-75.636, 6.09), (-75.61, 6.17), (-75.57, 6.25), (-75.555, 6.335), (-75.508, 6.348), (-75.446, 6.378), (-75.331, 6.438)])
ANDES_E, SUBIDA = suave(ANDES_E), suave(SUBIDA); VUELO = suave([(-52.65, 5.16), (-51.6, 5.55), (-50.2, 5.95), (-48.4, 6.15), (-45.6, 6.1), (-42.0, 5.8)])
PAISES = [("BOLIVIA", "bo", "BOL", 1.0, 38.2), ("PERÚ", "pe", "PER", 40.0, 58.2), ("ECUADOR", "ec", "ECU", 58.8, 87.2), ("COLOMBIA", "co", "COL", 87.9, 124.2), ("GUAYANA FRANCESA", "fr", "GUF", 129.5, 139.0), ("URUGUAY", "uy", "URY", 140.0, 157.8), ("CHILE", "cl", "CHL", 160.6, 190)]
def pinta(f, t):
    v = f.v; g = v.w * 360; K = lambda lo, la, dx=0, dy=0: v.ll(lo, la)[0] + np.array([dx, dy]) * ESC
    def txt(s_, tam, col, lo, la, dx, dy, a, peso=800): f.sprite(sprite_txt(s_, tam, col, peso), *K(lo, la, dx, dy), a)
    for a, b, c, t0, t1 in PAISES: f.capsula(a, [b], vis(t, t0, t1, .5))
    # solo el límite de cada país, sin iluminarlo
    for c, a, b, e in (("BOL", .9, 39.2, 2.6), ("PER", 39.2, 59.2, 2.6), ("ECU", 58.6, 88.2, 2.6), ("COL", 87.9, 125.2, 2.8), ("GUF", 126.8, 140., 2.6), ("URY", 140., 158.8, 2.4), ("CHL", 159.4, 190, 2.8)): f.limite(c, vis(t, a, b, .9), ss(t, a, a + e))
    if t < 1.2: s = vis(t, -1.2, 1.1, .45); f.sprite(sprite_txt("SUDAMÉRICA DE NOCHE", 58, BLANCO), W / 2, H * .150, s); f.sprite(sprite_txt("PARTE 2", 50, ORO), W / 2, H * .150 + 66 * ESC, s)
    # ---------- Bolivia: de noche nada, de día un espejo ----------
    if t < 40:
        U = (-67.5, -20.2); f.aro(*U, clamp(1150 / g, 40, 82), vis(t, 1.9, 7.9, .5) * .95, pulso=2.2)
        r = 5.6 * ss(t, 6.2, 9.0) * (1 - ss(t, 17.5, 19.5))
        if r > .02: f.amanece(f.onda(*U, r, 1.2 + r * .8) * ss(t, 6.1, 7.0))
        a = vis(t, 8.9, 15.4); txt("SALAR DE UYUNI", 46, BLANCO, *U, 60, -128, a); txt("más de 9 000 km² de sal", 32, BLANCO, *U, 60, -86, vis(t, 10.2, 15.4), 700); a = vis(t, 15.3, 18.2, .5)
        if a > 0:
            u = (t - 15.3) / 2.9; c = K(*U); x, y = c[0] + (-210 + 420 * u) * ESC, c[1] - (300 + 26 * math.sin(math.pi * u)) * ESC; q = c + np.array([(-34 + 68 * u) * ESC, 0]); k = 2; m = np.zeros((H // k, W // k), np.uint8)
            cv2.fillConvexPoly(m, np.round(np.array([[x - 3 * ESC, y + 34 * ESC], [x + 3 * ESC, y + 34 * ESC], [q[0] + 30 * ESC, q[1]], [q[0] - 30 * ESC, q[1]]]) / k * 16).astype(np.int32), 255, cv2.LINE_AA, 4); m = cv2.resize(G(m.astype(np.float32) / 255, 3 * ESC), (W, H)); f.tinte(m * a, (.45, .85, 1.), .26); f.sprite(sprite_satelite(), x, y, a)
        f.aro(-68.15, -16.5, 34, vis(t, 20.2, 31.4), pulso=20.4); f.rotulo("LA PAZ", -68.12, -16.49, 66, -52, vis(t, 20.8, 35.0), "3 600 m", tam=38, punto=False); f.rotulo("EL ALTO", -68.19, -16.51, 66, 56, vis(t, 22.5, 31.4), "4 150 m", tam=42, punto=False)
        a = vis(t, 27.2, 31., .5); f.sprite(sprite_txt("−40 % DE OXÍGENO", 46, ORO), *K(-65.1, -13.5), a)
        f.rotulo("SANTA CRUZ", -63.18, -17.78, 0, -118, vis(t, 35.3, 38.5), "la más poblada", tam=42, punto=False); f.aro(-63.18, -17.78, 44, vis(t, 34.7, 38.5), pulso=34.8)
    # ---------- Perú ----------
    if 38 < t < 60:
        f.aro(-77.0, -12.05, 42, vis(t, 41.4, 45.2), pulso=41.6); f.rotulo("LIMA", -77.04, -12.05, -58, 14, vis(t, 41.8, 51.6), tam=46, punto=False); h = ss(t, 45.2, 48.9); a = vis(t, 45.1, 58.2, .5)
        if h > 0: f.trazo(RIM, a, 4.6, CIAN, h, brillo=1.7); txt("RÍO RÍMAC", 38, CIAN, -76.16, -11.6, 128, -18, vis(t, 46.4, 53.9))
        f.punto(-77.148, -12.053, vis(t, 51.7, 54.6)); f.rotulo("CALLAO", -77.148, -12.053, -40, 58, vis(t, 51.7, 54.6), "puerto", tam=40, punto=False)
        r = 3.1 * ss(t, 53.9, 55.6) * (1 - ss(t, 55.9, 57.7))
        if r > .01: f.amanece(f.onda(-76.6, -12.4, r, .8 + r * .9) * ss(t, 53.9, 54.5))
        if 54.6 < t < 58.4: k = .02 + 2.6 * ss(t, 56.0, 58.2); m = f.onda(-77.04, -12.05, k, .10 + k * .5); f.luz = m + (1 - m) * (1 - ss(t, 54.6, 55.2) + ss(t, 57.8, 58.4))
        txt("DESIERTO", 46, (1., .90, .70), -76.7, -13.6, -235, 0, vis(t, 54.6, 56.8, .4))
    # ---------- Ecuador ----------
    if 58 < t < 89:
        a = vis(t, 60.9, 72.2, .6); f.trazo(ANDES_E, a * .75, 3.2, ORO, ss(t, 60.9, 62.8), brillo=1.4); txt("ANDES", 34, ORO, -78.1, -1.9, 62, 0, vis(t, 62.2, 66.2))
        f.rotulo("QUITO", -78.49, -.2, 84, 62, vis(t, 63.1, 72.3), "capital", tam=42); f.rotulo("GUAYAQUIL", -79.9, -2.17, -64, 60, vis(t, 68.0, 72.5), "la más poblada", tam=40, punto=False); f.aro(-79.9, -2.17, 48, vis(t, 66.6, 72.4), pulso=66.7); a = vis(t, 64.3, 67., .7)
        if a > 0: y = v.ll(-78, 0)[0][1]; Y, X = np.mgrid[:H, :W].astype(np.float32); f.tinte(np.exp(-((Y - y) / (11 * ESC)) ** 2) * np.sin(np.pi * np.clip(X / W, 0, 1)) ** .6 * a, (.42, .86, 1.), .50); f.sprite(sprite_txt("LÍNEA DEL ECUADOR", 29, CIAN), W * .215, y - 30 * ESC, a)
        f.aro(-76.62, -.2, 76, vis(t, 72.8, 80.4), NARANJA, pulso=73.); txt("CAMPOS PETROLEROS", 40, BLANCO, -76.62, -.2, 0, 142, vis(t, 77.0, 80.4)); txt("gas quemado", 34, NARANJA, -76.62, -.2, 0, 186, vis(t, 78.2, 80.4), 700)
        f.trazo([(-81.05, -1.0), (-89.2, -.85)], vis(t, 81.2, 87.6, .5), 3.4, BLANCO, ss(t, 81.2, 83.4), guion=15, brillo=.3); txt("casi 1 000 km", 38, BLANCO, -85.2, -.9, 0, -34, vis(t, 82.0, 87.3, .4))
        f.sprite(sprite_txt("GALÁPAGOS", 44, BLANCO), W * .20, v.ll(-90, 1.9)[0][1], vis(t, 83.7, 87.3)); a = vis(t, 85.0, 87.3)
        for k, q in enumerate(("menos de 30 000", "habitantes")): f.sprite(sprite_txt(q, 30, ORO, 700), W * .20, v.ll(-90, -2.6)[0][1] + k * 38 * ESC, a)
    # ---------- Colombia ----------
    if 87 < t < 126:
        txt("MAR CARIBE", 34, CIAN, -76.6, 12.3, 0, 0, vis(t, 89.9, 92.9)); txt("PACÍFICO", 34, CIAN, -79.6, 4.4, 0, 0, vis(t, 90.3, 92.9))
        for n, lo, la, dx, dy, t0 in (("BOGOTÁ", -74.08, 4.65, 100, 26, 91.2), ("MEDELLÍN", -75.57, 6.25, -80, -52, 91.5), ("CALI", -76.53, 3.43, -72, 52, 91.8)): f.rotulo(n, lo, la, dx, dy, vis(t, t0, 94.2) + vis(t, 97.2, 101.), tam=34)
        a = vis(t, 93.9, 96.6, .8)
        if a > 0: f.tinte(f.mancha(CARIBE, 1.55, a), (1., .27, .08), .36)
        txt("CALOR Y FIEBRES", 42, (1., .62, .45), -75.0, 12.7, 0, 0, vis(t, 94.7, 96.7, .4)); a = vis(t, 95.9, 101.4, 1.)
        if a > 0: f.amanece(f.mancha(ANDES_C, 1.25, a) * .95)
        txt("CLIMA TEMPLADO", 40, (.72, 1., .74), -75.0, 9.0, 0, 0, vis(t, 96.8, 100.7)); f.trazo(SUBIDA, vis(t, 100.7, 104.4, .5), 4.4, BLANCO, ss(t, 100.8, 103.2), guion=18, brillo=.5); f.rotulo("SANTA MARTA", -74.2, 11.24, 0, -50, vis(t, 101., 104.), tam=32)
        f.rotulo("BOGOTÁ", -74.08, 4.65, 62, -28, vis(t, 104.1, 107.3), "2 600 m", tam=46, punto=False); f.aro(-74.1, 4.66, 42, vis(t, 104.1, 107.2), pulso=104.3)
        f.rotulo("MEDELLÍN", -75.57, 6.25, 60, -24, vis(t, 107.0, 111.2), tam=46, punto=False); f.aro(-75.53, 6.27, 40, vis(t, 106.9, 111.1), pulso=107.1); f.trazo(VALLE, vis(t, 108.0, 111.2), 3.6, ORO, ss(t, 108.0, 109.2), brillo=1.6); f.rotulo("en un valle", -75.57, 6.25, 60, 18, vis(t, 109.2, 111.2), tam=34, punto=False, col=ORO)
        for n, lo, la, t0, dy in (("MANIZALES", -75.51, 5.06, 112.2, -42), ("PEREIRA", -75.70, 4.81, 112.9, 14), ("ARMENIA", -75.68, 4.53, 113.7, 66)): f.rotulo(n, lo, la, -104, dy, vis(t, t0, 116.), tam=34)
        txt("EJE CAFETERO", 40, ORO, -75.6, 4.8, -205, -122, vis(t, 114.4, 116., .4)); a = vis(t, 116.3, 122.6, .8)
        if a > 0: f.tinte(f.mancha([(-77.4, 7.), (-77.2, 6.), (-77.2, 5.), (-77.3, 4.), (-77.9, 3.), (-78.5, 2.1)], .85, a), (.10, .42, .75), .24)
        a = vis(t, 116.4, 121.8); txt("COSTA DEL", 36, CIAN, -78.0, 6.0, -120, 0, a); txt("PACÍFICO", 36, CIAN, -78.0, 6.0, -120, 44, a)
        f.rotulo("BUENAVENTURA", -77.03, 3.88, 0, -74, vis(t, 122.6, 124.6), tam=42, punto=False); f.aro(-77.03, 3.88, 32, vis(t, 121.0, 124.5), pulso=121.2)
    # ---------- Guayana Francesa ----------
    if 124 < t < 141:
        f.rotulo("KOUROU", -52.65, 5.16, 0, -84, vis(t, 132.4, 139.), tam=46, punto=False); f.aro(-52.65, 5.16, 38, vis(t, 131.6, 135.), pulso=131.8); h = ss(t, 133.9, 138.2) ** 1.25; a = vis(t, 133.9, 139., .5)
        if h > 0 and a > 0: f.trazo(VUELO, a, 4.6, (1., .72, .36), h, max(0, h - .55), brillo=2.); q = corta(v.ll(VUELO[:, 0], VUELO[:, 1]), 0, h)[-1]; f.disco(q, 13, a * .35, (1., .8, .5)); f.disco(q, 6.5, a, BLANCO)
        a = vis(t, 136.2, 139.1, .4)
        if a > 0:
            for k in range(7): u = ((t - 136) * .42 + k / 7) % 1; c = K(-54.6 + 6.4 * u, 1.55); b = a * math.sin(math.pi * u) ** .7; s = 15 * ESC; f.lineas.append((np.array([[c[0] - s * .6, c[1] - s], [c[0] + s * .6, c[1]], [c[0] - s * .6, c[1] + s]]), round(b, 1), 5., CIAN, .8, None, 0))
            txt("GIRO DE LA TIERRA", 38, CIAN, -51.4, 1.0, 0, 0, a)
    # ---------- Uruguay ----------
    if 139 < t < 159:
        f.rotulo("MONTEVIDEO", -56.17, -34.86, 0, 100, vis(t, 144.6, 147.2), "la mitad del país", tam=42, punto=False); f.aro(-56.15, -34.83, 56, vis(t, 143.6, 147.2), pulso=143.8)
        R = (-55.54, -30.9); f.aro(*R, 44, vis(t, 147.3, 157.8), pulso=147.4); f.trazo(FRON, vis(t, 150.3, 157.8, .6), 4.6, ORO, ss(t, 150.3, 151.6), brillo=1.8); a, b = vis(t, 152.3, 157.8), vis(t, 150.9, 157.8); c = K(*R)
        for q, d, e in ((a, (.62, -.78), (120, -148)), (b, (-.62, .78), (-104, 132))): d = np.array(d); f.lineas.append((np.array([c + d * 48 * ESC, c + np.array(e) * ESC * .82]), round(q, 2), 2., BLANCO, 0., None, 0)) if q > .01 else None
        f.sprite(sprite_pais("SANTANA DO LIVRAMENTO", ("br",)), *(c + np.array([120, -148]) * ESC), a); f.sprite(sprite_pais("RIVERA", ("uy",)), *(c + np.array([-104, 132]) * ESC), b)
    # ---------- Atacama ----------
    if t > 157.5:
        E_ = (-69.07, -24.27); a = vis(t, 160.9, 164.0, .4); txt("DESIERTO DE", 40, (1., .86, .62), -70.9, -23.3, -190, 0, a); txt("ATACAMA", 40, (1., .86, .62), -70.9, -23.3, -190, 48, a); f.aro(*E_, 40, vis(t, 164.2, 190, .6), pulso=164.4)
        txt("¿?", 84, ORO, *E_, -128, 0, ss(t, 164.9, 165.5)); b = ss(t, 166.75, 167.3); f.sprite(sprite_boton("SÍGUEME PARA LA PARTE 3"), W / 2, H * .70, b, .94 + .06 * b)
def _frontera():
    """tramo exacto Uruguay-Brasil junto a Rivera, de oeste a este"""
    q = max(pais("URY", 0), key=len); x0, x1, y0, y1 = float(geo.mx(-55.95)), float(geo.mx(-55.15)), float(geo.my(-30.6)), float(geo.my(-31.25)); k = (q[:, 0] > x0) & (q[:, 0] < x1) & (q[:, 1] > y0) & (q[:, 1] < y1); i = np.flatnonzero(k); c = np.flatnonzero(np.diff(i) > 1); i = np.r_[i[c[-1] + 1:], i[:c[-1] + 1]] if len(c) else i; lo, la = geo.inv(q[i, 0], q[i, 1]); r = np.c_[lo, la]; return r if r[0, 0] < r[-1, 0] else r[::-1]
FRON = _frontera()

# ---------- subtítulos ----------
def _grupos():
    P = json.load(open(f"{RAIZ}/publicar/palabras.json")); g = [[]]
    for p in P:
        n = " ".join(q["p"] for q in g[-1] + [p])
        if g[-1] and (len(g[-1]) >= 3 or len(n) > 19 or g[-1][-1]["p"][-1] in ".,:;?"): g.append([])
        g[-1].append(p)
    r = []
    for i, q in enumerate(g): fin = q[-1]["b"] + .30; r.append((q[0]["a"], min(fin, g[i + 1][0]["a"]) if i + 1 < len(g) else fin, [(w["p"].strip(".,;:").upper(), w["a"]) for w in q]))
    return r
GRUPOS = _grupos()
def subtitulo(f, t):
    for a, b, q in GRUPOS:
        if a - .02 <= t < b - .02:
            tam = 60; fu = fuente(800, max(6, round(tam * ESC))); esp = 17 * ESC; an = [ancho_txt(w, fu, 0) for w, _ in q]; x = (W - sum(an) - esp * (len(q) - 1)) / 2; act = max(i for i, (_, u) in enumerate(q) if t >= u - .02 or i == 0)
            for i, (w, u) in enumerate(q):
                if t >= u - .02: f.sprite(sprite_txt(w, tam, ORO if i == act else BLANCO, 800, 0, 1.15), x + an[i] / 2, H * .70, clamp((t - u + .06) / .10) * (1 - clamp((t - b + .08) / .08) * .0))
                x += an[i] + esp
def cuadro(n, fps=FPS):
    T = n / fps; t = T - OFF; f = Cuadro(CAM.at(t), t); pinta(f, t); subtitulo(f, t); o = compone(f, n); k = min(1, .35 + T / .5) * (1 - ss(T, DUR - .5, DUR)); return o if k >= 1 else (o * k).astype(np.uint8)
