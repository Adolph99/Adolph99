"""Felicitación de Año Nuevo de Geomad: el 2027 amanece detrás de América de noche y salen fuegos artificiales de ciudades reales.
imagen.py historia|post salida.(png|jpg) [escala]      (escala 2 → 2160 px de ancho)"""
import os, sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)) + "/.."; C = os.environ.get("CACHE", AQ + "/cache"); F = AQ + "/fonts/barlow-condensed-latin-600-normal.ttf"
AMBAR = np.array([255, 178, 56], np.float32) / 255; LETRA = (255, 186, 66); BLANCO = (245, 243, 238)
# alto, centro x, horizonte y, radio, lat y lon del centro, tamaño de las cifras, hundido, línea base del título, tamaño, línea de la firma
FMT = dict(historia=dict(H=1920, cx=502, hz=850, R=800, lat=-19, lon=-68, cif=420, hund=9, tit=462, tam=126, firma=None),
           post=dict(H=1350, cx=540, hz=548, R=680, lat=-24, lon=-69, cif=430, hund=9, tit=180, tam=128, firma=1310))
# ciudad: lon, lat, altura y radio de la explosión (en radios terrestres), tono 0 oro · 1 marfil · 2 cobre
CIUDADES = dict(Mexico=(-99.13, 19.43, .085, .088, 0), Habana=(-82.37, 23.11, .022, .054, 1), SantoDomingo=(-69.93, 18.49, .060, .050, 2), Guatemala=(-90.52, 14.63, .040, .036, 1), Caracas=(-66.90, 10.49, .070, .060, 0),
                Bogota=(-74.08, 4.65, .075, .072, 1), Quito=(-78.5, -.2, .030, .036, 2), Lima=(-77.03, -12.05, .080, .080, 0), Fortaleza=(-38.53, -3.73, .055, .048, 1), LaPaz=(-68.13, -16.5, .040, .042, 1),
                Brasilia=(-47.9, -15.8, .050, .050, 2), SaoPaulo=(-46.63, -23.55, .090, .094, 0), Santiago=(-70.65, -33.45, .070, .068, 2), BuenosAires=(-58.38, -34.6, .085, .084, 1), Asuncion=(-57.6, -25.3, .040, .038, 0))
