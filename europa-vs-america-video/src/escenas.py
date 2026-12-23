"""Europa contra América: todo el vídeo en función del tiempo, contado en pulsos de la música (99,384 por minuto)."""
import math, pickle, numpy as np, shapely
import geo
from engine import *
P = 60 / 99.384; DROP = 20 * P; DUR = 33 * P
NEG = "barlow-condensed-latin-700-normal"; ORO, RUBI, EUR = (1., .80, .30), (1., .22, .16), (.42, .60, 1.)
B = lambda n: n * P
def L(a, b, t): return float(liso(a, b, t))
def li(a, b, k): return a + (b - a) * k

# ---------- países recortados a su territorio principal, con su bandera ----------
UE = dict(DEU="de", FRA="fr", ITA="it", ESP="es", **{c: "eu" for c in "AUT BEL BGR HRV CYP CZE DNK EST FIN GRC HUN IRL LVA LTU LUX MLT NLD POL PRT ROU SVK SVN SWE".split()})
AM = dict(CAN="ca", MEX="mx", BRA="br", ARG="ar", COL="co", PER="pe", VEN="ve", CHL="cl", ECU="ec", BOL="bo", PRY="py", URY="uy", GTM="gt", CUB="cu", DOM="do", HTI="ht", HND="hn", SLV="sv", NIC="ni", CRI="cr", PAN="pa", JAM="jm", BLZ="bz", GUY="gy", SUR="sr", BHS="bs")
CAJAS = {"*UE": (-11.5, 34, 35, 71.5), "GBR": (-9, 49.5, 2.5, 61.2), "USm": (-130, 23, -60, 50), "USk": (-179.9, 50, -129, 72), "USh": (-161, 18, -154, 23), "CHL": (-78, -56.5, -66, -17), "ECU": (-82, -6, -75, 2), "*AM": (-170, -57, -30, 78)}
def extras(e):
    """geometrías recortadas (con caché) y caja de cada bandera"""
    p = f"{geo.CACHE}/ne/recortes2.pkl"
    if not os.path.exists(p):
        r = {}
        def corta(c, caja):
            a = float(geo.mx(caja[0])), float(geo.my(caja[3])), float(geo.mx(caja[2])), float(geo.my(caja[1])); o = []
            for g in e.paises[c]: q = shapely.make_valid(shapely.clip_by_rect(shapely.make_valid(g), *a)); o.append(shapely.MultiPolygon([y for x in getattr(q, "geoms", [q]) for y in getattr(x, "geoms", [x]) if y.geom_type == "Polygon"]))
            return tuple(o)
        for c in UE: r["f" + c] = corta(c, CAJAS["*UE"])
        r["fGBR"] = corta("GBR", CAJAS["GBR"])
        for c in ("USm", "USk", "USh"): r["f" + c] = corta("USA", CAJAS[c])
        for c in AM: r["f" + c] = corta(c, CAJAS.get(c, CAJAS["*AM"]))
        pickle.dump(r, open(p + str(os.getpid()), "wb")); os.replace(p + str(os.getpid()), p)
    e.extra = pickle.load(open(p, "rb")); C = {}
    for c, g in e.extra.items():
        m = max(g[2].geoms, key=lambda q: q.area); x0, y0, x1, y1 = m.bounds; w, h = x1 - x0, y1 - y0; f = 1.5; k = max(w / f, h)
        fw, fh = k * f, k
        if w / f < h: fw = max(w * 1.12, fw * .62)       # países altos: la bandera se estrecha en vez de perder los lados
        C[c] = ((x0 + x1) / 2, (y0 + y1) / 2, fw, fh)
    C["fUSm"] = (*C["fUSm"][:2], (geo.mx(-66.9) - geo.mx(-124.8)) * 1.0, C["fUSm"][3] * 0 + float(geo.my(24.5) - geo.my(49.4)) * 1.02); C["fUSk"] = C["fUSk"]
    e.cajas = C; e.band = {**{"f" + c: b for c, b in UE.items()}, "fGBR": "gb", **{"f" + c: b for c, b in AM.items()}, "fUSm": "us", "fUSk": "us", "fUSh": "us"}
