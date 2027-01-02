"""Cámara, tiempos y contenido de la parte 4. t = segundo de la voz montada (public/voz_montada.wav); el vídeo empieza OFF segundos antes.
Los tiempos salen de las palabras (publicar/palabras.json): si cambia la voz, todo se recoloca. Lo importante va entre x 86-918 e y 346-1344 (de 1080x1920)."""
from motor import *; from apagon import *
OFF = .7; VOZ = json.load(open(f"{RAIZ}/publicar/palabras.json")); MON = json.load(open(f"{RAIZ}/datos/montaje.json")); DUR = OFF + MON["fin"] + 2.6
PALIDO = (.74, .80, .95); ISLAS = "DOM HTI PRI JAM CUB BHS TTO".split()
_N = [q["p"].strip(".,;:¿?…").lower() for q in VOZ]
def d(frase, fin=False, desde=0.):
    """segundo en que la voz dice esa frase (o en que la termina), a partir de «desde»"""
    F = frase.lower().split(); i = next(i for i in range(len(_N)) if VOZ[i]["a"] >= desde and _N[i:i + len(F)] == F); return VOZ[i + len(F) - 1]["b"] if fin else VOZ[i]["a"]
T0 = MON["corte"] + .10; VUELVE = d("hubo que encenderlo") - .1      # el pestañazo de Cuba, y cuándo vuelve la luz
LADO, OTRO, UNA, CUAL, EMP, NOMBRE = d("De este lado"), d("De este otro"), d("Y una de las"), d("Cuál es"), d("Empecemos"), d("La isla se llama"); OCUPA, QUE, MIL, FR, DEUDA, NOES, HOY = d("Haití ocupa"), d("Qué pasó"), d("En mil"), d("Pero Francia"), d("y las deudas"), d("No es la única"), d("Hoy")
PR, DOCE, PERO, MARIA, FUE, MESES = d("Y al lado"), d("es doce"), d("Pero en dos"), d("el huracán"), d("Fue el"), d("la luz tardó"); BAJA, ONCE, TRI, SEC = d("Bajamos"), d("a solo once"), d("Es Trinidad"), d("Su secreto"); CRUZ, KIN, AZUL, AHI = d("Cruzamos"), d("Esta mancha"), d("al pie"), d("Ahí y")
BAH, CIEN, TRES, LUCE = d("Y más arriba"), d("Son cientos"), d("Y tres"), d("en esta lucecita"); YLA, ESTA, CUBA, FIJ, ASI, OCHO, PORQ, CENT, ESTEM, AFIN = d("Y la isla"), d("Es esta"), d("Cuba", desde=d("Es esta")), d("Fíjate"), d("Así se"), d("Al menos ocho"), d("Por qué"), d("Porque sus"), d("Este mapa es"), d("A finales"); MEX, NOI, LUZ, COR, FIN_ = d("Y ahora mira"), d("No hay ninguna isla"), d("hay una luz"), d("con forma"), d("Qué es")
CAM = Cam([(-2, -71.1, 18.9, 8.9), (LADO - .2, -71.1, 18.9, 8.5), (LADO + 1.0, -70.2, 19.15, 6.2), (OTRO - .1, -70.2, 19.15, 6.0), (OTRO + 1.0, -72.6, 19.4, 5.3), (UNA - .2, -72.6, 19.4, 5.1), (UNA + 1.9, -74.1, 19.4, 27.5), (EMP, -74.1, 19.3, 26.5),
 (EMP + 2.0, -71.1, 18.8, 8.9), (OCUPA, -71.1, 18.8, 8.5), (QUE, -71.1, 18.9, 8.2), (MIL + .8, -72.6, 19.4, 5.2), (NOES, -72.6, 19.4, 4.8), (HOY, -72.6, 19.4, 4.9), (PR - .1, -72.6, 19.4, 5.1),
 (PR + 1.5, -66.45, 18.2, 3.5), (DOCE - .1, -66.45, 18.2, 3.3), (DOCE + 1.7, -74.15, 20.0, 27.0), (PERO - .1, -74.15, 20.0, 26.2), (MARIA + .5, -66.2, 18.15, 5.4), (FUE, -66.3, 18.15, 4.6), (BAJA, -66.4, 18.2, 3.9),
 (ONCE - .1, -61.6, 10.55, 3.5), (TRI - .1, -61.6, 10.55, 3.0), (TRI + 1.4, -61.35, 10.45, 2.9), (SEC + 1.2, -61.35, 10.45, 2.6), (CRUZ, -61.38, 10.45, 2.5), (CRUZ + 2.0, -77.3, 18.1, 4.2), (KIN, -77.25, 18.1, 3.8), (KIN + 1.4, -76.8, 18.05, 2.0), (BAH, -76.78, 18.05, 1.75),
 (BAH + 1.9, -76.0, 24.0, 10.2), (TRES - .1, -76.1, 24.1, 9.4), (LUCE + .2, -77.4, 25.03, 2.4), (YLA, -77.4, 25.03, 2.2), (YLA + 1.9, -78.2, 21.0, 17.5), (ESTA + .7, -79.05, 21.2, 14.9), (PORQ, -79.05, 21.25, 14.4), (MEX - .1, -79.05, 21.3, 14.2),
 (MEX + 2.3, -91.7, 20.0, 9.5), (NOI, -91.9, 19.75, 7.0), (LUZ, -92.14, 19.4, 3.6), (COR - .1, -92.16, 19.36, 1.95), (COR + 1.3, -92.17, 19.36, 1.6, 0, 82), (DUR + 2, -92.17, 19.36, 1.45, 0, 82)])
