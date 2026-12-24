"""20 tomas en tiempo de guion; src/tiempos.py las ajusta a public/voz.wav."""
import numpy as np, shapely
from shapely.geometry import shape, Polygon
import geo
from tiempos import corre, ANDORRA
from engine import *
AF16 = "BWA BFA BDI CAF TCD SWZ ETH LSO MWI MLI NER RWA SDS UGA ZMB ZWE".split()
FRIO = (.62, .80, .90)

# ---------- geometría propia ----------
def suave(p, n=14):
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); r = []
    for i in range(1, len(q) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = q[i - 1:i + 3]; r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack([*r, p[-1:]])
def rio(nombres, caja):
    b = shapely.box(*caja); return [np.array(q.coords)[:, :2] for f in geo.ne("ne_10m_rivers_lake_centerlines") if f["properties"].get("name") in nombres for q in getattr(shape(f["geometry"]), "geoms", [shape(f["geometry"])]) if q.intersects(b)]
def cadena(trozos, a, z):
    """encadena tramos de río desde a hasta z por el extremo más próximo"""
    T = [t for t in trozos if len(t) > 1]; r = [np.array([a], float)]; p = np.array(a, float)
    while T:
        d = [min(np.hypot(*(t[0] - p)), np.hypot(*(t[-1] - p))) for t in T]; i = int(np.argmin(d))
        if d[i] > .6: break
        t = T.pop(i); t = t if np.hypot(*(t[0] - p)) <= np.hypot(*(t[-1] - p)) else t[::-1]
        if np.hypot(*(t[-1] - np.array(z))) < np.hypot(*(p - np.array(z))): r.append(t); p = t[-1]
    return np.vstack(r)
def lon_lat(ring): a = np.array(ring); x, y = geo.inv(a[:, 0], a[:, 1]); return np.c_[x, y]
def preparar(E):
    P = E.paises; M = lambda pts: Polygon(np.c_[geo.mx(np.array(pts)[:, 0]), geo.my(np.array(pts)[:, 1])]); X = E.extra; G = {}
    # Departamento del Litoral: costa del Loa al paralelo 24° S (tratado de 1874)
    lit = P["CHL"][0].intersection(M([(-71.5, -21.43), (-70.05, -21.43), (-69.54, -21.66), (-68.9, -21.35), (-68.4, -21.05), (-66.3, -20.9), (-66.3, -24), (-71.5, -24)])); lit = max(getattr(lit, "geoms", [lit]), key=lambda q: q.area); X["LIT"] = geo.niveles(lit, -23)
    c = lon_lat(shapely.simplify(lit, 1e-5).exterior.coords)[:-1]; i = int(np.argmin(np.hypot(c[:, 0] + 70.06, c[:, 1] + 21.43))); c = np.roll(c, -i, 0); j = int(np.argmin(np.hypot(c[:, 0] + 70.5, c[:, 1] + 24.0))); a, b = c[:j + 1], np.vstack([c[j:], c[:1]])[::-1]; G["costa"] = a if a[:, 0].mean() < b[:, 0].mean() else b
    # río Paraguay (frontera) + Paraná + Río de la Plata
    r = lon_lat(shapely.simplify(max(getattr(P["PRY"][0], "geoms", [P["PRY"][0]]), key=lambda q: q.area), 1.5e-5).exterior.coords)[:-1]; i = int(np.argmin(np.hypot(r[:, 0] + 57.67, r[:, 1] + 25.29))); r = np.roll(r, -i, 0); j = int(np.argmin(np.hypot(r[:, 0] + 58.6, r[:, 1] + 27.31))); a, b = r[:j + 1], np.vstack([r[j:], r[:1]])[::-1]; a = a if len(a) < len(b) and a[:, 1].max() < -25 else b
    G["parana"] = np.vstack([[(-57.62, -25.24)], a, cadena(rio(("Paraná",), (-61, -34.1, -58.3, -27.31)), a[-1], (-58.45, -34.01))[1:], suave([(-58.45, -34.01), (-58.2, -34.42), (-57.4, -34.85), (-56.2, -35.3), (-54.8, -35.7), (-53.0, -36.3)])[1:]])
    G["rin"] = np.vstack([suave([(2.6, 52.35), (3.4, 52.08), (4.08, 51.98), (4.5, 51.88), (4.99, 51.82)]), cadena(rio(("Rhine",), (4.9, 48.9, 8.6, 52)), (4.99, 51.82), (8.23, 48.97))[1:], [q for q in cadena(rio(("Rhin",), (7.4, 47.4, 8.9, 49)), (8.23, 48.97), (7.6, 47.5))[1:] if True]]); k = int(np.argmin(np.hypot(G["rin"][:, 0] - 7.59, G["rin"][:, 1] - 47.56))); G["rin"] = G["rin"][:k + 1]
    G["persico"] = suave([(64.4, 39.9), (61.9, 37.7), (59.7, 35.9), (58.4, 32.6), (57.2, 29.6), (56.4, 27.1), (57.4, 25.3), (60.6, 23.4)]); G["nepal"] = [suave([(89.6, 18.5), (88.2, 21.6), (87.9, 24.2), (87.25, 26.5)]), suave([(86.2, 17.6), (85.2, 20.2), (84.7, 23.4), (84.9, 27.0)]), suave([(83.6, 15.6), (81.9, 18.4), (81.8, 23.0), (83.4, 27.5)])]
    X["CAS"] = P.pop("_CAS"); q = X["CAS"][2].buffer(-2e-4).buffer(2e-4); G["caspio"] = lon_lat(max(getattr(q, "geoms", [q]), key=lambda y: y.area).exterior.coords)      # sin ensenadas más finas que la línea
    for f in geo.ne("ne_10m_lakes"):
        if "Titicaca" in (f["properties"].get("name") or ""): g = shape(f["geometry"]); X["TIT"] = shapely.transform(g, lambda a: np.c_[geo.mx(a[:, 0]), geo.my(a[:, 1])])
    G["leso"] = [suave(q) for q in ([(28.25, -29.55), (30.6, -29.9), (33.2, -30.2)], [(28.2, -29.6), (27.6, -32.2), (27.6, -35.6)], [(28.1, -29.5), (24.0, -30.2), (18.5, -31.4), (15.4, -32.0)], [(28.3, -29.4), (30.0, -27.0), (33.5, -25.8), (36.5, -25.6)])]
    G["asia"] = [suave(q) for q in ([(63.5, 23.2), (66.6, 25.3), (66.4, 29.5), (66.2, 32.8)], [(88.8, 18.0), (88.1, 22.0), (85.2, 27.6)], [(91.0, 18.2), (90.4, 22.6), (90.4, 27.2)], [(108.6, 15.8), (106.0, 17.2), (103.5, 18.9)], [(120.2, 37.8), (117.0, 39.5), (111.6, 43.6), (107.0, 46.6)])]
    E.G = G
    for c in "TIT CAS LIT".split(): E.extra[c] = X[c]
def T(E): return dict(buque=E.img("buque", buque), estela=E.img("estela", estela), icono=E.img("icono", icono), anillo=E.img("anillo", anillo), punto=E.img("punto", punto), equis=E.img("equis", equis))
def en(pts, u):
    """posición y rumbo a lo largo de una ruta"""
    p = np.asarray(pts, float); q = np.c_[geo.mx(p[:, 0]), geo.my(p[:, 1])]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; f = lambda s: np.array([np.interp(s, d, q[:, 0]), np.interp(s, d, q[:, 1])]); L = d[-1]; a, b, c = f(u * L), f(max(0, u - .02) * L), f(min(1, u + .02) * L); lo, la = geo.inv(*a); return float(lo), float(la), -math.atan2(c[0] - b[0], -(c[1] - b[1]))

# ---------- tomas ----------
def t01(f, t):
    e, g, w = f.e, f.e.G, f.v.w * 360; x = T(e); far = ss(t, 1.9, 2.75); f.dim, f.desat, f.borders = 1 - .34 * far, .22 * far, .30 * far
    # gancho: el buque navega… y al alejarse se ve que está en mitad de los Andes
    lo, la = -69.190 + .017 * t, -15.862 - .013 * t; rt = -math.atan2(.017, -.013); a = 1 - ss(t, 1.75, 2.25); s = .40 * .36 / w
    f.spr(x["estela"], lo, la, s * 2.3, a * .85, rot=rt, pivot=(.5, .94)); f.spr(x["buque"], lo, la, s, a, rot=rt, pivot=(.5, .5))
    f.spr(x["icono"], lo, la, 128, ss(t, 1.8, 2.3) * (1 - ss(t, 5.3, 5.9)), 1, rot=-.25)
    b = out(t, 2.85, .8); dentro = ss(t, 11.6, 12.6); r = 1 - ss(t, 5.0, 5.5)
    f.grupo("BOL", b, .034 * pop(t, 2.95, .8), w=4.5)
    q = ss(t, 5.4, 6.8) * (1 - ss(t, 9.6, 11.0)); f.pais("BOLIVIA", -64.6 - 2.5 * q, -16.9 - 2.0 * q, .085 * (1 - .38 * q), out(t, 3.0, .5), .036, wref=24)
    for lado, tras, ent in ((1, .050, -.75), (-1, .062, -.45)):      # «tiene barcos»: dos escoltas se suman a la formación
        k = tras + .22 * (1 - ss(t, ent, ent + 1.5)); d = np.array([.017, -.013]) / math.hypot(.017, .013); u, v = lo - d[0] * k - d[1] * lado * .052, la - d[1] * k + d[0] * lado * .052
        f.spr(x["estela"], u, v, s * 1.5, a * .7, rot=rt, pivot=(.5, .94)); f.spr(x["buque"], u, v, s * .66, a, rot=rt, pivot=(.5, .5))
    # el Litoral perdido
    li = out(t, 6.0, .7); per = ss(t, 11.0, 12.7)
    if li > 0:
        f.grupo("LIT", li * (1 - .1 * per) * (1 - ss(t, 12.6, 13.4)), .030 * pop(t, 6.0, .7) * (1 - ss(t, 12.0, 13.0)), col=tuple(np.array(AMBAR) * (1 - per) + np.array(ROJO) * per), w=4)
        f.linea("costa", g["costa"], CIAN, li * (1 - ss(t, 11.0, 11.6)), 13, None, fin=ss(t, 7.2, 8.8), lift=.031)
        a = vis(t, 7.25, 9.75); f.cifra(f"{int(round(400 * ss(t, 7.3, 8.7) / 10) * 10)} km", 215, 985, 135, a, CIAN); f.agua("Océano Pacífico", -72.35, -25.4, .056, vis(t, 6.2, 10.0), wref=9.5)
    if t > 9.3:
        f.cifra("1879", 770, 1330, 250, vis(t, 9.95, 12.6), BLANCO, "barlow-condensed-latin-700-normal"); ch = out(t, 11.0, .8); f.grupo("CHL", ch * .55, 0, col=ROJO, edge=ch * .7, w=3, on=ch * .7); f.pais("CHILE", -70.15, -27.6, .062, ch, wref=17, rot=math.radians(82), track=.3)
        c = vis(t, 13.1, 14.8, .4); f.grupo("BOL", 0, 0, edge=c * (.55 + .45 * math.sin((t - 13.1) * 7) ** 2), w=9)
def t02(f, t):
    x = T(f.e); f.dim, f.desat, f.borders = .92, .06, .22; k = 1 - ss(t, 15.0, 16.0); f.grupo("BOL", k * .5, 0, edge=.35 + .5 * k, w=3, on=.4 * k)
    lo, la = -69.22 + .032 * (t - 14.45), -15.80 - .028 * (t - 14.45); rt = -math.atan2(.032, -.028); a = out(t, 15.55, .6)
    f.spr(x["estela"], lo, la, .30, a * .75, rot=rt, pivot=(.5, .93)); f.spr(x["buque"], lo, la, .15, a, rot=rt)
    f.agua("Lago Titicaca", -69.56, -15.80, .060, vis(t, 16.0, 17.75), rot=math.radians(-32)); f.cifra(f"{3800 * ss(t, 16.9, 18.3):,.0f}".replace(",", ".") + " m", 540, 430, 230, vis(t, 16.95, 19.6), BLANCO, "barlow-condensed-latin-700-normal")
def t03(f, t):
    f.dim, f.desat, f.borders = .74, .35, .22; k = out(t, 20.7, .9); b = 1 - ss(t, 19.6, 20.6); f.grupo("BOL", max(b, k), .02 * max(b, k), w=2.6); r = [c for c in geo.SINMAR if c != "BOL"]; o = sorted(r, key=lambda c: f.e.paises[c][0].centroid.x); n = 6
    for i in range(n): q = out(t, 20.75 + .16 * i, .6); f.grupo(o[i * len(o) // n:(i + 1) * len(o) // n], q, .012 * q, w=2.4)
    f.cifra(str(int(round(44 * ss(t, 20.7, 22.0)))), 270, 1160, 400, vis(t, 20.75, 24.2, .4), AMBAR, "barlow-condensed-latin-700-normal"); f.cifra("PAÍSES SIN MAR", 270, 1360, 62, vis(t, 21.3, 24.2, .4), track=.06)
def t04(f, t):
    e, g = f.e, f.e.G; x = T(e); f.dim, f.desat, f.borders = .74, .22, .30; b = 1 - ss(t, 24.6, 25.4); f.grupo("BOL", .5 + .5 * b, .016 * b, w=3, on=b); k = out(t, 24.85, .7); z = ss(t, 28.2, 29.2)
    f.grupo("PRY", k * (1 - .35 * z), .036 * pop(t, 24.85, .8) * (1 - .55 * z), w=4.5); f.pais("PARAGUAY", -59.3, -22.6, .078, k * (1 - .4 * z), .04, wref=13)
    ar = out(t, 30.7, .7); f.grupo("ARG", ar * .5, 0, col=FRIO, edge=ar * .7, w=3, on=ar * .75); f.pais("ARGENTINA", -62.7, -34.1, .062, ar, wref=13)
    u = ss(t, 28.25, 31.7) * .985; f.linea("parana", g["parana"], CIAN, ss(t, 28.1, 28.4), 8, .030, fin=u + .004, lift=.0); lo, la, rt = en(g["parana"], u); a = pop(t, 27.0, .5)
    f.spr(x["icono"], lo, la, 150 * max(a, 0), min(1, a), 1, rot=rt * ss(t, 28.2, 28.7) if t < 28.7 else rt, lift=.037 * (1 - z)); f.agua("Océano Atlántico", -55.0, -39.6, .050, ss(t, 30.0, 30.8), wref=13)
def t05(f, t):
    f.dim, f.desat, f.borders = .74, .35, .26; o = sorted(AF16, key=lambda c: -f.e.paises[c][0].centroid.y)
    for i in range(6): q = out(t, 32.75 + .13 * i, .55); f.grupo(o[i * 16 // 6:(i + 1) * 16 // 6], q, .022 * q, w=3)
    f.cifra(str(int(round(16 * ss(t, 32.8, 33.9)))), 250, 1290, 380, out(t, 32.8, .4), AMBAR, "barlow-condensed-latin-700-normal")
def t06(f, t):
    f.dim, f.desat, f.borders = .74, .28, .30; k = out(t, 34.95, .7); f.grupo("ETH", k, .040 * pop(t, 34.95, .8), w=5); f.pais("ETIOPÍA", 39.3, 8.6, .100, k, .044, wref=18)
    f.cifra(f"+{120 * ss(t, 35.9, 37.4):.0f} millones", 540, 420, 190, vis(t, 35.9, 40.6), BLANCO, "barlow-condensed-latin-700-normal"); f.agua("Mar Rojo", 40.6, 16.6, .046, .9, wref=18, rot=math.radians(-52)); f.agua("Océano Índico", 45.3, -5.7, .046, .9, wref=18)
def t07(f, t):
    e, g = f.e, f.e.G; x = T(e); f.dim, f.desat, f.borders = .74, .25, .30; k = out(t, 41.0, .7); f.grupo("LSO", k, .046 * pop(t, 41.0, .8), w=5); z = ss(t, 43.4, 44.6); f.pais("LESOTO", 28.25, -29.55, .080, k * (1 - .999 * ss(t, 44.0, 44.4)), .05, wref=5.2); f.pais("LESOTO", 26.3, -27.95, .050, ss(t, 44.0, 44.5), .02)
    s = out(t, 42.7, .8); f.grupo("ZAF", s * .7, 0, col=FRIO, edge=s * .8, w=4, on=s * .8); f.pais("SUDÁFRICA", 23.2, -32.35, .072, ss(t, 43.4, 44.2), wref=22)
    for i, r in enumerate(g["leso"]):
        u = .60 * ss(t, 46.75 + .12 * i, 47.5 + .12 * i); lim = (.36, .50, .62, .34)[i]; u = u / .60 * lim; b = ss(t, 47.6, 47.9); f.linea(f"leso{i}", r, tuple(np.array(CIAN) * (1 - b) + np.array(ROJO) * b), ss(t, 46.7, 47), 7, .030, fin=u); lo, la, _ = en(r, lim); q = pop(t, 47.55 + .07 * i, .4); f.spr(x["equis"], lo, la, 74 * max(q, 0), min(1, max(q, 0)), 1, col=ROJO)
ROT8 = [("ZMB", "ZAMBIA", 26.6, -14.6, 49.15, .052), ("BWA", "BOTSUANA", 23.8, -22.2, 49.95, .050), ("ZWE", "ZIMBABUE", 29.8, -19.0, 50.7, .044), ("UGA", "UGANDA", 32.4, 1.3, 51.64, .040), ("TCD", "CHAD", 18.6, 15.2, 52.47, .060), ("NER", "NÍGER", 9.4, 17.3, 53.2, .060), ("MLI", "MALÍ", -1.6, 18.6, 53.93, .060)]
def t08(f, t):
    f.dim, f.desat, f.borders = .74, .32, .28; z = ss(t, 54.7, 55.6)
    for c, n, lo, la, a, s in ROT8: k = out(t, a, .45); f.grupo(c, k, .030 * pop(t, a, .55) * (1 - .4 * z), w=3.8); f.pais(n, lo, la, s, k * (1 - z), .034, wref=36)
    q = out(t, 54.75, .8); f.grupo([c for c in AF16 if c not in [r[0] for r in ROT8]], q, .018 * q, w=3)
ROT9 = [("CHE", "SUIZA", 8.2, 46.75, 57.3, .042), ("AUT", "AUSTRIA", 14.4, 47.45, 58.5, .046), ("HUN", "HUNGRÍA", 19.3, 47.15, 59.3, .046), ("CZE", "CHEQUIA", 15.3, 49.8, 60.0, .046), ("SVK", "ESLOVAQUIA", 19.4, 48.72, 61.15, .036), ("LUX", "LUXEMBURGO", 6.1, 50.35, 62.0, .042)]
def t09(f, t):
    e, g = f.e, f.e.G; x = T(e); f.dim, f.desat, f.borders = .70, .25, .34; z = ss(t, 63.0, 63.9); y = ss(t, 61.7, 62.4)
    for c, n, lo, la, a, s in ROT9: k = out(t, a, .5); f.grupo(c, k, .030 * pop(t, a, .6) * (1 - .4 * z), w=3.8); f.pais(n, lo, la, s, k * (1 - (z if c in ("LUX", "CHE") else y)), .034, wref=19 if c != "LUX" else 11)
    u = ss(t, 63.7, 66.6); f.linea("rin", g["rin"], CIAN, ss(t, 63.6, 63.9), 8, .030, fin=u + .003); lo, la, rt = en(g["rin"], u); f.spr(x["icono"], lo, la, 140 * max(0, pop(t, 63.6, .5)), min(1, max(0, pop(t, 63.6, .5))), 1, rot=rt)
    for c, a in (("NLD", 64.4), ("DEU", 65.4)): k = out(t, a, .6); f.grupo(c, k * .5, 0, col=FRIO, edge=k * .8, w=3.4, on=k * .7)
    f.pais("PAÍSES BAJOS", 6.0, 52.75, .040, out(t, 64.4), wref=11); f.pais("ALEMANIA", 9.9, 50.7, .062, out(t, 65.4), wref=11); f.agua("Mar del Norte", 3.6, 53.3, .044, ss(t, 63.5, 64.2), wref=11)
def t10(f, t):
    x = T(f.e); f.dim, f.desat, f.borders = .74, .22, .36; it = out(t, 73.1, .7); f.grupo("ITA", it * .55, 0, col=FRIO, edge=it * .8, w=3.6, on=it * .8)
    for c, n, lo, la, a, dx in (("VAT", "EL VATICANO", 12.453, 41.903, 71.1, 1), ("SMR", "SAN MARINO", 12.46, 43.94, 72.1, 1)):
        k = pop(t, a, .55); o = out(t, a, .5); d = ss(t, 67.6 + (.3 if c == "SMR" else 0), 68.4); f.grupo(c, max(d, o), .020 * max(k, 0), w=4.5); f.spr(x["punto"], lo, la, 40 * d, d, 1, col=AMBAR); f.spr(x["anillo"], lo, la, 170 * max(k, 0), o, 1, col=AMBAR);
        f.spr(f.e.text(n, px=130, track=.08), lo, la, 78, o, 1, pivot=(-.17, .5))
    f.pais("ITALIA", 10.2, 45.15, .060, it, wref=11)
def tand(f, t):
    x = T(f.e); f.dim, f.desat, f.borders = .78, .20, .40; k = out(t, 75.45, .5); f.grupo("AND", k, .040 * pop(t, 75.45, .6), w=5)
    for c, n, lo, la, a in (("ESP", "ESPAÑA", .75, 41.55, 76.15), ("FRA", "FRANCIA", 1.9, 43.65, 76.45)): q = out(t, a, .55); f.grupo(c, q * .5, 0, col=FRIO, edge=q * .8, w=3.8, on=q * .8); f.pais(n, lo, la, .072, q, wref=5)
    f.spr(x["anillo"], 1.57, 42.54, 210 * max(pop(t, 75.5, .5), 0), k, 1, col=AMBAR); f.spr(f.e.text("ANDORRA", px=130, track=.08), 1.57, 42.54, 80, k, 1, pivot=(-.27, .5))
def t11(f, t):
    f.dim, f.desat, f.borders = .74, .28, .30; k = out(t, 75.55, .7); f.grupo("MNG", k, .040 * pop(t, 75.55, .8), w=5); f.pais("MONGOLIA", 103.6, 46.5, .090, k, .044, wref=42); f.cifra("1,56 millones de km²", 540, 440, 130, vis(t, 76.7, 79.2), BLANCO)
ROT12 = [("NPL", "NEPAL", 84.0, 29.0, 79.1, .046), ("LAO", "LAOS", 102.6, 19.6, 79.75, .046), ("AFG", "AFGANISTÁN", 66.0, 34.0, 80.4, .046), ("BTN", "BUTÁN", 90.8, 23.0, 81.45, .044)]
def t12(f, t):
    f.dim, f.desat, f.borders = .74, .28, .30
    for c, n, lo, la, a, s in ROT12: k = out(t, a, .45); f.grupo(c, k, .030 * pop(t, a, .55), w=4); f.pais(n, lo, la + (1.4 if c in ("NPL", "BTN") else 0), s, k, .034)
def t13(f, t):
    f.dim, f.desat, f.borders = .74, .25, .30; k = out(t, 82.45, .7); z = ss(t, 85.7, 86.7); r = ss(t, 89.5, 90.6); f.grupo("KAZ", k * (1 - .5 * z * (1 - r)), .040 * pop(t, 82.45, .8) * (1 - .7 * z * (1 - r)), w=4.5); f.pais("KAZAJISTÁN", 67.5, 48.3, .088, k * (1 - z * (1 - r)), .044, wref=50)
    f.cifra("2,72 millones de km²", 540, 440, 130, vis(t, 83.3, 85.9), BLANCO); c = out(t, 86.0, .8); q = 1 - .75 * ss(t, 89.5, 90.4); f.grupo("CAS", c * .75 * q, 0, col=CIAN, edge=0, on=c * q)
    o = f.e.G["caspio"]; f.linea("caspio", o, CIAN, c * q, 7, None, fin=ss(t, 87.5, 89.0)); a = ss(t, 86.1, 86.7) * (1 - ss(t, 89.5, 90.1)); f.agua("Mar Caspio", 51.1, 39.5, .050, a, wref=15); f.agua("(un lago)", 51.2, 38.55, .040, ss(t, 88.1, 88.6) * a, wref=15)
def t14(f, t):
    e, g = f.e, f.e.G; x = T(e); f.dim, f.desat, f.borders = .74, .28, .30; z = ss(t, 93.7, 94.6); k = 1 - .0 * z
    for i, r in enumerate(g["asia"]): f.linea(f"asia{i}", r, CIAN, ss(t, 91.7, 92) * (1 - z), 7, .024, fin=ss(t, 91.75 + .15 * i, 92.9 + .15 * i))
    rj = out(t, 94.5, .7); f.grupo("IND", rj * .75, 0, col=ROJO, edge=rj * .9, w=4, on=rj * .85); f.grupo("AFG BTN LAO MNG", 1 - .4 * z, .018 * (1 - .5 * z), w=3); f.grupo("NPL", 1, .018 + .016 * z, w=4.5); f.pais("NEPAL", 84.1, 28.35, .058, z, .038, wref=14); f.pais("INDIA", 79.2, 23.4, .080, rj, wref=14)
    for i, (r, c) in enumerate(zip(g["nepal"], (95.6, 96.85, 97.7))):
        k = ss(t, c, c + .25); u = ss(t, 94.0 + .1 * i, 94.9 + .1 * i); f.linea(f"nep{i}", r, tuple(np.array(CIAN) * (1 - k) + np.array(ROJO) * k), ss(t, 93.9, 94.2) * (1 - ss(t, c + .35, c + .8)), 8, .030, fin=u * (1 - .45 * ss(t, c, c + .5)), ph=-.0); q = pop(t, c, .4); lo, la, _ = en(r, .60); f.spr(x["equis"], lo, la, 105 * max(q, 0), min(1, max(q, 0)), 1, col=ROJO)
        s = en(r, .13 + .30 * ss(t, 94.2, 95.6)); f.spr(x["icono"], *en(r, .02 + .10 * ss(t, 94.0, 95.6))[:2], 104, ss(t, 94, 94.4) * (1 - ss(t, 96.85 + .1 * i, 97.3 + .1 * i)), 1, rot=en(r, .1)[2])
def t15(f, t):
    f.dim, f.desat, f.borders = .74, .30, .28; a = 1 - ss(t, 99.3, 100.4); r = [c for c in geo.SINMAR if c not in ("UZB", "LIE")]; f.grupo(r, .7 * a, .012 * a, w=2.4); k = out(t, 100.95, .6); f.grupo("UZB", max(k, .7 * a), .042 * pop(t, 100.95, .7) + .012 * a * (1 - k), w=5); f.pais("UZBEKISTÁN", 63.4, 41.9, .078, k, .046, wref=22)
def t16(f, t):
    f.dim, f.desat, f.borders = .95, .05, .40; k = out(t, 102.05, .5); f.grupo("LIE", k, .050 * pop(t, 102.05, .7), w=5.5); f.pais("LIECHTENSTEIN", 9.555, 47.29, .066, k, .05)
def t17(f, t):
    e, g = f.e, f.e.G; x = T(e); f.dim, f.desat, f.borders = .74, .28, .30; z = ss(t, 107.5, 108.5); f.grupo("UZB", 1, .040 * (1 - .5 * z), w=5); f.pais("UZBEKISTÁN", 64.0, 42.2, .058, 1 - ss(t, 107.5, 107.95), .044, wref=32)
    for c, n, lo, la, a, num, s in (("TKM", "TURKMENISTÁN", 58.2, 39.6, 105.75, "1", .046), ("IRN", "IRÁN", 54.4, 33.2, 106.5, "2", .070)):
        k = out(t, a, .5); f.grupo(c, k * .6 * (1 - z), 0, col=FRIO, edge=k * .9 * (1 - z), w=4, on=k * .85 * (1 - z)); f.pais(n, lo, la, s, k * (1 - z), wref=32)
        q = pop(t, a, .5); f.spr(e.text(num, "barlow-condensed-latin-700-normal", 220), lo + (-1.2 if num == "1" else .6), la - (2.5 if num == "1" else 3.6), 165 * max(q, 0), min(1, max(q, 0)) * (1 - z), 1, col=AMBAR)
    u = ss(t, 105.1, 107.2); f.linea("persico", g["persico"], CIAN, ss(t, 105.1, 105.4) * (1 - z), 8, .028, fin=u); f.agua("Océano Índico", 65.0, 15.0, .048, ss(t, 104.6, 105.4) * (1 - z), wref=32)
    f.grupo("LIE", z, .02 * z, w=5); f.spr(x["anillo"], 9.55, 47.15, 130 * z, z, 1, col=AMBAR); f.spr(e.text("LIECHTENSTEIN", px=130, track=.08), 9.55, 49.9, 60, ss(t, 108.45, 108.95), 1, pivot=(.30, .5)); f.spr(e.text("UZBEKISTÁN", px=130, track=.08), 64.0, 46.4, 60, ss(t, 108.45, 108.95), 1, pivot=(.5, .5))
def t18(f, t):
    f.dim, f.desat, f.borders = .58, .40, .28; f.grupo("BOL", 1, .038, w=5); f.pais("BOLIVIA", -64.6, -16.9, .085, 1, .042, wref=24); f.spr(T(f.e)["icono"], -69.2, -15.9, 104, 1, 1, lift=.04)
def t19(f, t):
    f.dim, f.desat, f.borders = .52, .40, .28; f.pais("UZBEKISTÁN", 63.4, 41.9, .070, 1, .038, wref=30)
    for i, c in enumerate(("KAZ", "KGZ", "TJK", "AFG", "TKM")): k = out(t, 114.3 + .17 * i, .6); p = out(t, 115.5, .5) * .0; f.grupo(c, k * .75, (.052 + p) * pop(t, 114.3 + .17 * i, .7), col=ROJO, w=4)
    f.grupo("UZB", 1, .030 + .042 * ss(t, 114.2, 115.3), w=5.5); 
    for c, n, lo, la, a, s in (("KAZ", "KAZAJISTÁN", 67.5, 48.6, 114.3, .050), ("KGZ", "KIRGUISTÁN", 75.0, 41.7, 114.5, .032), ("TJK", "TAYIKISTÁN", 75.4, 37.9, 114.7, .029), ("AFG", "AFGANISTÁN", 66.0, 33.9, 114.85, .040), ("TKM", "TURKMENISTÁN", 58.8, 39.2, 115.0, .032)): f.pais(n, lo, la, s, out(t, a, .5) * .95, .056, wref=32)
def t20(f, t):
    f.dim, f.desat, f.borders = .74, .22, .30; k = out(t, 118.7, .9); s = sorted(geo.SINMAR, key=lambda c: f.e.paises[c][0].centroid.x)
    for i in range(5): q = out(t, 118.6 + .12 * i, .7); f.grupo(s[i * 44 // 5:(i + 1) * 44 // 5], q, .012 * q, w=2.4)
    f.fade = 1 - .0 * t

# recorrido único de la cámara: (t, lon, lat, ancho°, inclinación°, rumbo°[, "l" = deriva uniforme])
CAM = Cam([(corre(k[0]) if k[0] > 78 or k[0] == 76.3 else k[0], *k[1:]) for k in [
 (-2.5, -69.216, -15.846, .28, 0, 0), (0, -69.19, -15.865, .30, 0, 0, "l"), (1.35, -69.18, -15.873, .345, 0, 0, "l"), (3.3, -65.6, -17.6, 23, 10, 0), (4.05, -65.2, -17.7, 23.5, 20, 0, "l"), (7.0, -69.55, -22.4, 9.4, 30, 0), (9.5, -69.45, -22.5, 8.7, 33, 5, "l"), (11.2, -68.4, -22.6, 20, 24, 0), (14.3, -67.2, -20.6, 18.6, 28, 0, "l"),
 (16.3, -69.30, -16.05, 1.75, 50, 8), (19.1, -69.36, -15.98, 1.55, 54, 20, "l"),
 (21.4, 22, 30, 150, 0, 0), (23.7, 26, 31, 141, 0, 0, "l"),
 (25.3, -58.6, -23.2, 13.5, 30, 0), (28.1, -58.5, -23.6, 12.6, 33, 0, "l"), (30.4, -58.9, -30.0, 13.8, 20, 0), (32.0, -58.6, -31.4, 14.4, 18, 0, "l"),
 (33.3, 18, 3, 64, 2, 0), (34.5, 18, 3, 61, 10, 0, "l"),
 (35.9, 40.2, 9.6, 19.5, 34, 0), (40.2, 40.4, 9.4, 17.2, 38, -8, "l"),
 (41.7, 28.3, -29.4, 5.4, 40, 0), (43.3, 28.3, -29.45, 5.1, 42, 6, "l"), (44.8, 25.2, -29.3, 21.5, 18, 0), (48.7, 25.6, -29.5, 19.5, 22, 0, "l"),
 (49.9, 26.2, -17.0, 30, 20, 0), (50.95, 26.2, -16.8, 29.5, 20, 0, "l"), (51.95, 23.5, 6.0, 40, 18, 0), (52.6, 21.0, 8.5, 40, 18, 0, "l"), (53.6, 7.6, 15.0, 45, 18, 0), (54.5, 6.4, 15.4, 44.5, 18, 0, "l"), (55.7, 16, 2.5, 63, 6, 0), (56.85, 16.3, 2.0, 60, 6, 0, "l"),
 (58.2, 14.6, 47.4, 20.5, 16, 0), (61.65, 15.0, 47.8, 19.6, 26, 0, "l"), (62.75, 7.6, 49.6, 11.5, 28, 0), (63.5, 7.1, 49.8, 11.6, 26, 0, "l"), (67.2, 7.0, 49.7, 10.6, 30, 0, "l"),
 (69.6, 12.75, 42.7, 4.6, 26, 0), (73.0, 12.78, 42.75, 4.0, 32, 0, "l"), (74.1, 12.6, 42.2, 13, 16, 0), (74.5, 12.5, 42.15, 13.2, 16, 0, "l"), (75.9, 1.62, 42.62, 5.3, 24, 0), (77.95, 1.58, 42.58, 4.7, 30, 0, "l"),
 (76.3, 103.6, 45.6, 41, 32, 0), (78.9, 103.8, 45.7, 37.5, 37, 6, "l"),
 (80.1, 84, 26.6, 58, 14, 0), (82.3, 83.5, 26.8, 55, 20, 0, "l"),
 (83.7, 67, 47, 48.5, 30, 0), (85.4, 66.6, 47, 47, 32, 0, "l"), (87.0, 51.3, 41.9, 16.5, 22, 0), (89.4, 51.2, 41.8, 15.4, 26, 5, "l"), (90.9, 64, 45, 52, 14, 0), (91.6, 64.6, 44.8, 51.5, 14, 0, "l"),
 (92.9, 88, 31, 66, 12, 0), (93.6, 88, 31, 64, 14, 0, "l"), (95.0, 84.4, 23.4, 17.5, 26, 0), (98.65, 84.6, 23.5, 15.8, 32, 0, "l"),
 (99.9, 50, 39, 90, 2, 0), (100.1, 50.5, 39.2, 89, 2, 0, "l"), (101.2, 64, 41.2, 24.5, 32, 0), (101.55, 64.05, 41.2, 24.2, 33, 0, "l"),
 (102.85, 9.56, 47.15, .85, 44, 0), (103.5, 9.56, 47.15, .82, 46, 3, "l"),
 (105.2, 61.0, 33.4, 32, 24, 0), (107.3, 60.6, 32.9, 30.5, 26, 0, "l"), (108.9, 41, 42, 78, 4, 0), (109.9, 41, 42, 76, 4, 0, "l"),
 (111.2, -66.4, -18.1, 25, 26, 0), (112.1, -66.2, -18.0, 23.8, 29, -4, "l"),
 (113.5, 64.2, 41.2, 21.5, 32, 0), (114.0, 64.2, 41.3, 21.4, 32, 0, "l"), (115.5, 66, 42.6, 45, 36, 0), (117.3, 66, 42.6, 42.5, 40, 5, "l"),
 (119.4, 18, 30, 152, 0, 0), (121.5, 19, 30, 147, 0, 0, "l")]])
CORTES = [-2.5, 14.3, 19.1, 23.7, 32.0, 34.5, 40.2, 48.7, 56.85, 67.2, 74.7, 75, 78.9, 82.3, 91.6, 98.65, 101.55, 103.5, 109.9, 112.1, 117.3, 122]      # en el guion original; la de Andorra ocupa el hueco del 75
def movida(d): return lambda f, t: d(f, t - ANDORRA)
TOMAS = [(corre(a), corre(b), CAM, movida(d) if a >= 75 else d) for a, b, d in zip(CORTES, CORTES[1:], (t01, t02, t03, t04, t05, t06, t07, t08, t09, t10, tand, t11, t12, t13, t14, t15, t16, t17, t18, t19, t20))]
RELEVO = .75     # s en que una toma cede sus rótulos y países a la siguiente