TONO = np.array([[1, .64, .18], [1, .86, .62], [1, .42, .16]], np.float32)
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(s, .3))
def Gg(a, s):
    k = max(1, int(s // 5))
    if k == 1: return G(a, s)
    q = cv2.resize(a, (a.shape[1] // k, a.shape[0] // k), interpolation=cv2.INTER_AREA); return cv2.resize(G(q, s / k), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC)
def base_vista(p):
    a, b = math.radians(p["lat"]), math.radians(p["lon"]); n = np.array([math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a)]); e = np.array([-math.sin(b), math.cos(b), 0]); return np.array([e, np.cross(n, e), n])
def punto(lon, lat): a, b = math.radians(lat), math.radians(lon); return np.array([math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a)])
def tierra(p, k, ss=2):
    """color del globo (lineal aprox. 0..1+), luces y máscara, por franjas"""
    W, H = int(1080 * k), int(p["H"] * k); N, D = np.load(C + "/noche.npy"), np.load(C + "/dia.npy"); V = base_vista(p); R = p["R"] * k * ss; cx, cy = p["cx"] * k * ss, (p["hz"] + p["R"]) * k * ss; T = 256 * 64; out = []
    L0 = N.max(2).astype(np.float32); d = L0 - G(L0, 14); lz = np.clip((L0 - 62) / 150, 0, 1) * np.clip(d / 26, 0, 1); del L0, d; lz = (lz * 255).astype(np.uint8); paso = 64
    for y0 in range(0, H, paso):
        h = min(paso, H - y0); x, y = np.meshgrid((np.arange(W * ss, dtype=np.float32) + .5 - cx) / R, (cy - np.arange(y0 * ss, (y0 + h) * ss, dtype=np.float32) - .5) / R); r2 = x * x + y * y; den = r2 < 1
        if not den.any(): out.append(np.zeros((h, W, 5), np.float32)); continue
        z = np.sqrt(np.maximum(1 - r2, 0)); q = np.stack([x, y, z], -1) @ V.astype(np.float32); la = np.clip(q[..., 2], -.995, .995); lo = np.arctan2(q[..., 1], q[..., 0])
        u = (lo / (2 * math.pi) + .5) * T - 2 * 256 - .5; v = (.5 - np.arctanh(la) / (2 * math.pi)) * T - 8 * 256 - .5; u, v = u.astype(np.float32), v.astype(np.float32)
        s = lambda A, m=cv2.INTER_CUBIC: cv2.remap(A, u, v, m, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
        c = np.clip(s(D), 0, 1); l = np.clip(s(lz, cv2.INTER_LINEAR), 0, 1); g = (c @ np.array([.3, .55, .15], np.float32))[..., None]; mar = np.clip((c[..., 2:] - c[..., :1] * 1.3) / .08 , 0, 1)
        o = (c * .6 + g * .4) * np.array([.30, .36, .50], np.float32) * (1 - mar) * 1.15 + c * np.array([.30, .40, .50], np.float32) * mar
        o = o * (.42 + .58 * z[..., None]) + ((1 - z) ** 3.0)[..., None] * np.array([.05, .16, .30], np.float32)
        al = np.clip((1 - np.sqrt(r2)) * R + .5, 0, 1)[..., None]; q = np.concatenate([o * al, (l * den)[..., None], al], -1); out.append(q.reshape(h, ss, W, ss, 5).mean((1, 3)))
    a = np.concatenate(out); return a[..., :3], a[..., 3], a[..., 4]
def cifras(p, k):
    """2027 apoyado sobre el horizonte: cada cifra gira con la curva de la Tierra"""
    W, H = int(1080 * k), int(p["H"] * k); f = ImageFont.truetype(F, int(p["cif"] * k)); an = [f.getlength(c) for c in "2027"]; tr = .045 * p["cif"] * k; tot = sum(an) + 3 * tr; cx, cy = p["cx"] * k, (p["hz"] + p["R"]) * k; rb = (p["R"] - p["hund"]) * k; im = np.zeros((H, W), np.float32); s = -tot / 2 - .025 * p["cif"] * k
    for c, w in zip("2027", an):
        m = int(p["cif"] * k); a = Image.new("L", (2 * m, 2 * m)); ImageDraw.Draw(a).text((m - w / 2, m * 1.5), c, 255, f, anchor="ls"); th = (s + w / 2) / (rb + .30 * p["cif"] * k); s += w + tr
        M = cv2.getRotationMatrix2D((m, m * 1.5), -math.degrees(th), 1); M[0, 2] += cx + rb * math.sin(th) - m; M[1, 2] += cy - rb * math.cos(th) - m * 1.5; im = np.maximum(im, cv2.warpAffine(np.asarray(a), M, (W, H), flags=cv2.INTER_CUBIC).astype(np.float32) / 255)
    return im
def fuegos(p, k):
    """explosiones calculadas en 3D sobre cada ciudad, con gravedad hacia la Tierra; devuelve luz y resplandor en el suelo"""
    W, H = int(1080 * k), int(p["H"] * k); V = base_vista(p); R = p["R"] * k; cx, cy = p["cx"] * k, (p["hz"] + p["R"]) * k; pr = lambda q: np.stack([cx + (q @ V[0]) * R, cy - (q @ V[1]) * R], -1); luz = np.zeros((H, W, 3), np.float32); suelo = np.zeros_like(luz); g = np.random.default_rng(2027)
    for lon, lat, alt, rad, to in CIUDADES.values():
        alt *= .40; rad *= 1.12 if rad > .07 else 1; P = punto(lon, lat); col = TONO[to]; c = P * (1 + alt); q0, q1 = pr(P), pr(c); rp = rad * R; m = int(rp * 1.9 + alt * R + 8); ox, oy = int(q1[0]) - m, int(q1[1]) - m; n = 2 * m; capa = np.zeros((n, n, 3), np.float32); o = np.array([ox, oy])
        def lin(a, b, an, br, cc):
            z = np.zeros((n, n), np.uint8); cv2.line(z, *[tuple(int(v) for v in np.round((w - o) * 16)) for w in (a, b)], 255, max(1, int(round(an))), cv2.LINE_AA, 4); return z
        nb = int(22 + 1000 * rad); i = np.arange(nb) + .5; ph = np.arccos(1 - 2 * i / nb); th = math.pi * (1 + 5 ** .5) * i; d = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) + g.normal(0, .07, (nb, 3)); ve = g.uniform(.80, 1.08, nb)
        T = np.linspace(.16, 1, 11); S = T ** .62; grupos = {}
        for j in range(nb):
            tr = pr(c + rad * (d[j] * ve[j])[None] * S[:, None] - P[None] * (.30 * rad * T ** 2)[:, None]); ult = g.random() < .9
            for a in range(10): grupos.setdefault((a, ult), []).append(np.round((tr[a:a + 2] - o) * 16).astype(np.int32))
        for (a, ult), Q in grupos.items():
            z = np.zeros((n, n), np.uint8); cv2.polylines(z, Q, False, 255, max(1, int(round((.55 + .055 * a) * k * .8))), cv2.LINE_AA, 4); u = a / 9; cc = col * (1 - .55 * u ** 3) + np.array([1, .93, .78], np.float32) * .55 * u ** 3; capa += (z.astype(np.float32) / 255 * (.10 + .80 * u ** 1.6) * (1 if ult else .4))[..., None] * cc
        # cola del cohete, desde la ciudad hasta la explosión
        qs = [pr(P * (1 + alt * s)) for s in np.linspace(0, .86, 9)]
        for a in range(8): capa += (lin(qs[a], qs[a + 1], 1.3 * k, 1, col).astype(np.float32) / 255 * (.12 + .5 * a / 8))[..., None] * col
        yy, xx = np.mgrid[:n, :n].astype(np.float32); r = np.hypot(xx + ox - q1[0], yy + oy - q1[1]); capa += (np.exp(-(r / (rp * .11)) ** 2) * .9)[..., None] * np.array([1, .9, .7], np.float32) + (np.exp(-(r / (rp * .62)) ** 2) * .16)[..., None] * col
        capa += G(capa, 2.2 * k) * .55 + G(capa, 8 * k) * .6
        x0, y0, x1, y1 = max(0, ox), max(0, oy), min(W, ox + n), min(H, oy + n)
        if x1 > x0 and y1 > y0: luz[y0:y1, x0:x1] += capa[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
        yy, xx = np.ogrid[:H, :W]; r = np.hypot((xx - q0[0]).astype(np.float32), (yy - q0[1]).astype(np.float32)); suelo += (np.exp(-(r / (rp * 1.15)) ** 1.5))[..., None] * col
    return luz, suelo
def texto(W, H, k, t, x, y, tam, col, tr=0):
    f = ImageFont.truetype(F, int(tam * k)); im = Image.new("L", (W, H)); d = ImageDraw.Draw(im); w = sum(f.getlength(c) + tr * k for c in t) - tr * k; X = x * k - w / 2
    for c in t: d.text((X, y * k), c, 255, f, anchor="ls"); X += f.getlength(c) + tr * k
    return np.asarray(im, np.float32)[..., None] / 255, np.array(col, np.float32) / 255
def compone(n, k):
    p = FMT[n]; W, H = int(1080 * k), int(p["H"] * k); suelo, l, al = tierra(p, k); al = al[..., None]; cx, cy, R = p["cx"] * k, (p["hz"] + p["R"]) * k, p["R"] * k; x, y = np.meshgrid(np.arange(W, dtype=np.float32) + .5 - cx, cy - np.arange(H, dtype=np.float32) - .5); r = np.hypot(x, y); az = np.arctan2(x, y); alt = (r - R) / R
    am = np.exp(-(az / .52) ** 2)[..., None]          # por dónde amanece
    # cielo
    o = np.broadcast_to(np.array([.012, .022, .042], np.float32), (H, W, 3)).copy(); g = np.random.default_rng(7); ne = int(W * H / (k * k) / 2600); z = np.zeros((H, W), np.float32)
    for a, b, c in zip(g.uniform(0, W - 1, ne), g.uniform(0, H - 1, ne), g.pareto(2.2, ne)): cv2.circle(z, (int(a * 16), int(b * 16)), int(.55 * k * 16), float(min(.75, .10 + .13 * c)), -1, cv2.LINE_AA, 4)
    o += G(z, .45 * k)[..., None] * np.array([.85, .92, 1], np.float32); e = np.maximum(alt, 0)[..., None]
    o += np.exp(-e / .022) * (np.array([.10, .30, .55], np.float32) * (1 - .8 * am) + np.array([1, .62, .22], np.float32) * am * .95) + np.exp(-e / .10) * (np.array([.03, .10, .20], np.float32) * (1 - .5 * am) + np.array([.60, .27, .05], np.float32) * am * .55)
    # cifras: luz propia, detrás de la Tierra
    c = cifras(p, k); hal = Gg(c, 12 * k) * .42 + Gg(c, 42 * k) * .42 + Gg(c, 120 * k) * .55; o += hal[..., None] * np.array([1, .50, .10], np.float32) * .62
    gr = np.clip(alt * p["R"] / (p["cif"] * .68), 0, 1)[..., None]; cc = np.array([1, .90, .66], np.float32) * (1 - gr) ** 2 + np.array([1.12, .72, .20], np.float32) * (1 - (1 - gr) ** 2); o = o * (1 - c[..., None]) + cc * c[..., None]
    # Tierra
    fu, su = fuegos(p, k); lum = np.clip(suelo.mean(2, keepdims=True) / .12, .25, 1.8); t = suelo + su * lum * .11
    dentro = np.maximum(-alt, 0)[..., None]; t += am * (np.exp(-dentro / .012) * .95 + np.exp(-dentro / .055) * .34 * np.clip(lum, .5, 1.5)) * np.array([1, .60, .18], np.float32)
    L = l[..., None]; t += L ** .8 * np.array([1, .74, .38], np.float32) * 1.15 + (G(l, 2.5 * k) * .55 + Gg(l, 9 * k) * .55)[..., None] * np.array([1, .58, .22], np.float32)
    o = o * (1 - al) + t * np.minimum(al, 1); o += fu
    q = np.maximum(o - .70, 0); o = np.minimum(o, .70) + .30 * (1 - np.exp(-q / .30))
    if n == "historia": y_ = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; o *= 1 - .45 * np.clip((y_ - .80) / .2, 0, 1)
    else: y_ = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; o *= 1 - .40 * np.clip((y_ - .91) / .09, 0, 1)
    T = [texto(W, H, k, "FELIZ AÑO NUEVO", p["cx"], p["tit"], p["tam"], BLANCO, 3)]
    if p["firma"]: T.append(texto(W, H, k, "@geomad.mapas", 262, p["firma"], 42, (214, 220, 228), 1.5))
    for m, col in T: o = o * (1 - m) + col * m
    o += g.normal(0, 1.1 / 255, (H, W, 1)).astype(np.float32); return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == "__main__": Image.fromarray(compone(sys.argv[1], float(sys.argv[3]) if len(sys.argv) > 3 else 2)).save(sys.argv[2], quality=95, subsampling=0)