def suave(P, n=12):
    """curva Catmull-Rom por los puntos"""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); r = []
    for i in range(1, len(Q) - 2):
        for u in np.linspace(0, 1, n, endpoint=False): r.append(.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * u + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * u * u + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * u ** 3))
    return np.array(r + [P[-1]])
def _ciclon(n=512):
    """nubes de un huracán visto desde arriba: brazos en espiral deshilachados y ojo; premultiplicado"""
    y, x = np.mgrid[:n, :n].astype(np.float32); x, y = (x - n / 2) / (n / 2), (n / 2 - y) / (n / 2); r = np.hypot(x, y) + 1e-4; th = np.arctan2(y, x); g = np.random.default_rng(61); ru = np.zeros((n, n), np.float32)
    for m, w in ((8, .4), (16, .3), (32, .2), (64, .1)): u = cv2.resize(g.random((m * 2, m), np.float32), (512, 512), interpolation=cv2.INTER_CUBIC); u = np.hstack([u, u[:, :1]]); ph = (th + 2.6 * np.log(r)) % (2 * np.pi) / (2 * np.pi) * 512; ru += w * cv2.remap(u, ph.astype(np.float32), np.clip(r * 511, 0, 511).astype(np.float32), cv2.INTER_LINEAR)
    br = .5 + .5 * np.cos(2 * (th + 2.6 * np.log(r)) + 2.2 * (ru - .5)); den = np.clip(np.exp(-(r / .30) ** 2) * 1.15 + br ** 1.5 * np.exp(-(r / .58) ** 2) * 1.05, 0, 1) * (.45 + 1.0 * ru) * np.clip((1 - r) / .25, 0, 1); den *= np.clip((r - .028) / .035, 0, 1); den = np.clip(G(den, 1.2), 0, .97); lu = .62 + .38 * np.clip(ru * 1.5 - .1, 0, 1); return np.dstack([den * lu * .90, den * lu * .95, den * lu, den]).astype(np.float32)
CICLON = _ciclon()

MARIA_T = suave([(-62.6, 16.3), (-64.0, 17.1), (-64.9, 17.6), (-65.9, 18.05), (-66.9, 18.5), (-68.4, 19.2), (-70.2, 20.2)])      # centro aproximado: Santa Cruz, Yabucoa, Arecibo
CENTRALES = [("Mariel", -82.75, 23.02), ("Santa Cruz del Norte", -81.93, 23.16), ("Guiteras", -81.53, 23.08), ("Cienfuegos", -80.45, 22.16), ("Nuevitas", -77.26, 21.55), ("Felton", -75.58, 20.74), ("Renté", -75.87, 20.0)]
def sobre(q, u): e = u * (len(q) - 1); i = min(len(q) - 2, int(e)); return q[i] + (q[i + 1] - q[i]) * (e - i)
def dato(f, s, sub, a, y=.232, x=.5, tam=70):
    f.sprite(sprite_txt(s, tam, BLANCO), W * x, H * y, a)
    if sub: f.sprite(sprite_txt(sub, tam * .72, ORO, 700), W * x, H * y + tam * 1.12 * ESC, a)
