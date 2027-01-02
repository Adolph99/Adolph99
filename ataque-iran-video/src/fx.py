"""Efectos: explosión con humo, medidor, hoja tachada, precio y suelo real de la isla Farsi."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import geo, capas, os
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + "/../public/fonts/barlow-condensed-latin-600-normal.ttf"
def _ruido(n, k, s):
    g = np.random.default_rng(s); r = np.zeros((n, n), np.float32)
    for a, b in ((k, 1.), (k * 2, .55), (k * 4, .32), (k * 9, .18)): r += b * cv2.resize(g.random((a, a)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    return (r - r.min()) / np.ptp(r)
def _bolas(n=8, d=160):
    """bocanadas de humo con volumen: (densidad, luz)"""
    Y, X = np.mgrid[0:d, 0:d].astype(np.float32) / (d / 2) - 1; r = []
    for i in range(n):
        q = _ruido(d, 4, 20 + i); q = .55 * cv2.GaussianBlur(q, (0, 0), 9) + .45 * cv2.GaussianBlur(q, (0, 0), 3); R = np.hypot(X, Y); h = np.clip(1 - (R / (.62 + .36 * q)) ** 2, 0, 1); z = np.sqrt(h) * (.75 + .5 * q); z = cv2.GaussianBlur(z, (0, 0), 4.5); gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) * d / 30, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) * d / 30; l = np.clip((.55 * gx + .70 * gy + .62) / np.sqrt(gx * gx + gy * gy + 1) * .82 + .34, .22, 1.15); r.append((np.clip(h * 1.5, 0, 1) ** 1.6, l.astype(np.float32)))
    return r
_B = []
def hongo(d, W=440, H=560, semilla=3, n=210):
    """nube de una explosión a los d segundos, RGBA. El suelo queda al 92 % de la altura."""
    if not _B: _B.extend(_bolas())
    g = np.random.default_rng(semilla); C = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W), np.float32); s0 = H * .92; cx = W / 2; sube = 1 - math.exp(-d * 1.05); ab = 1 - math.exp(-d * 3.2); vida = np.clip(1 - (d - 3.0) / 2.2, 0, 1); Q = []
    for i in range(n):
        a, b, c, e = g.random(4); k = int(g.integers(8))
        if i < n * .36: an = a * 2 * math.pi; r = .43 * b ** .5 * ab * W; x, y, z = cx + math.cos(an) * r, s0 - 3 - .05 * H * c * ab + math.sin(an) * r * .20, math.sin(an); s = (.10 + .13 * e) * W * (.45 + .6 * ab); f = .55 * math.exp(-d * 4)      # base que se abre por el suelo
        elif i < n * .56: b = (i - n * .36) / (n * .20); y = s0 - (.02 + .52 * b) * H * sube; x = cx + (a - .5) * W * .13 * (1 + .5 * sube); z = c - .3; s = (.15 + .08 * e) * W * (.5 + .5 * ab); f = 1.15 * math.exp(-d * 1.3) * (1 - .4 * b)      # tallo
        else: an = a * 2 * math.pi; r = b ** .5 * (.10 + .17 * sube) * W; x = cx + math.cos(an) * r; y = s0 - .60 * H * sube + math.sin(c * 6.28) * .085 * H * (.5 + sube) * (1 - .5 * b); z = math.sin(an); s = (.15 + .12 * e) * W * (.45 + .75 * sube); f = 2.0 * math.exp(-d * .95) * (1 - .45 * b)      # cabeza
        Q.append((z, x + 4 * math.sin(d * 1.3 + i), y, s, f, k, c))
    for z, x, y, s, f, k, c in sorted(Q):
        h, l = _B[k]; m = cv2.getRotationMatrix2D((80, 80), c * 50 - 25 + d * 9 * (c - .5), s / 160); m[:, 2] += [x - 80, y - 80]; x0, y0, x1, y1 = [int(q) for q in (max(0, x - s * .7), max(0, y - s * .7), min(W, x + s * .7 + 1), min(H, y + s * .7 + 1))]
        if x1 <= x0 or y1 <= y0: continue
        m[:, 2] -= [x0, y0]; al = cv2.warpAffine(h, m, (x1 - x0, y1 - y0)) * .62; lu = cv2.warpAffine(l, m, (x1 - x0, y1 - y0)); hu = np.array([.66, .59, .52], np.float32) * (.78 + .34 * c) * np.clip(lu + .10, 0, 1.3)[..., None]; fu = np.clip(f * (1.9 - .9 * lu), 0, 1)[..., None]; fue = np.stack([np.full_like(lu, 1.), .30 + .62 * np.clip(f * .9, 0, 1) * (1.1 - .4 * lu), .06 + .42 * np.clip(f - .55, 0, 1) * (1.1 - .4 * lu)], -1); k_ = hu * (1 - fu) + fue * fu
        R = C[y0:y1, x0:x1]; T = A[y0:y1, x0:x1]; R[:] = R * (1 - al[..., None]) + k_ * al[..., None]; T[:] = T + al * (1 - T)
    A2 = A * vida * min(1, d / .05); return Image.fromarray((np.dstack([np.clip(C / np.maximum(A, 1e-3)[..., None], 0, 1), A2]) * 255).astype(np.uint8), "RGBA")
def onda():
    """frente de choque tumbado sobre el mapa"""
    Y, X = np.mgrid[-1:1:512j, -1:1:512j].astype(np.float32); r = np.hypot(X, Y); q = np.exp(-((r - .90) / .022) ** 2) * .95 + np.exp(-((r - .80) / .10) ** 2) * .30; return Image.fromarray((np.dstack([np.ones((512, 512, 3)), np.clip(q, 0, 1) * (r < .99)]) * 255).astype(np.uint8), "RGBA")
LADO = 300      # píxeles de Sentinel-2 (10 m) que cubre el suelo de la isla
def suelo_farsi():
    """la isla y su arrecife tal como se ven desde el satélite, fundidos con el mar del mapa; devuelve la imagen y su ancho en mercator"""
    p = f"{geo.CACHE}/suelo_farsi2.png"
    if not os.path.exists(p):
        Z = 14; N = 256 << Z; R = LADO // 2; x, y = int(geo.mx(capas.FARSI[0]) * N), int(geo.my(capas.FARSI[1]) * N); r, _ = geo.s2(Z, x - R, y - R, x + R, y + R); E = 7; n = LADO * E; v = np.clip(r[..., :3] / 10000 * 2.55, 0, 1) ** .80; v = np.clip(cv2.resize(v, (n, n), interpolation=cv2.INTER_LANCZOS4), 0, 1).astype(np.float32); v = np.clip(v + 1.1 * (v - cv2.GaussianBlur(v, (0, 0), 7)), 0, 1)
        m = np.zeros((n, n), np.uint8); cv2.fillPoly(m, [np.round((np.array(capas.farsi().exterior.coords)[:, :2] * N - [x - R, y - R]) * E * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.5)[..., None]
        gr = _ruido(n, 60, 5)[..., None] - .5; fi = _ruido(n, 170, 6)[..., None] - .5; tierra = v * np.array([.86, .80, .74], np.float32) * (1 + .34 * gr + .30 * fi); mar = v * np.array([.62, .92, 1.02], np.float32) * (1 + .10 * gr); sm = 1 - .35 * np.clip(np.roll(cv2.GaussianBlur(m[..., 0], (0, 0), 5), (8, 8), (0, 1)) - m[..., 0], 0, 1)[..., None]; c = tierra * m + mar * sm * (1 - m)
        Y, X = np.mgrid[-1:1:n * 1j, -1:1:n * 1j].astype(np.float32); a = np.clip((.66 - np.hypot(X + .01, Y - .02) + .05 * (gr[..., 0])) / .24, 0, 1); a = a * a * (3 - 2 * a); cv2.imwrite(p, (np.clip(np.dstack([c[..., ::-1], a]), 0, 1) * 255).astype(np.uint8))
    return Image.fromarray(cv2.cvtColor(cv2.imread(p, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA))
ANCHO_SUELO = LADO / (256 << 14)
F_ = lambda px: ImageFont.truetype(FD, px)
def _sombrea(im, r=10, a=.8, d=(0, 4)):
    q = np.asarray(im, np.float32) / 255; al = q[..., 3]; s = cv2.GaussianBlur(np.roll(al, d[1], 0), (0, 0), r) * a; t = al + s * (1 - al); return Image.fromarray((np.dstack([q[..., :3] * (al / np.maximum(t, 1e-4))[..., None], t]) * 255).astype(np.uint8), "RGBA")
def medidor(p, duda):
    """anillo con la probabilidad que da Trump; duda 0…1 lo apaga y deja un interrogante"""
    n = 900; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); b = [90, 90, n - 90, n - 90]; G = (150, 158, 166); m = lambda a, c: tuple(int(x + (y - x) * duda) for x, y in zip(a, c)); d.ellipse([78, 78, n - 78, n - 78], fill=(8, 14, 22, 190)); d.arc(b, 0, 360, (255, 255, 255, 46), 62); d.arc(b, -90, -90 + 360 * p / 100, (*m((232, 62, 40), G), int(255 - 150 * duda)), 62)
    def tx(s, px, y, a, c): f = F_(px); w = f.getlength(s); l = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(l).text((n / 2 - w / 2, y), s, (*c, int(255 * a)), f); im.alpha_composite(l)
    tx(f"{p:.0f} %", 250, 285, 1 - duda, (255, 255, 255)); tx("?", 420, 190, duda, (255, 255, 255)); return _sombrea(im, 16, .6)
def hoja(u):
    """informe con las líneas tachadas: un esquema, sin texto legible; u = 0…1 va tachando"""
    w, h = 760, 900; im = Image.new("RGBA", (w + 120, h + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([60, 60, 60 + w, 60 + h], 10, (236, 233, 224, 255)); g = np.random.default_rng(11); y = 130; L = []
    while y < h - 10:
        x = 120
        while x < w - 30: a = int(g.integers(50, 170)); a = min(a, w - x); L.append((x, y, a, g.random() < .62)); x += a + 16
        y += 52
    T = [q for q in L if q[3]]
    for x, y, a, t in L: d.rounded_rectangle([x, y + 7, x + a, y + 19], 5, (168, 166, 160, 255))
    for i, (x, y, a, _) in enumerate(T):
        k = np.clip(u * (len(T) + 6) - i, 0, 6) / 6
        if k > 0: d.rectangle([x - 5, y - 6, x - 5 + (a + 10) * k, y + 32], fill=(18, 19, 22, 255))
    return _sombrea(im, 22, .75, (0, 10))
def precio(k, u):
    """barras del barril: la de fin de año y, rayada, la que temen los analistas. k y u = 0…1, crecimiento"""
    w, h = 1000, 640; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); b = 560; e = lambda v: b - 4.1 * v; d.line([80, b, w - 80, b], (255, 255, 255, 150), 5)
    def barra(x, v, c, k, raya, s, pie):
        if k <= .01: return
        y = e(v * k); l = Image.new("RGBA", im.size, (0, 0, 0, 0)); q = ImageDraw.Draw(l); q.rectangle([x - 120, y, x + 120, b - 3], fill=(*c, 70 if raya else 245))
        if raya:
            for i in range(-700, 900, 34): q.line([x - 120 + i, b, x - 120 + i + 500, b - 500], (*c, 190), 9)
            m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rectangle([x - 120, y, x + 120, b - 3], fill=255); l.putalpha(Image.fromarray(np.minimum(np.asarray(l)[..., 3], np.asarray(m)))); ImageDraw.Draw(l).rectangle([x - 120, y, x + 120, b - 3], outline=(*c, 255), width=6)
        im.alpha_composite(l); D = ImageDraw.Draw(im); f = F_(112); D.text((x - f.getlength(s) / 2, y - 132), s, (255, 255, 255, int(255 * min(1, k * 1.6))), f); f = F_(50); D.text((x - f.getlength(pie) / 2, b + 12), pie, (225, 228, 232, int(255 * min(1, k * 1.6))), f)
    barra(300, 90.33, (240, 178, 66), k, False, "90,33 $", "31 DIC"); barra(700, 103, (226, 62, 42), u, True, "+100 $", "SI ESCALA"); return _sombrea(im, 9, .85)
def insignia(iso, n=420, m=36):
    """bandera redonda con luz suave y sombra"""
    N = n + 2 * m; b = Image.open(f"{HERE}/../public/banderas/{iso}.png").convert("RGB"); e = n / b.height; b = b.resize((int(b.width * e + 1), n), Image.LANCZOS); x = int((b.width - n) * (.10 if iso == "USA" else .5)); c = np.asarray(b.crop((x, 0, x + n, n)), np.float32) / 255; Y, X = np.mgrid[-1:1:n * 1j, -1:1:n * 1j].astype(np.float32); R = np.hypot(X, Y); c = np.clip(c * (1.06 - .20 * R ** 3 - .10 * Y)[..., None], 0, 1); k = np.clip((R - .93) * n / 2, 0, 1)[..., None]; c = c * (1 - k) + np.array([.95, .95, .93], np.float32) * k; a = np.clip((1 - R) * n / 2, 0, 1); im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); im.paste(Image.fromarray((np.dstack([c, a]) * 255).astype(np.uint8), "RGBA"), (m, m)); return _sombrea(im, 13, .7, (0, 6))
if __name__ == "__main__":
    o = Image.new("RGB", (440 * 6, 560), (40, 60, 80)); [o.paste(i, (440 * n, 0), i) for n, q in enumerate((.08, .3, .7, 1.4, 2.4, 3.8)) for i in [hongo(q)]]; o.save("out/hongo.png")
    o = Image.new("RGB", (3000, 1100), (40, 60, 80)); [o.paste(i, (x, 20), i) for x, i in ((0, medidor(50, 0)), (900, hoja(.7)), (1850, precio(1, .9)))]; o.resize((1500, 550)).save("out/graf.png"); s = suelo_farsi(); q = Image.new("RGB", s.size, (20, 57, 82)); q.paste(s, (0, 0), s); q.resize((900, 900)).save("out/suelo.png")