US = ["fUSm", "fUSk", "fUSh"]; EUR5 = [("fDEU", 6, "ALEMANIA", 5.47, 10.3, 51.0), ("fGBR", 7, "REINO UNIDO", 4.27, -2.2, 53.4), ("fFRA", 8, "FRANCIA", 3.55, 2.4, 46.7), ("fITA", 9, "ITALIA", 2.70, 12.6, 42.9), ("fESP", 10, "ESPAÑA", 2.09, -3.8, 40.0)]
RESTO = ["f" + c for c in UE if c not in ("DEU", "FRA", "ITA", "ESP")]
FILAS = [["fCAN"], ["fMEX", "fGTM", "fBLZ", "fCUB", "fBHS", "fJAM", "fHTI", "fDOM"], ["fHND", "fSLV", "fNIC", "fCRI", "fPAN", "fCOL", "fVEN"], ["fECU", "fPER", "fGUY", "fSUR", "fBRA"], ["fBOL", "fPRY", "fCHL", "fARG", "fURY"]]

# ---------- cámara: (t, lon, lat, ancho°, inclinación°, rumbo°) ----------
A1 = Cam([(0, -78, 6, 122, 0, 0), (B(3.6), -78, 8, 114, 8, 0, "l"), (B(6.0), 4, 48.6, 41, 30, 0), (B(11.0), 3.5, 48.2, 37, 37, 4, "l"),
          (B(13.4), -30, 44, 118, 46, -38), (B(15.6), -36, 42, 124, 44, -44, "l"), (B(17.2), -76, 4, 112, 18, 0), (DROP + 1, -76, 5, 100, 24, 0, "l")])
A2 = Cam([(DROP - 1, -96.5, 33.5, 80, 24, 0), (DROP, -96.5, 33.8, 74, 29, 0, "l"), (B(24.4), -96.5, 34.4, 66, 38, 0, "l")])
A3 = Cam([(B(22), -97.5, 31.5, 65, 54, 22), (B(25), -97, 33.5, 61, 57, 6, "l")])
A4 = Cam([(B(23), -46, 30, 184, 26, 0), (B(29), -46, 32, 172, 30, 0, "l")])
A5 = Cam([(B(27), -95, 19, 116, 26, 0), (B(35), -97, 15, 140, 16, 0, "l")])
TOMAS = [(0, B(8.5), A1), (B(8.5), B(16), A1), (B(16), DROP, A1), (DROP, B(22), A2), (B(22), B(24), A3), (B(24), B(28), A4), (B(28), DUR + .1, A5)]
def toma(t): return max(0, sum(t >= q[0] - 1e-6 for q in TOMAS) - 1)
def pulso(t, a, k=7.): return math.exp(-(t - a) * k) if t >= a else 0.