def pinta(f, t):
    v = f.v; g = v.w * 360; L = lambda c, a, b, dd=.6, tz=None, col=ORO, k=1.: f.limite(c, vis(t, a, b, dd) * k, 1. if tz is None else ss(t, a, a + tz), col)
    if v.caja()[1] < float(geo.my(24.4)) and geo.mx(-79.9) > v.caja()[0] and geo.mx(-87.7) < v.caja()[2] and g > 4: k = ss(g, 4, 7.5); aplica(f, 1 - .55 * k * mascara(v, "USA", .1, 2)); f.fondo = .5      # Florida, más tenue: aquí no se habla de ella
    # gancho
    if t < EMP + .6:
        a = vis(t, -1, LADO - .1, .4); f.sprite(sprite_txt("El Caribe de noche", 66, BLANCO), W / 2, H * .205, a); f.sprite(sprite_txt("Parte 4", 54, ORO), W / 2, H * .205 + 66 * ESC, a)
        L("HTI", -1, LADO + .4, .5); L("DOM", -1, OTRO + .3, .5); L("DOM", OTRO, UNA + .5, .4, col=PALIDO, k=.5); L("HTI", LADO, OTRO + .3, .4, col=PALIDO, k=.5); L("HTI", OTRO, UNA + .5, .4)
        x = d("casi todos"); dato(f, "99,5 %", "tiene electricidad", vis(t, x, OTRO + .1, .3)); x = d("casi la mitad"); dato(f, "54 %", "tiene electricidad", vis(t, x, UNA + .1, .3))
        x = d("se apagó entera"); f.gana *= 1 - .75 * vis(t, x, x + 1.9, .7); [L(c, CUAL + .1 + .17 * i, EMP + .4, .5, 1.) for i, c in enumerate(ISLAS)]
    # La Española
    if EMP < t < PR + 1:
        x, y = d("Haití", desde=NOMBRE), d("República"); L("HTI", NOMBRE + .2, y, .5, 1.); L("DOM", NOMBRE + .2, OCUPA, .5, 1.); L("HTI", y - .3, HOY - .2, .5) if t > y - .3 else None; L("DOM", OCUPA - .4, PR + .4, .5, col=PALIDO, k=.45); L("HTI", HOY - .5, PR + .5, .5)
        dato(f, "La Española", None, vis(t, d("La Española"), OCUPA - .1, .35), .245, tam=72); f.sprite(sprite_txt("Haití", 56, BLANCO), *(v.ll(-72.95, 20.35)[0]), vis(t, x, OCUPA - .1, .3)); f.sprite(sprite_txt("Rep. Dominicana", 56, BLANCO), *(v.ll(-69.9, 17.25)[0]), vis(t, y, OCUPA - .1, .3))
        x, y = d("más de un tercio"), d("una décima"); dato(f, "36 %", "de la isla", vis(t, x, QUE + .1, .3), .235, .27); dato(f, "11 %", "de su luz", vis(t, y, QUE + .1, .3), .235, .68)
        r = 2.9 * ss(t, MIL + .2, MIL + 2.0); z = 1 - ss(t, NOES - .3, NOES + 1.2)
        if r > .02 and z > 0: f.amanece(f.onda(-72.6, 18.95, r, .5 + r * .8) * ss(r, 0, .6) * z)
        dato(f, "1804", "independencia de Haití", vis(t, d("mil ochocientos"), FR + .1, .35)); dato(f, "150 millones de francos", "exige Francia en 1825", vis(t, d("exigió"), DEUDA + .1, .35), tam=62)
        a = vis(t, DEUDA + .15, NOES + 1.3, .35); u = ss(t, d("duraron"), d("cuarenta y siete", True)); xa, xb, y = W * .20, W * .73, H * .262; f.trazo([(xa, y), (xb, y)], a * .3, 3, BLANCO, px=True, brillo=0); f.trazo([(xa, y), (xb, y)], a, 5, ORO, u, px=True) if u > .002 else None
        f.disco((xa, y), 9, a, BLANCO); f.sprite(sprite_txt("1825", 56, BLANCO), xa, y - 52 * ESC, a); f.disco((xb, y), 9, a * u, ORO); f.sprite(sprite_txt("1947", 56, ORO), xb, y - 52 * ESC, a * ss(t, d("cuarenta y siete"), d("cuarenta y siete") + .4))
        dato(f, "10 redes eléctricas", "sin conexión entre sí", vis(t, d("tiene diez"), PR + .2, .35), tam=64)
    # Puerto Rico
    if PR - .2 < t < BAJA + 1.2:
        f.gana *= 1 - .5 * (vis(t, PR + .5, DOCE + .9, .8) + vis(t, PERO + .2, BAJA + 1.0, .8))
        L("PRI", PR + .8, DOCE + .6, .5, 1.2); f.sprite(sprite_txt("Puerto Rico", 70, BLANCO), W / 2, H * .262, vis(t, d("Puerto Rico"), DOCE + .4, .3))
        a = vis(t, DOCE + .9, PERO + .2, .4); [f.limite(c, a) for c in ("PRI", "CUB")]; y = d("tanta luz"); f.sprite(sprite_txt("Cuba", 54, BLANCO), *(v.ll(-78.6, 23.9)[0]), a); f.sprite(sprite_txt("Puerto Rico", 50, BLANCO), *(v.ll(-67.9, 16.4)[0]), a)
        [f.aro(lo, la, r, vis(t, y, PERO + .1, .35), pulso=y) for lo, la, r in ((-66.4, 18.2, 58),)]
        L("PRI", MARIA - .3, BAJA + .4, .6, col=PALIDO, k=.7); u = np.clip((t - MARIA + .5) / (FUE + 1.1 - MARIA), 0, 1); u = float(u)
        if t > MARIA - .6:
            m = mascara(v, "PRI", .12); x = d("dejó a oscuras"); r = campo(v, 5.); k = np.clip((t - x + .5 - r * .9) / .7, 0, 1); q = np.clip((t - MESES - .5 - r * 2.0) / .9, 0, 1); aplica(f, 1 - m * k * (1 - q)); f.fondo = min(f.fondo, .15)
            a = vis(t, MARIA - .5, FUE + 1.0, .6)
            if a > 0:
                c = v.ll(*sobre(MARIA_T, u))[0]; k = 2 * 1.15 * v.px_grado() * 1.25 / 512; q = np.radians(t * 95); C, S_ = k * math.cos(q), k * math.sin(q); Z = np.float32([[C, S_, c[0] - 256 * (C + S_)], [-S_, C, c[1] - 256 * (C - S_)]]); f.sp.append((cv2.warpAffine(CICLON, Z, (W, H), flags=cv2.INTER_LINEAR if k > .5 else cv2.INTER_AREA), 0, 0, a * .80))      # gira al revés que el reloj: hemisferio norte
            dato(f, "Huracán María", "septiembre de 2017", vis(t, MARIA + .1, FUE + .3, .35)); dato(f, "Casi 11 meses", "hasta que volvió la luz a todos", vis(t, d("casi once"), BAJA + .3, .35), tam=66)
    # Trinidad
    if BAJA + .2 < t < CRUZ + 1.2:
        L("VEN", BAJA + 1.0, SEC + .3, .6, col=PALIDO, k=.6); L("TTO", BAJA + 1.2, CRUZ + .3, .6, 1.4); P = [(-61.8549, 10.6409), (-61.7648, 10.6715)]; a = vis(t, ONCE, TRI + .5, .35)
        f.aro(-61.81, 10.656, 40, a, pulso=ONCE); f.sprite(sprite_txt("11 km", 64, ORO), *(v.ll(-61.81, 10.656)[0] + [0, -92 * ESC]), a); f.sprite(sprite_txt("Venezuela", 50, PALIDO), *(v.ll(-62.35, 10.35)[0]), vis(t, d("de Venezuela"), TRI + .6, .3))
        f.sprite(sprite_txt("Trinidad", 72, BLANCO), W * .5, H * .245, vis(t, TRI + .1, CRUZ + .2, .35)); a = vis(t, d("de ahí sale"), CRUZ + .2, .35); f.aro(-61.475, 10.40, 78, a, pulso=d("de ahí sale")); f.sprite(sprite_txt("Central de gas de Point Lisas", 50, ORO), W * .5, H * .245 + 76 * ESC, a); f.gana *= 1 - .62 * vis(t, ONCE - .8, CRUZ + .9, .9)
    # Jamaica
    if CRUZ + .4 < t < BAH + 1.2:
        L("JAM", CRUZ + 1.2, BAH + .2, .6, 1.3); f.sprite(sprite_txt("Jamaica", 70, BLANCO), W / 2, H * .262, vis(t, d("Jamaica"), KIN + .5, .3)); f.rotulo("Kingston", -76.793, 17.985, 10, 170, vis(t, d("Kingston"), AHI + 2.6, .35), tam=48)
        r = .62 * ss(t, AZUL + .1, AZUL + 1.2); z = 1 - ss(t, AHI - .1, AHI + 1.1)
        if r > .01 and z > 0: f.amanece(f.onda(-76.60, 18.10, r, .12 + r * .8) * ss(r, 0, .2) * z)
        f.sprite(sprite_txt("Montañas Azules", 50, BLANCO), *(v.ll(-76.60, 18.10)[0] + [0, -150 * ESC]), vis(t, AZUL + .3, AHI + .3, .35)); f.aro(-76.80, 18.01, 150, vis(t, AHI + .2, BAH + .1, .4), pulso=AHI + .3)
    # Bahamas
    if BAH + .2 < t < YLA + 1.2:
        r = 5.2 * ss(t, BAH + 1.0, BAH + 2.6); z = 1 - ss(t, TRES - .2, TRES + 1.2)
        if r > .02 and z > 0: f.amanece(f.onda(-76.0, 24.2, r, .6 + r * .7) * ss(r, 0, .6) * z)
        L("BHS", BAH + 1.0, TRES + 1.0, .6, col=PALIDO, k=.6); f.sprite(sprite_txt("Bahamas", 70, BLANCO), W / 2, H * .225, vis(t, d("las Bahamas"), TRES + .1, .35)); f.gana *= 1 + .5 * vis(t, TRES, YLA + .4, .7)
        f.aro(-77.35, 25.04, 110, vis(t, LUCE + .1, YLA + .3, .35), pulso=LUCE + .2); f.sprite(sprite_txt("Nasáu", 60, BLANCO), *(v.ll(-77.35, 25.04)[0] + [0, -170 * ESC]), vis(t, d("Nasáu") - .1, YLA + .3, .3))
    # Cuba: llega encendida, pestañazo, apagón
    if YLA + .5 < t < MEX + 2.4:
        osc = ss(t, T0 + 1.1, T0 + 1.7) * (1 - ss(t, VUELVE, VUELVE + 2)); f.limite("CUB", vis(t, ESTA, MEX + 1.2, .6) * (.95 - .45 * osc), ss(t, ESTA, ESTA + 1.4)); apagon(f, "CUB", t, T0, VUELVE); f.fondo = f.fondo + (.10 - f.fondo) * ss(t, ESTA, FIJ)
        foco = vis(t, ESTA, MEX + 1.2, 1.1) * .5; mi = d("la mitad de la electricidad"); m = mascara(v, "CUB"); q = 1 - foco * (1 - m); x = vis(t, d("apenas") - .2, MEX + .8, .8)
        if x > 0: q = q * (1 - m * x * .5)      # a la mitad: 1320 de 2550 MW
        aplica(f, q); dato(f, "Cuba", None, vis(t, CUBA - .05, T0 + 1.35, .3), .285, tam=80); dato(f, "8 apagones nacionales", "de enero a septiembre de 2026", vis(t, d("ocho veces", desde=ASI) - .1, VUELVE + .2, .35), tam=62)
        for i, (n, lo, la) in enumerate(CENTRALES):
            x = CENT + .3 + .13 * i; a = vis(t, x, ESTEM + .1, .3); av = d("se averían") + .12 * (i * 3 % 7); mal = i in (1, 2, 4, 5) and t > av; f.disco(v.ll(lo, la)[0], 17, a * .30, ROJO if mal else NARANJA); f.disco(v.ll(lo, la)[0], 9, a, ROJO if mal else NARANJA)
        dato(f, "Centrales térmicas", None, vis(t, CENT + .4, ESTEM + .1, .35), .275, tam=60); dato(f, "Luces de 2016", None, vis(t, ESTEM + .3, AFIN + .1, .35), .275, tam=62); dato(f, "1.320 de 2.550 MW", "previsto el 26 de diciembre de 2026", vis(t, d("apenas"), MEX + .3, .35), tam=62)
    # avance de la parte 5
    if t > MEX + .6:
        L("MEX", MEX + 1.2, LUZ + .4, .7, col=PALIDO, k=.55); f.sprite(sprite_txt("México", 56, PALIDO), *(v.ll(-90.6, 18.2)[0]), vis(t, d("México"), NOI + 1.2, .35)); f.aro(-92.17, 19.36, 120, vis(t, d("en medio del mar"), LUZ + .3, .4), pulso=d("en medio del mar"))
        f.sprite(sprite_txt("Sígueme para la parte 5", 72, ORO), W / 2, H * .565, ss(t, FIN_ + .5, FIN_ + 1.0))

# ---------- subtítulos ----------
def _grupos():
    P = json.load(open(f"{RAIZ}/publicar/palabras.json")); g = [[]]
    for p in P:
        n = " ".join(q["p"] for q in g[-1] + [p])
        if g[-1] and (len(g[-1]) >= 4 or len(n) > 22 or g[-1][-1]["p"][-1] in ".,:;?…"): g.append([])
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
    T = n / fps; t = T - OFF; f = Cuadro(CAM.at(t), t); pinta(f, t); subtitulo(f, t); o = compone(f, n); k = min(1, .35 + T / .5) * (1 - ss(T, DUR - .5, DUR)); return o if k >= 1 else (o * k).astype(np.uint8)
