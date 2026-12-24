"""Cámara, tiempos y contenido. t = segundo de la voz (el vídeo empieza OFF segundos antes)."""
from motor import *
OFF, DUR = .7, 170.; RIM = json.load(open(f"{RAIZ}/datos/rimac.json"))
CAM = Cam([(-2, -60, -17, 56), (.1, -60, -17, 54), (2.7, -66.6, -18.4, 15), (7.4, -67.5, -20.1, 5.2), (8.6, -67.5, -20.15, 3.6), (17.7, -67.5, -20.2, 2.9),
 (20.3, -68.16, -16.50, 1.25), (30.4, -68.16, -16.51, 1.02), (33.2, -65.6, -17.4, 11.5), (34.3, -65.4, -17.4, 11.2), (36.1, -63.18, -17.75, 4.6), (37.8, -63.18, -17.75, 4.2),
 (41.6, -77.0, -12.0, 3.4), (44.6, -77.0, -12.0, 2.9), (46.8, -76.68, -11.93, 1.55), (49.6, -76.70, -11.94, 1.48), (51.9, -77.02, -12.03, .80), (53.9, -77.02, -12.03, .76), (55.6, -76.95, -12.02, 1.60), (57.8, -76.95, -12.02, 1.75),
 (60.4, -78.7, -1.35, 10.5), (62.2, -78.7, -1.3, 10.), (64.4, -78.7, -.45, 6.4), (65.9, -78.7, -.45, 6.2), (68., -79.4, -1.65, 6.6), (71.8, -79.4, -1.65, 6.3), (74.4, -76.75, -.22, 4.3), (79.9, -76.75, -.22, 3.8),
 (83.5, -90.5, -.55, 5.2), (86.8, -90.5, -.55, 4.8), (89.6, -73.7, 4.9, 21), (92.9, -73.7, 4.9, 20), (94.4, -74.7, 9.4, 11), (95.6, -74.7, 9.4, 10.8), (97.6, -75.2, 5.3, 10.5), (100.3, -75.2, 5.3, 10.2), (102., -74.2, 7.7, 10.5), (102.9, -74.2, 7.6, 10.3), (104.9, -74.1, 4.68, 3.3), (106.4, -74.1, 4.68, 3.1),
 (108.3, -75.56, 6.23, 1.2), (110.3, -75.56, 6.23, 1.08), (112.1, -75.62, 4.82, 2.5), (115.3, -75.62, 4.82, 2.35), (117.4, -77.0, 5.0, 8.), (121.3, -77.0, 5.0, 7.6), (123., -76.98, 3.9, 3.4), (123.9, -76.98, 3.9, 3.3),
 (127.4, -53.4, 4.1, 12), (131.1, -53.2, 4.3, 8.5), (133., -52.62, 5.14, 3.0), (133.9, -52.5, 5.14, 3.0), (136.2, -50.4, 5.6, 9.), (138.7, -50.2, 5.6, 9.2),
 (142., -56., -33.0, 11.), (143.9, -56., -33.0, 10.6), (145.5, -56.05, -34.72, 3.9), (146.3, -56.05, -34.72, 3.8), (148.8, -55.6, -31.1, 3.4), (150.9, -55.541, -30.897, .34), (157.1, -55.541, -30.897, .245),
 (160.9, -69.6, -22.8, 13.5), (163., -69.6, -22.9, 12.5), (165.7, -69.08, -24.27, 2.2), (170., -69.08, -24.27, 1.55)])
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
PAISES = [("BOLIVIA", "bo", "BOL", 1.0, 37.6), ("PERÚ", "pe", "PER", 40.0, 57.7), ("ECUADOR", "ec", "ECU", 58.6, 86.6), ("COLOMBIA", "co", "COL", 87.6, 123.8), ("GUAYANA FRANCESA", "fr", "GUF", 129.5, 138.8), ("URUGUAY", "uy", "URY", 140.0, 148.4), ("CHILE", "cl", "CHL", 160.6, 164.8)]
def pinta(f, t):
    v = f.v; g = v.w * 360
    for a, b, c, t0, t1 in PAISES: f.capsula(a, [b], vis(t, t0, t1, .5))
    # contornos: solo cuando el país cabe en pantalla
    f.limite("BOL", vis(t, .8, 7.6, .9) * ss(g, 4.5, 8), ss(t, .8, 3.2)); f.limite("BOL", vis(t, 30.9, 38.6, .9))
    f.limite("PER", vis(t, 38.8, 45.2, .9) * .8); f.limite("ECU", vis(t, 58.2, 80.6, .9), ss(t, 58.2, 60.8)); f.limite("COL", vis(t, 87.3, 104.2, .9), ss(t, 87.6, 90.6)); f.limite("COL", vis(t, 115.4, 124.4, .9))
    f.limite("GUF", vis(t, 126.6, 139.2, .9), ss(t, 126.8, 129.6)); f.limite("URY", vis(t, 139.8, 150.4, .9), ss(t, 139.9, 142.4)); f.limite("CHL", vis(t, 159.4, 165.2, .9))
    if t < 1.2: s = vis(t, -1.2, 1.1, .45); f.sprite(sprite_txt("SUDAMÉRICA DE NOCHE", 58, BLANCO), W / 2, H * .150, s); f.sprite(sprite_txt("PARTE 2", 50, ORO), W / 2, H * .150 + 66 * ESC, s)
    # Uyuni: de noche nada, de día un espejo
    if t < 19.6:
        f.aro(-67.5, -20.2, 185 * 5.2 / max(g, 3.2) if g < 9 else 105, vis(t, 1.9, 7.7, .5) * .95, pulso=2.2)
        r = 7.5 * ss(t, 6.3, 9.0) * (1 - ss(t, 17.5, 19.3))
        if r > .02: f.amanece(f.onda(-67.5, -20.2, r, 1.2 + r * .5) * ss(t, 6.2, 7.0))
        a = vis(t, 8.9, 15.4); f.sprite(sprite_txt("SALAR DE UYUNI", 50, BLANCO), *(v.ll(-67.5, -19.22)[0]), a); f.sprite(sprite_txt("más de 9 000 km² de sal", 34, BLANCO, 700), *(v.ll(-67.5, -19.22)[0] + [0, 46 * ESC]), vis(t, 10.2, 15.4))
        a = vis(t, 15.3, 18.2, .5)
        if a > 0:
            u = (t - 15.3) / 2.9; x, y = W * (.02 + .96 * u), H * (.265 - .035 * math.sin(math.pi * u)); q = v.ll(-68. + 1.0 * u, -20.2)[0]
            k = 2; m = np.zeros((H // k, W // k), np.uint8); cv2.fillConvexPoly(m, np.round(np.array([[x - 3 * ESC, y + 34 * ESC], [x + 3 * ESC, y + 34 * ESC], [q[0] + 74 * ESC, q[1]], [q[0] - 74 * ESC, q[1]]]) / k * 16).astype(np.int32), 255, cv2.LINE_AA, 4); m = cv2.resize(G(m.astype(np.float32) / 255, 5 * ESC), (W, H)); f.tinte(m * a, (.45, .85, 1.), .22); f.sprite(sprite_satelite(), x, y, a)
    if 18 < t < 32.5:
        f.rotulo("LA PAZ", -68.119, -16.495, 120, -70, vis(t, 20.8, 31.3), "3 600 m"); f.rotulo("EL ALTO", -68.193, -16.513, -110, -95, vis(t, 22.5, 31.3), "4 150 m", tam=40)
        a = vis(t, 27.2, 31., .5); f.sprite(sprite_txt("−40 % DE OXÍGENO", 48, ORO), W / 2, H * .605, a) if a else None
    if 30 < t < 40:
        for n, lo, la, dx, dy in (("LA PAZ", -68.15, -16.5, -20, -62), ("COCHABAMBA", -66.16, -17.39, 0, -58)): f.rotulo(n, lo, la, dx, dy, vis(t, 32.0, 35.6), tam=29)
        f.rotulo("SANTA CRUZ", -63.18, -17.78, 0, -196, vis(t, 35.3, 38.3), "la más poblada", tam=42, punto=False); f.aro(-63.18, -17.78, 88, vis(t, 34.7, 38.3), pulso=34.8)
    # Lima
    if 38 < t < 59:
        f.rotulo("LIMA", -77.04, -12.06, -95, -20, vis(t, 41.6, 50.2), tam=46); h = ss(t, 45.2, 48.9); a = vis(t, 45.1, 58.2, .5)
        if h > 0:
            f.trazo(RIM, a, 5.2, CIAN, h, brillo=1.5); c = RIM[min(len(RIM) - 1, int(h * (len(RIM) - 1)))]; f.disco(v.ll(*c)[0], 8, a * (1 - ss(t, 48.8, 49.3)), (.8, .97, 1.)); f.sprite(sprite_txt("RÍO RÍMAC", 36, CIAN), *(v.ll(-76.60, -11.86)[0] + [0, -74 * ESC]), vis(t, 46.4, 50.4))
        f.rotulo("CALLAO", -77.148, -12.053, -62, 92, vis(t, 51.7, 54.8), "puerto", tam=38)
        r = 1.25 * ss(t, 54.0, 55.5) * (1 - ss(t, 55.9, 57.5))
        if r > .01: f.amanece(f.onda(-77.03, -12.05, r, .5 + r * .5) * ss(t, 54, 54.5))
        if t > 54.6 and t < 58.4: k = .02 + 2.6 * ss(t, 56.0, 58.2); m = f.onda(-77.04, -12.05, k, .10 + k * .5); f.luz = m + (1 - m) * (1 - ss(t, 54.6, 55.2) + ss(t, 57.8, 58.4))
        f.sprite(sprite_txt("DESIERTO", 46, (1., .86, .62)), *(v.ll(-76.75, -12.38)[0]), vis(t, 54.6, 56.6, .4))
    # Ecuador
    if 58 < t < 88:
        a = vis(t, 60.9, 72.2, .6); f.trazo(ANDES_E, a * .75, 3.4, ORO, ss(t, 60.9, 62.8), brillo=1.5); f.sprite(sprite_txt("ANDES", 34, ORO), *(v.ll(-77.75, -1.9)[0]), vis(t, 62.2, 66.2))
        f.rotulo("QUITO", -78.49, -.2, 96, 62, vis(t, 63.1, 72.3), "capital", tam=40); f.rotulo("GUAYAQUIL", -79.9, -2.17, 0, 128, vis(t, 68.0, 72.5), "la más poblada", tam=40, punto=False); f.aro(-79.9, -2.17, 74, vis(t, 66.6, 72.4), pulso=66.7)
        a = vis(t, 64.3, 67., .7)
        if a > 0:
            y = v.ll(-78, 0)[0][1]; Y, X = np.mgrid[:H, :W].astype(np.float32); f.tinte(np.exp(-((Y - y) / (13 * ESC)) ** 2) * np.sin(np.pi * np.clip(X / W, 0, 1)) ** .6 * a, (.42, .86, 1.), .50); f.sprite(sprite_txt("LÍNEA DEL ECUADOR", 29, CIAN), W * .235, y - 32 * ESC, a)
        for k, (lo, la, r) in enumerate(((-76.88, .06, 50), (-76.72, -.33, 105), (-76.3, .02, 42))): f.aro(lo, la, r, vis(t, 73.0 + .22 * k, 80.4), NARANJA, pulso=73.2 + .3 * k)
        c = v.ll(-76.6, -1.02)[0]; f.sprite(sprite_txt("CAMPOS PETROLEROS", 42, BLANCO), *c, vis(t, 77.0, 80.4)); f.sprite(sprite_txt("gas quemado", 34, NARANJA, 700), *(c + [0, 46 * ESC]), vis(t, 78.2, 80.4))
        a = vis(t, 80.9, 84.9, .5); f.trazo([(-80.9, -1.0), (-89.4, -.85)], a, 3.6, BLANCO, ss(t, 80.9, 83.2), guion=17, brillo=.3)
        f.sprite(sprite_txt("casi 1 000 km", 36, BLANCO), *(v.ll(-85.2, -.35)[0]), vis(t, 81.3, 84.6, .4)); f.limite("ECU", vis(t, 82.2, 89.3, .7) * .9)
        f.sprite(sprite_txt("GALÁPAGOS", 50, BLANCO), *(v.ll(-90.5, .95)[0]), vis(t, 83.8, 87.3)); f.sprite(sprite_txt("menos de 30 000 habitantes", 33, ORO, 700), *(v.ll(-90.5, .95)[0] + [0, 48 * ESC]), vis(t, 85.2, 87.3)); f.aro(-90.31, -.74, 26, vis(t, 83.2, 87.2), pulso=83.4); f.aro(-89.61, -.90, 26, vis(t, 83.4, 87.2), pulso=83.8)
    # Colombia
    if 87 < t < 125:
        f.sprite(sprite_txt("MAR CARIBE", 34, CIAN), *(v.ll(-76.6, 12.4)[0]), vis(t, 89.7, 92.9)); f.sprite(sprite_txt("PACÍFICO", 34, CIAN), *(v.ll(-79.9, 4.4)[0]), vis(t, 90.1, 92.9))
        for n, lo, la, dx, dy, t0 in (("BOGOTÁ", -74.08, 4.65, 100, 26, 91.0), ("MEDELLÍN", -75.57, 6.25, -80, -52, 91.3), ("CALI", -76.53, 3.43, -92, 52, 91.6)): f.rotulo(n, lo, la, dx, dy, vis(t, t0, 94.2) + vis(t, 97.2, 101.), tam=32)
        a = vis(t, 93.9, 96.6, .8)
        if a > 0: f.tinte(f.mancha(CARIBE, 1.55, a), (1., .27, .08), .40)
        f.sprite(sprite_txt("CALOR Y FIEBRES", 42, (1., .62, .45)), *(v.ll(-75.0, 12.6)[0]), vis(t, 94.7, 96.7, .4))
        a = vis(t, 95.9, 101.4, 1.)
        if a > 0: f.amanece(f.mancha(ANDES_C, 1.25, a) * .95)
        f.sprite(sprite_txt("CLIMA TEMPLADO", 40, (.72, 1., .74)), *(v.ll(-75.0, 9.1)[0]), vis(t, 96.8, 100.7))
        f.trazo(SUBIDA, vis(t, 100.7, 104.4, .5), 4.6, BLANCO, ss(t, 100.8, 103.2), guion=20, brillo=.5); f.rotulo("SANTA MARTA", -74.2, 11.24, 0, -52, vis(t, 101.4, 103.7), tam=32)
        f.rotulo("BOGOTÁ", -74.08, 4.65, 0, -200, vis(t, 104.1, 107.1), "2 600 m", tam=46, punto=False); f.aro(-74.1, 4.66, 105, vis(t, 104.1, 107.), pulso=104.3)
        f.trazo(VALLE, vis(t, 107.9, 111.2), 4., ORO, ss(t, 107.9, 109.4), brillo=1.4)
        f.sprite(sprite_txt("MEDELLÍN", 48, BLANCO), *(v.ll(-75.56, 6.68)[0]), vis(t, 107.0, 111.)); a = vis(t, 108.9, 111., .4); f.sprite(sprite_txt("montaña", 34, (.78, .84, 1.), 700), *(v.ll(-75.92, 6.22)[0]), a); f.sprite(sprite_txt("montaña", 34, (.78, .84, 1.), 700), *(v.ll(-75.24, 6.05)[0]), a)
        for n, lo, la, t0, dy in (("MANIZALES", -75.51, 5.06, 112.2, -6), ("PEREIRA", -75.70, 4.81, 112.9, 10), ("ARMENIA", -75.68, 4.53, 113.7, 16)): f.rotulo(n, lo, la, 118, dy, vis(t, t0, 115.9), tam=38)
        f.sprite(sprite_txt("EJE CAFETERO", 44, ORO), *(v.ll(-75.62, 5.62)[0]), vis(t, 114.4, 115.9, .4))
        a = vis(t, 116.3, 122.6, .8)
        if a > 0: f.tinte(f.mancha([(-77.4, 7.), (-77.2, 6.), (-77.2, 5.), (-77.3, 4.), (-77.9, 3.), (-78.5, 2.1)], .85, a), (.10, .42, .75), .26); f.sprite(sprite_txt("COSTA DEL PACÍFICO", 38, CIAN), *(v.ll(-77.2, 8.3)[0]), vis(t, 116.4, 121.8))
        f.rotulo("BUENAVENTURA", -77.03, 3.88, 0, -105, vis(t, 122.6, 124.6), tam=44, punto=False); f.aro(-77.03, 3.88, 58, vis(t, 121.2, 124.5), pulso=121.4)
    # Guayana Francesa
    if 124 < t < 140:
        f.rotulo("KOUROU", -52.65, 5.16, 0, -118, vis(t, 132.4, 139.), tam=46, punto=False); f.aro(-52.65, 5.16, 62, vis(t, 131.6, 135.), pulso=131.8); h = ss(t, 133.9, 138.2) ** 1.25; a = vis(t, 133.9, 139., .5)
        if h > 0 and a > 0:
            f.trazo(VUELO, a, 5., (1., .72, .36), h, max(0, h - .55), brillo=2.); q = corta(v.ll(VUELO[:, 0], VUELO[:, 1]), 0, h)[-1]; f.disco(q, 15, a * .35, (1., .8, .5)); f.disco(q, 7.5, a, BLANCO)
        a = vis(t, 136.2, 139.1, .4)
        if a > 0:
            for k in range(7):
                u = ((t - 136) * .42 + k / 7) % 1; c = v.ll(-53.6 + 7.2 * u, 3.0)[0]; b = a * math.sin(math.pi * u) ** .7; s = 15 * ESC; f.lineas.append((np.array([[c[0] - s * .6, c[1] - s], [c[0] + s * .6, c[1]], [c[0] - s * .6, c[1] + s]]), round(b, 1), 5., CIAN, .8, None, 0))
            f.sprite(sprite_txt("GIRO DE LA TIERRA", 38, CIAN), *(v.ll(-49.9, 2.45)[0]), a)
    # Uruguay
    if 139 < t < 158:
        f.rotulo("MONTEVIDEO", -56.17, -34.86, 0, 145, vis(t, 144.6, 147.2), "la mitad del país", tam=44, punto=False); f.aro(-56.15, -34.83, 122, vis(t, 143.6, 147.2), pulso=143.8); f.aro(-55.54, -30.9, 70, vis(t, 147.5, 150.2), pulso=147.6)
        a = vis(t, 150.2, 157.9, .6)
        if a > 0:
            f.trazo(FRON, a, 4.6, ORO, ss(t, 150.3, 152.4), brillo=1.4)
            f.sprite(sprite_pais("SANTANA DO LIVRAMENTO", ("br",)), *(v.ll(-55.514, -30.862)[0] + [0, -95 * ESC]), vis(t, 152.4, 157.9)); f.sprite(sprite_pais("RIVERA", ("uy",)), *(v.ll(-55.566, -30.94)[0] + [0, 60 * ESC]), vis(t, 150.9, 157.9))
            u = ss(t, 155.3, 157.); A, B = np.array([-55.5445, -30.9035]), np.array([-55.5335, -30.8875]); b = vis(t, 155.0, 157.9, .35); f.trazo([A, B], b, 4., BLANCO, u, guion=11, brillo=.3); f.disco(v.ll(*(A + (B - A) * u))[0], 11, b, BLANCO)
    # Atacama
    if t > 157.5:
        [f.sprite(sprite_txt(x, 42, (1., .86, .62)), *(v.ll(-73.4, -22.6)[0] + [0, k * 50 * ESC]), vis(t, 160.9, 163.5, .4)) for k, x in enumerate(("DESIERTO DE", "ATACAMA"))]; f.aro(-69.07, -24.27, 118, vis(t, 164.2, 190, .6), pulso=164.4)
        a = ss(t, 164.9, 165.5); f.sprite(sprite_txt("¿?", 88, ORO), *(v.ll(-69.07, -24.27)[0] + [0, -205 * ESC]), a * (1 + .0 * t)); b = ss(t, 166.75, 167.3); f.sprite(sprite_boton("SÍGUEME PARA LA PARTE 3"), W / 2, H * .70, b, .94 + .06 * b)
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