def pinta(f, t):
    e = f.e; f.borders = 0.; i = toma(t); G = []; f.dim, f.desat, f.fade = .95, .05, L(-.2, .25, t)
    def pon(who, k, lift=0., col=BLANCO, edge=None, w=3., fl=None):
        if k <= .003 and lift < 1e-4: return
        f.groups.append(dict(who=who, k=k * .30, lift=lift, col=col, edge=k if edge is None else edge, wpx=w, on=min(1., k)))
        for n in who: f.flags[n] = (e.band[n], e.cajas[n], (k if fl is None else fl))
    def txt(s, y, size, a, col=BLANCO, x=540, track=.01, esc=1.): f.spr(e.text(s, NEG, px=240 if size > 100 else 140, track=track, shadow=.62), 0, 0, size * esc, a, 2, col, px=(x, y))
    def entra(a, b, d=.16): return L(a, a + d, t) * (1 - L(b - .16, b, t))
    golpe = lambda a, q=1.: 1 + .34 * q * pulso(t, a, 13)            # el texto cae sobre el golpe
    amp = ch = zo = fl = 0.
    def impacto(a, z=.05, s=.006, c=.005):
        nonlocal amp, ch, zo; q = pulso(t, a, 8); amp += s * q; ch += c * q; zo += z * pulso(t, a, 9)
    if i <= 2:
        # América, tranquila
        q = 1 - L(B(3.6), B(5.2), t); am = L(B(15.8), B(17), t)
        for j, c in enumerate(("fMEX", "fCOL", "fBRA", "fARG")):
            a = .25 + j * P * .62; k = L(a, a + .5, t) * q; pon([c], k * .92, .006 * pop(t, a, .5) * q, BLANCO, w=2.2)
        txt("AMÉRICA", 420, 190, entra(.12, B(4.0), .4), track=.04); txt("tranquila…", 560, 84, entra(B(1), B(4.0), .4), (.80, .90, 1.))
        # Europa se levanta país a país, un golpe por pulso
        f.noche = .66 * L(B(3.4), B(5.6), t); f.rojo = .55 * L(B(11), B(13), t) * (1 - .25 * am)
        sale = 1 - .0 * am; tot = 0.
        for c, b, n, v, lo, la in EUR5:
            k = L(B(b) - .10, B(b) + .16, t); tot += v * L(B(b), B(b) + .34, t); j = L(B(11), B(12), t); pon([c], k, li(.030, .020, j) * pop(t, B(b) - .06, .42) * sale, BLANCO, w=3.); impacto(B(b), .035, .004, .004)
            z = B(b + 1) if b < 10 else B(11.5); r = L(B(b) - .03, B(b) + .05, t) * (1 - L(z - .07, z - .02, t)); s_ = golpe(B(b), .8); txt(n, 1255, 120, r, track=.03, esc=s_); txt(f"${v:.2f}", 1400, 170, r, ORO, esc=s_)
        k = L(B(11.6), B(12.4), t); pon(RESTO, k * .95, .017 * pop(t, B(11.7), .5), EUR, w=2.); impacto(B(12), .05, .007, .006)
        tot += (27.08 - 18.08) * L(B(11.8), B(12.8), t); a = L(B(5.4), B(6), t) * (1 - L(B(15.4), B(16), t)); u_ = L(B(11.6), B(12), t)
        txt("LLEGA EUROPA", 300, 116, a * (1 - u_), track=.05); txt("UE + REINO UNIDO", 300, 116, a * u_, track=.04)
        txt(f"${tot:.1f} BILLONES" if tot < 27 else "$27 BILLONES", 440, 168, L(B(6), B(6.2), t) * a, ORO, esc=golpe(B(12), .8)); txt("PIB nominal 2026, en dólares · FMI", 1530, 42, a * .8, (.80, .86, .92), track=.02)
        # la amenaza cruza el Atlántico
        a = L(B(12), B(13), t) * (1 - .8 * L(B(18.3), B(19), t)) * (1 - L(DROP - .35, DROP - .1, t))
        if a > 0:
            O = np.array([(10, 51), (-2, 53), (2.4, 46.7), (12.6, 42.9), (-3.8, 40)]); D = np.array([(-99, 20), (-73, 7), (-52, -7), (-62, -31), (-79, 21), (-46, -17)]); fr = L(B(12), B(16.6), t) * 1.1
            def cam(n, u): o, d = O[n % 5], D[(n * 7) % 6]; j = (azar(n + 3) - .5) * 7; m = (azar(n + 8) - .5) * 7; return li(o[..., 0], d[..., 0] + j, u), li(o[..., 1], d[..., 1] + m, u) + np.sin(np.pi * u) * (9 + 8 * (azar(n + 5) - .5)), .8 + 13 * np.sin(np.pi * u) * (.7 + .5 * azar(n + 1))
            f.aire.extend(corriente(t, 54, cam, lambda u, n: (1., .26 + .20 * (1 - u), .12, liso(0, .05, u) * (1 - liso(.93, 1, u)) * (1 - liso(fr - .06, fr, u))), .42, .42, 6, a, pulsos=2, sombra=.25, hilo=.32, aura=.22))
        # América sola
        for c, b, n, v, lo, la in (("fBRA", 16.8, "BRASIL", 2.65, -96, -13), ("fMEX", 17.3, "MÉXICO", 2.18, -113, 9.5)):
            k = L(B(b) - .1, B(b) + .3, t) * (1 - .93 * L(B(18.4), B(18.9), t)); pon([c], k * .85, .009 * pop(t, B(b), .5) * (1 - L(B(18.4), B(19), t)), BLANCO, w=2.4); r = L(B(b), B(b) + .2, t) * (1 - L(B(19), B(19.3), t)); f.spr(e.text(n, NEG, px=140, track=.02, shadow=.85), lo, la + 3.4, 62, r, 1, lift=.012); f.spr(e.text(f"${v:.2f}", NEG, px=140, shadow=.85), lo, la - 3.4, 92, r, 1, ORO, lift=.012)
        a = entra(B(16.6), B(18.7), .25); txt("AMÉRICA SOLA", 330, 140, a, track=.03); txt("NO PUEDE…", 470, 140, a, RUBI, track=.03)
        a = entra(B(18.75), DROP + .3, .18); f.fade *= 1 - .72 * L(B(18.5), B(19.2), t) * 0; f.dim *= 1 - .75 * L(B(18.5), B(19.2), t)
        txt("PERO SE LES", 860, 150, a, track=.02); txt("OLVIDÓ ALGO…", 1010, 150, a, track=.02)
        k = L(B(18.8), DROP, t); q = .5 + .5 * math.sin(t * 38); pon(US, 0, 0, ORO, edge=k * (.45 + .4 * q), w=4.5, fl=0.); amp += .0035 * k * k; zo += .10 * k ** 3
    else:
        f.calor = 1.; f.foco = (float(geo.mx(-97)), float(geo.my(38))); f.dim, f.desat = 1., 0.; lat = max((pulso(t, B(n), 6) for n in range(20, 33)), default=0)
        us = li(0, 1, pop(t, DROP - .05, .5)); H_ = .075 * us
        for n in (20, 21, 22, 23, 24, 26, 28, 30, 32): impacto(B(n), .10 if n in (20, 24, 28) else .045, .012 if n == 20 else .005, .012 if n == 20 else .006)
        for b_, q in ((20, 1.), (22, .85), (24, .85), (28, .9)): fl = max(fl, q * pulso(t, B(b_), 7 if b_ == 20 else 11))
        f.rayos = (.5, .52, .20 + .16 * lat, .0 + .22 * max(pulso(t, B(n), 10) for n in (20, 22, 24, 28)))
        if i in (3, 4):
            pon(US, 1., (.062 if i == 3 else .070) * us + .006 * lat, ORO, w=4.5); a = 1.
            if i == 3: txt("EEUU", 390, 400, 1, BLANCO, track=.02, esc=golpe(DROP, 1.2)); 
            else: txt("$32.6", 330, 330, 1, BLANCO, esc=golpe(B(22), 1.)); txt("BILLONES", 530, 130, 1, BLANCO, track=.05, esc=golpe(B(22), .8)); txt("ÉL SOLO", 1330, 230, L(B(23) - .04, B(23) + .06, t), track=.04, esc=golpe(B(23), 1.))
        if i == 5:
            pon(US, 1., .052 + .004 * lat, ORO, w=3.4); k = 1.; pon(["fGBR", "fDEU", "fFRA", "fITA", "fESP"], k, .052 * 27.08 / 32.64 * .55, BLANCO, w=2.4); pon(RESTO, k, .052 * 27.08 / 32.64 * .55, EUR, w=2.)
            txt("MÁS QUE TODA LA UE", 310, 128, 1, track=.02, esc=golpe(B(24), .7)); txt("Y REINO UNIDO JUNTOS", 440, 128, L(B(25), B(25) + .1, t), track=.02, esc=golpe(B(25), .6))
            for b, n, v, x, q in ((26, "EEUU", "$32.6", 285, 210), (26.5, "UE + R. UNIDO", "$27", 800, 150)): r = L(B(b) - .04, B(b) + .06, t); s_ = golpe(B(b), .8); txt(v, 1130, q, r, BLANCO, x=x, esc=s_); txt(n, 1270, 70, r, BLANCO, x=x, track=.03, esc=s_)
            txt("PIB nominal 2026, en dólares · FMI", 1530, 42, .9, track=.02)
        if i == 6:
            pon(US, 1., .058 + .005 * lat, ORO, w=4.)
            for j, q in enumerate(FILAS): a = B(28.3) + j * P * .42; pon(q, L(a, a + .25, t), .026 * pop(t, a, .45), BLANCO, w=2.2)
            for b, n, y, q in ((29.5, "NO", 1080, 150), (30, "TOQUEN", 1225, 150), (31, "A MI", 1370, 150), (31.5, "CONTINENTE", 1505, 128)): f.spr(e.text(n, NEG, px=240, track=.02, shadow=.62), 0, 0, q * golpe(B(b), .6), L(B(b) - .04, B(b) + .06, t), 2, BLANCO, (0, .5), px=(40, y))
        f.fade *= 1 - L(DUR - .35, DUR, t)
    f.groups = _junta(f.groups); fr = t * 23
    f.golpe = (amp * math.sin(fr * 6.1 + 1), amp * .7 * math.sin(fr * 7.7), zo, ch); f.flash = (1., .95, .80, min(1., fl))
from engine import _agrupa
def _junta(gs):
    d = {}
    for g in gs:
        for c in g["who"]:
            if c in d and d[c]["k"] >= g["k"] and d[c]["lift"] >= g["lift"]: continue
            d[c] = {x: y for x, y in g.items() if x != "who"}
    return _agrupa(d)
