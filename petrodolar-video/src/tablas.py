"""Escenas fuera del mapa: tablas a pantalla completa que entran y salen empujando, y gráficos que se ponen encima del mapa. Todo dibujado aquí: ni fotos ni material de otros canales."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from engine import W, H, ESC, HERE, liso, clamp, pop, out, sangra, BLANCO
import pila, nave
BAR = HERE + "/../public/fonts/barlow-condensed-latin-%d-normal.ttf"; B7, B6 = "barlow-condensed-latin-700-normal", "barlow-condensed-latin-600-normal"
# paleta medida en el vídeo de referencia
MOST, PLACA, VINO, MARINO, CIANO, VERDE, AMAR, GRANA = (136, 91, 0), (199, 138, 2), (104, 18, 12), (10, 24, 74), (84, 226, 222), (.10, .93, .22), (1., .86, .12), (.66, .05, .03)
CX, CY = 502, 740      # centro de la zona segura
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k; mez = lambda a, b, k: tuple(li(x, y, k) for x, y in zip(a, b))
def frena(u): u = clamp(u); return 1 - (1 - u) ** 3
def rebote(t, t0, a, b, w=7.5, z=.20):
    """va de a a b y se queda oscilando cada vez menos, como algo con peso"""
    x = t - t0; return a if x <= 0 else b + (a - b) * math.exp(-z * w * x) * math.cos(w * x)
_h = lambda i, k=0.: (math.sin(i * 127.1 + k * 311.7 + 9.1) * 43758.5453) % 1

# ---------- piezas dibujadas ----------
def _a(im): return np.asarray(im, np.float32) / 255
def _im(a): return Image.fromarray((np.clip(sangra(a), 0, 1) * 255).astype(np.uint8), "RGBA")
def _ruido(w, h, e, s=0): r = np.random.default_rng(s); q = r.random((max(2, h // e + 2), max(2, w // e + 2))).astype(np.float32); return cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC)
def _mostaza():
    w, h = 540, 960; n = sum(_ruido(w, h, e, e) * p for e, p in ((90, .30), (30, .25), (9, .25), (3, .20))) - .5; X, Y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); v = 1.06 - .22 * (X * X + Y * Y * .7); k = np.array(MOST, np.float32)[None, None] / 255 * (v + n * .34)[..., None] + np.array([.03, .02, .0]); return Image.fromarray((np.clip(k, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
def _oscuro():
    """el mar casi negro del mapa, con curvas de nivel apenas visibles"""
    w, h = 1080, 1920; n = sum(_ruido(w, h, e, e + 5) * p for e, p in ((520, .6), (240, .3), (120, .1))); q = n * 15; f = np.abs(q - np.round(q)) / (np.hypot(*np.gradient(q)) + 1e-4); l = np.clip(1.15 - f, 0, 1); X, Y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); v = np.clip(1.12 - .62 * (X * X * .7 + (Y + .2) ** 2), .32, 2)
    return Image.fromarray((np.clip((np.array([27, 35, 28], np.float32)[None, None] + l[..., None] * np.array([13, 17, 13])) * v[..., None] + _ruido(w, h, 2, 3)[..., None] * 2, 0, 255)).astype(np.uint8)).convert("RGBA")
def _sombra_lado(): x = np.linspace(0, 1, 64)[None].repeat(4, 0); return Image.fromarray((np.dstack([np.zeros((4, 64, 3)), .55 * x ** 2]) * 255).astype(np.uint8), "RGBA")
def _brillo(): X, Y = np.meshgrid(np.linspace(-1, 1, 160), np.linspace(-1, 1, 160)); r = np.hypot(X, Y); q = np.exp(-(r / .42) ** 2) * np.clip(1.5 - 1.5 * r, 0, 1); return Image.fromarray((np.dstack([np.ones((160, 160, 3)), q]) * 255).astype(np.uint8), "RGBA")
def _mancha(): X, Y = np.meshgrid(np.linspace(-1, 1, 160), np.linspace(-1, 1, 160)); r = np.hypot(X, Y); return Image.fromarray((np.dstack([np.zeros((160, 160, 3)), .62 * np.clip(1 - r, 0, 1) ** 1.3]) * 255).astype(np.uint8), "RGBA")
def _bola(): X, Y = np.meshgrid(np.linspace(-1, 1, 96), np.linspace(-1, 1, 96)); r = np.hypot(X, Y); k = np.clip(.86 + .30 * np.exp(-((X + .3) ** 2 + (Y + .35) ** 2) / .16), 0, 1); return Image.fromarray((np.dstack([np.repeat(k[..., None], 3, 2), np.clip((.92 - r) * 48 / 1.5, 0, 1)]) * 255).astype(np.uint8), "RGBA")
def _liso(): return Image.new("RGBA", (16, 16), (255, 255, 255, 255))
def _ocho(w, h, c): return [(c, 0), (w - c, 0), (w, c), (w, h - c), (w - c, h), (c, h), (0, h - c), (0, c)]
def _placa(iso):
    """insignia de ocho lados con la bandera satinada y filo de oro"""
    def mk():
        w, h, m, c = 560, 480, 40, 120; im = Image.new("RGBA", (w + 2 * m, h + 2 * m), (0, 0, 0, 0)); b = Image.open(f"{HERE}/../public/banderas/{iso}.png").convert("RGB"); e = max(w / b.width, h / b.height); b = b.resize((int(b.width * e + 1), int(b.height * e + 1)), Image.LANCZOS); x = (b.width - w) // 2 if iso not in ("USA",) else 0; b = b.crop((x, 0, x + w, h))
        X, Y = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); d = X * .8 + Y * .6; sh = .80 + .26 * np.exp(-((d - .52) / .16) ** 2) + .05 * np.sin(d * 22) - .16 * Y; b = Image.fromarray((np.clip(_a(b) * sh[..., None] + .05 * np.exp(-((d - .52) / .12) ** 2)[..., None], 0, 1) * 255).astype(np.uint8))
        o = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(o).polygon([(x + m + 8, y + m + 14) for x, y in _ocho(w, h, c)], fill=(0, 0, 0, 200)); im.alpha_composite(o.filter(ImageFilter.GaussianBlur(13))); d = ImageDraw.Draw(im); d.polygon([(x + m, y + m) for x, y in _ocho(w, h, c)], fill=(*PLACA, 255)); q = 15; M = Image.new("L", im.size, 0); ImageDraw.Draw(M).polygon([(m + q + x * (w - 2 * q) / w, m + q + y * (h - 2 * q) / h) for x, y in _ocho(w, h, c)], fill=255); f = Image.new("RGBA", im.size); f.paste(b, (m, m)); im.paste(f, (0, 0), M)
        d.line([(x + m, y + m) for x, y in _ocho(w, h, c)[:2]], fill=(255, 216, 110, 255), width=5); return _im(_a(im.resize((im.width // 2 * (1 if ESC < .7 else 2), im.height // 2 * (1 if ESC < .7 else 2)), Image.LANCZOS)))
    return mk
def _billete():
    """billete propio, sin retrato: orla, medallón y signo"""
    w, h = 900, 390; n = _ruido(w, h, 4, 1) * .05; im = Image.fromarray((np.clip(np.array([.80, .855, .735])[None, None] + n[..., None] - .03, 0, 1) * 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im); V, C = (42, 92, 62, 255), (118, 158, 124, 255)
    X, Y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); g = (np.sin(np.hypot(X * 2.3, Y) * 70 + 5 * np.sin(np.arctan2(Y, X * 2.3) * 12)) > .55) * .16; a = _a(im).copy(); a[..., :3] = a[..., :3] * (1 - g[..., None]) + np.array([.2, .45, .3]) * g[..., None]; im = Image.fromarray((a * 255).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(im)
    d.rectangle([3, 3, w - 4, h - 4], outline=(214, 226, 200, 255), width=16); d.rectangle([22, 22, w - 23, h - 23], outline=V, width=9); d.rectangle([38, 38, w - 39, h - 39], outline=C, width=4); d.ellipse([w / 2 - 135, 42, w / 2 + 135, h - 42], fill=(198, 217, 184, 255), outline=V, width=9); d.ellipse([w / 2 - 118, 58, w / 2 + 118, h - 58], outline=C, width=4); f = ImageFont.truetype(BAR % 700, 270); d.text((w / 2, h / 2 + 2), "$", V, f, anchor="mm"); f = ImageFont.truetype(BAR % 700, 92)
    for x, y in ((92, 82), (w - 92, 82), (92, h - 86), (w - 92, h - 86)): d.text((x, y), "$", V, f, anchor="mm")
    for s in (-1, 1): [d.line([w / 2 + s * 165, 150 + 22 * i, w / 2 + s * (345 - 25 * (i % 2)), 150 + 22 * i], fill=C, width=7) for i in range(5)]
    return im
def _abanico(n=7, ab=62):
    b = _billete().resize((620, 268), Image.LANCZOS); S = 1100; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); o = Image.new("RGBA", b.size, (0, 0, 0, 120)).filter(ImageFilter.GaussianBlur(2))
    for i in range(n):
        g = 90 + ab * (1 - 2 * i / (n - 1)); c = Image.new("RGBA", (S, S), (0, 0, 0, 0)); c.paste(b, (S // 2, S // 2 + 210 - 134)); s = Image.new("RGBA", (S, S), (0, 0, 0, 0)); s.paste((0, 0, 0, 110), (S // 2 + 6, S // 2 + 210 - 126, S // 2 + 626, S // 2 + 210 + 142)); s = s.filter(ImageFilter.GaussianBlur(8))
        for q in (s, c): im.alpha_composite(q.rotate(g, Image.BICUBIC, center=(S / 2, S / 2 + 210)))
    im = im.crop(im.getbbox()); return _im(_a(im.resize((im.width * 2 // 3, im.height * 2 // 3), Image.LANCZOS)))
def _fajo():
    """fajo de billetes visto un poco desde arriba: la cara de un billete en perspectiva y el canto de papel"""
    w, a, c, q = 640, 150, 74, 70; b = np.asarray(_billete()); M = cv2.getPerspectiveTransform(np.float32([[0, 0], [900, 0], [900, 390], [0, 390]]), np.float32([[q, 4], [w - q, 4], [w - 4, a], [4, a]])); t = cv2.warpPerspective(b, M, (w, a + c + 8), flags=cv2.INTER_AREA).astype(np.float32) / 255; r = np.random.default_rng(2); im = np.zeros((a + c + 8, w, 4), np.float32); ln = .60 + .32 * r.random(c)[:, None] * np.ones((1, w)); ln *= np.linspace(1.0, .74, c)[:, None]
    im[a:a + c, 4:w - 4, :3] = ln[:, 4:w - 4, None] * np.array([.90, .95, .82]); im[a:a + c, 4:w - 4, 3] = 1; x0, x1 = w * .40, w * .60; im[a:a + c, int(x0):int(x1), :3] = np.array([.16, .50, .28]) * np.linspace(1.15, .8, c)[:, None, None]; al = t[..., 3:]; im = im * (1 - al) + t * al; o = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(o, "RGBA"); k = lambda u, v: tuple((M @ np.array([u * 900, v * 390, 1.]))[:2] / (M @ np.array([u * 900, v * 390, 1.]))[2]); d.polygon([k(.40, 0), k(.60, 0), (x1, a), (x0, a)], fill=(50, 140, 82, 235)); return _im(_a(o))
def _moneda(s, c0, c1, tinta):
    def mk():
        n = 512; X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); r, g = np.hypot(X, Y), np.arctan2(Y, X); alto = np.where(r > .84, .9, .55) + .25 * np.exp(-((r - .84) / .02) ** 2); q = Image.new("L", (n, n), 0); f = ImageFont.truetype(BAR % 700, 330 if len(s) < 2 else 190); ImageDraw.Draw(q).text((n / 2, n / 2 + 4), s, 255, f, anchor="mm"); q = cv2.GaussianBlur(np.asarray(q, np.float32) / 255, (0, 0), 2.2); alto = alto + q * .55
        gy, gx = np.gradient(cv2.GaussianBlur(alto.astype(np.float32), (0, 0), 1.6)); l = .60 - (gx * .8 + gy) * 7 + .30 * np.exp(-((X * .7 + Y * .7 + .45) / .22) ** 2) + .05 * np.sin(g * 90) * (r > .90) - .16 * (X + Y) * .5; l = np.clip(l, 0, 1.25)[..., None]; k = np.array(c1) * (1 - np.clip(l, 0, 1)) + np.array(c0) * np.clip(l, 0, 1) + np.clip(l - .92, 0, 1) * .9; k = k * (1 - q[..., None] * .52) + np.array(tinta) * q[..., None] * .52; return _im(np.dstack([np.clip(k, 0, 1), np.clip((.985 - r) * n / 2, 0, 1)]).astype(np.float32))
    return mk
ORO1, ORO2 = (1., .86, .44), (.56, .33, .05)
def _disco(): n = 480; S = 2; im = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0)); o = im.copy(); P = lambda r, dx=0, dy=0: [(n * S / 2 + dx + r * math.cos(a), n * S / 2 + dy + r * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 12)[:-1] + .28]; ImageDraw.Draw(o).polygon(P(200 * S, 10, 20), fill=(0, 0, 0, 190)); im.alpha_composite(o.filter(ImageFilter.GaussianBlur(20))); ImageDraw.Draw(im).polygon(P(196 * S), fill=(*MARINO, 255)); a = _a(im).copy(); X, Y = np.meshgrid(np.linspace(-1, 1, n * S), np.linspace(-1, 1, n * S)); a[..., :3] *= (1.35 - .8 * np.hypot(X, Y))[..., None]; return _im(cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA))
def _cerco():
    n = 480; S = 2; im = Image.new("RGBA", (n * S, n * S), (*CIANO, 0)); d = ImageDraw.Draw(im); P = [np.array((n * S / 2 + 212 * S * math.cos(a), n * S / 2 + 212 * S * math.sin(a))) for a in np.linspace(0, 2 * np.pi, 12)]
    for p, q in zip(P, P[1:]): [d.line([tuple(p + (q - p) * (i + .18) / 4), tuple(p + (q - p) * (i + .74) / 4)], fill=(*CIANO, 255), width=7 * S) for i in range(4)]
    return _im(_a(im.resize((n, n), Image.LANCZOS)))
def _escudo():
    n = 500; im = Image.new("L", (n, n), 0); P = [(250, 22), (420, 78), (418, 250)] + [(250 + 168 * math.cos(a), 250 + 225 * math.sin(a) ** .9) for a in np.linspace(.02, math.pi / 2, 20)] + [(250 - 168 * math.cos(a), 250 + 225 * math.sin(a) ** .9) for a in np.linspace(math.pi / 2, .02, 20)] + [(82, 250), (80, 78)]; ImageDraw.Draw(im).polygon(P, fill=255); m = np.asarray(im, np.float32) / 255; z = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5); X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); bor = (z < 34)[..., None]; l = np.where(X < 0, 1.08, .78) + .30 * np.exp(-((X + Y * .5 + .35) / .16) ** 2); gy, gx = np.gradient(np.minimum(z, 34)); k = np.where(bor, np.array([.74, .78, .82]) * (.85 - .30 * (gx * -.6 + gy * -.9) * -1)[..., None], np.array([.13, .34, .76]) * l[..., None]); return _im(np.dstack([np.clip(k, 0, 1), cv2.GaussianBlur(m, (0, 0), .8)]).astype(np.float32))
def _casco():
    n = 200; im = Image.new("RGBA", (n * 2, n * 3 // 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.pieslice([50, 24, 350, 400], 180, 360, fill=(118, 128, 88, 255)); d.rounded_rectangle([18, 196, 382, 236], 20, fill=(92, 102, 66, 255)); d.chord([70, 40, 240, 300], 190, 290, fill=(150, 160, 116, 255)); d.rectangle([50, 176, 350, 196], fill=(74, 82, 54, 255)); return _im(_a(im.resize((120, 90), Image.LANCZOS)))
def _papel():
    """el trato: una hoja mecanografiada con todo tachado"""
    w, h = 560, 740; n = _ruido(w, h, 3, 8) * .05 + _ruido(w, h, 60, 9) * .06; im = Image.fromarray((np.clip(np.array([.95, .92, .83])[None, None] - n[..., None], 0, 1) * 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im); r = np.random.default_rng(6)
    d.rectangle([150, 54, 410, 82], fill=(60, 50, 40, 255))
    for i in range(13):
        y = 130 + 36 * i; x = 52
        while x < 480: l = r.integers(30, 120); d.rectangle([x, y, min(508, x + l), y + 13], fill=(70, 62, 52, 200)); x += l + 14
    d.ellipse([330, 600, 470, 740 - 20], outline=(150, 24, 20, 230), width=10); o = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0)); o.paste((0, 0, 0, 150), (48, 56, 48 + w, 56 + h)); o = o.filter(ImageFilter.GaussianBlur(14)); o.alpha_composite(im, (40, 40)); return _im(_a(o))
def _reja(k):
    """lo que se ve en el televisor: la ventanilla del oro, con la persiana bajada hasta k"""
    w, h = 620, 470; X, Y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(0, 1, h)); a = np.array([.36, .25, .13])[None, None] * (1.15 - .6 * np.hypot(X, Y - .6))[..., None]; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im); d.rectangle([70, 40, 550, 400], fill=(20, 15, 10, 255), outline=(206, 160, 70, 255), width=12); g = HORNO["pila"]; e = 300 / g.height; g = g.resize((int(g.width * e), 300), Image.LANCZOS); im.alpha_composite(g, ((w - g.width) // 2, 100)); d = ImageDraw.Draw(im); d.rectangle([30, 392, 590, 430], fill=(150, 104, 46, 255)); d.rectangle([30, 392, 590, 400], fill=(226, 180, 96, 255))
    y = 46 + int(348 * k)
    for i in range(20):
        y0, y1 = y - 24 * (i + 1), y - 24 * i
        if y1 <= 48 or k <= 0: break
        d.rectangle([80, max(48, y0), 540, y1], fill=(128, 134, 138, 255)); d.rectangle([80, max(48, y1 - 7), 540, y1], fill=(66, 70, 74, 255)); d.rectangle([80, max(48, y0), 540, max(48, y0) + 3], fill=(196, 202, 206, 255))
    a = _a(im)[..., :3]; u = (Y * 2 - 1); v = 1 - .55 * np.clip(np.maximum(np.abs(X), np.abs(u)) ** 6, 0, 1); a = a * v[..., None] * (1 - .16 * (np.arange(h) % 4 < 2))[:, None, None]; a = a * np.array([.92, 1.02, 1.06]) + .02; r = 70; M = Image.new("L", (w, h), 0); ImageDraw.Draw(M).rounded_rectangle([2, 2, w - 3, h - 3], r, fill=255); return _im(np.dstack([a, np.asarray(M, np.float32) / 255]).astype(np.float32))
HORNO = {}
def _tele():
    w, h = 1000, 900; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x0, x1 in ((470, 250), (530, 770)): d.line([x0, 210, x1, 20], fill=(170, 176, 180, 255), width=9); d.ellipse([x1 - 12, 8, x1 + 12, 32], fill=(214, 220, 224, 255))
    d.pieslice([430, 160, 570, 260], 180, 360, fill=(54, 50, 46, 255))
    for s in (150, 810): d.polygon([(s, 800), (s + 44, 800), (s + (52 if s > 500 else 12), 890), (s + (32 if s > 500 else -8), 890)], fill=(60, 36, 18, 255))
    c = Image.new("L", (w, h), 0); ImageDraw.Draw(c).rounded_rectangle([30, 205, 970, 820], 60, fill=255); X, Y = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); v = _ruido(w, h, 14, 2) * .5 + np.sin(Y * 190 + 9 * _ruido(w, h, 240, 4) + 3 * X) * .5; k = np.array([.43, .25, .12])[None, None] * (.92 + .16 * v + .28 * np.exp(-((Y - .25) / .05) ** 2) - .25 * np.clip(Y - .7, 0, 1) * 3)[..., None]; im.paste(Image.fromarray((np.clip(k, 0, 1) * 255).astype(np.uint8)).convert("RGBA"), (0, 0), c); d = ImageDraw.Draw(im); d.rounded_rectangle([66, 244, 760, 784], 78, fill=(26, 25, 24, 255), outline=(190, 166, 110, 255), width=8); d.rounded_rectangle([786, 250, 934, 776], 26, fill=(44, 40, 36, 255), outline=(190, 166, 110, 255), width=5)
    for y in (326, 456): d.ellipse([812, y - 48, 908, y + 48], fill=(176, 168, 150, 255), outline=(30, 28, 26, 255), width=6); d.ellipse([832, y - 28, 888, y + 28], fill=(92, 88, 80, 255)); d.line([860, y, 880, y - 30], fill=(240, 236, 220, 255), width=6)
    [d.rectangle([810, 560 + 26 * i, 910, 570 + 26 * i], fill=(16, 15, 14, 255)) for i in range(7)]; a = _a(im).copy(); Q = np.zeros((h, w), np.uint8); q = Image.fromarray(Q); ImageDraw.Draw(q).rounded_rectangle([100, 276, 726, 752], 72, fill=255); a[..., 3] *= 1 - np.asarray(q, np.float32) / 255; return _im(a)
def _cristal(): w, h = 626, 476; X, Y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); q = .22 * np.exp(-((X * .8 + Y + .75) / .20) ** 2) * (Y < .2) + .06 * np.exp(-((X + .5) ** 2 + (Y + .6) ** 2) / .3); M = Image.new("L", (w, h), 0); ImageDraw.Draw(M).rounded_rectangle([0, 0, w - 1, h - 1], 72, fill=255); return Image.fromarray((np.dstack([np.ones((h, w, 3)), q * np.asarray(M, np.float32) / 255]) * 255).astype(np.uint8), "RGBA")
def _metal(w, h, r, v=False, c0=ORO1, c1=ORO2):
    def mk():
        X, Y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); u = X if v else Y; l = np.clip(.42 + .55 * np.exp(-((u + .35) / .28) ** 2) + .20 * np.exp(-((u - .72) / .14) ** 2) - .30 * (u > .9), 0, 1)[..., None]; M = Image.new("L", (w, h), 0); ImageDraw.Draw(M).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255); return _im(np.dstack([np.array(c0) * l + np.array(c1) * (1 - l), np.asarray(M, np.float32) / 255]).astype(np.float32))
    return mk
def _platillo():
    """cadenas y plato de la balanza; cuelga de su punto más alto"""
    w, h = 420, 400; S = 2; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); [d.line([w * S / 2, 8 * S, x * S, 330 * S], fill=(232, 190, 96, 255), width=5 * S) for x in (26, 210, 394)]; d.ellipse([w * S / 2 - 12 * S, 0, w * S / 2 + 12 * S, 24 * S], fill=(255, 220, 130, 255)); d.pieslice([12 * S, 262 * S, 408 * S, 396 * S], 0, 180, fill=(150, 98, 24, 255)); d.ellipse([12 * S, 308 * S, 408 * S, 352 * S], fill=(236, 190, 92, 255)); d.ellipse([30 * S, 315 * S, 390 * S, 347 * S], fill=(176, 122, 38, 255)); return _im(_a(im.resize((w, h), Image.LANCZOS)))
def _barrera():
    w, h = 760, 64; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); M = Image.new("L", (w, h), 0); ImageDraw.Draw(M).rounded_rectangle([0, 8, w - 1, h - 9], 20, fill=255); q = Image.new("RGBA", (w, h), (240, 238, 232, 255)); d = ImageDraw.Draw(q); [d.polygon([(x, 0), (x + 62, 0), (x + 34, h), (x - 28, h)], fill=(200, 24, 18, 255)) for x in range(20, w, 124)]; im.paste(q, (0, 0), M); a = _a(im).copy(); a[..., :3] *= np.linspace(1.12, .70, h)[:, None, None]; return _im(a)
def _reloj_arena(u):
    """arena de oro que cae: u = parte que ya ha caído"""
    n = 360; S = 2; im = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = lambda *p: [(x * S, y * S) for x, y in p]; O = (240, 184, 64, 255); d.polygon(q((96, 62), (264, 62), (192, 180), (264, 298), (96, 298), (168, 180)), fill=(150, 196, 206, 70)); y = li(84, 168, u); m = lambda y: 12 + 72 * (180 - y) / 118; d.polygon(q((180 - m(y), y), (180 + m(y), y), (186, 178), (174, 178)), fill=O); z = li(298, 224, u ** .7); b = lambda y: 12 + 72 * (y - 180) / 118; d.polygon(q((180 - b(298), 298), (180 + b(298), 298), (180 + b(z) * .55, z + 10), (180, z - 12), (180 - b(z) * .55, z + 10)), fill=O); 0 < u < 1 and d.rectangle([178 * S, 176 * S, 182 * S, 296 * S], fill=O); d.line(q((96, 62), (168, 180), (96, 298)), fill=(210, 236, 240, 255), width=6 * S); d.line(q((264, 62), (192, 180), (264, 298)), fill=(210, 236, 240, 255), width=6 * S)
    for y in (42, 298): d.rounded_rectangle([74 * S, y * S, 286 * S, (y + 22) * S], 8 * S, fill=(*PLACA, 255))
    return _im(_a(im.resize((n, n), Image.LANCZOS)))

# ---------- tabla ----------
class Mesa:
    """una tabla que tapa el mapa entre a y b (entra y sale empujando hacia el lado d) o, con fondo=None, gráficos sueltos encima del mapa"""
    def __init__(s, f, t, a=0., b=1e9, fondo=None, d=1, tr=.46, zoom=.055):
        s.f, s.e, s.t, s.dx, s.z, s.g, s.viva, s.fondo = f, f.e, t, 0., 1., 0., a < t < b, fondo
        if fondo and s.viva:
            u, v = frena((t - a) / tr), 1 - frena((b - t) / tr); s.dx = d * W * ((1 - u) - v); s.z = 1 + zoom * (t - a) / (b - a); s.g = d * .010 * math.sin((t - a) * .9); f.solo = f.solo or abs(s.dx) < .5
            s._p(s.tex(fondo, {"mostaza": _mostaza, "oscuro": _oscuro}[fondo]), W / 2 + s.dx, H / 2, H * 1.02, 1., wh=(W * 1.02, H * 1.02)); x = s.dx + (0 if s.dx > 0 else W); abs(s.dx) > .5 and s._p(s.tex("slado", _sombra_lado), x + (-30 if s.dx > 0 else 30), H / 2, H, .9, wh=(60, H), rot=0 if s.dx > 0 else math.pi)
    def tex(s, n, mk): return s.e.img(("tab", n), mk)
    def _p(s, tex, x, y, h, a, col=BLANCO, rot=0., piv=(.5, .5), suma=False, wh=None):
        if a <= .003 or h <= .5: return
        s.f.spr((tex[0], wh, 1) if wh else tex, 0, 0, h, a, 2, col, piv, px=(x, y), rot=rot); s.f.sprites[-1].update(suma=suma, tabla=s.fondo is not None)
    def T(s, x, y): X, Y = (x - CX) * s.z, (y - CY) * s.z; c, n = math.cos(s.g), math.sin(s.g); return CX + X * c + Y * n + s.dx, CY - X * n + Y * c
    def s(s, tex, x, y, h, a=1., col=BLANCO, rot=0., piv=(.5, .5), suma=False, w=None): X, Y = s.T(x, y); s._p(tex, X, Y, h * s.z, a, col, rot + s.g, piv, suma, None if w is None else (w * s.z, h * s.z))
    def brillo(s, x, y, d, a, col=(1., .9, .6)): s.s(s.tex("brillo", _brillo), x, y, d, a, col, suma=True)
    def sombra(s, x, y, w, h, a=1.): s.s(s.tex("mancha", _mancha), x, y, h, a, w=w)
    def txt(s, st, x, y, px, a=1., col=BLANCO, peso=7, caja=True):
        im = s.e.text(st, B7 if peso == 7 else B6, px=220 if px > 70 else 130, shadow=.8); s.s(im, x, y, px * 1.2, a, col)
        if caja and abs(s.dx) < 1:
            import escenas; w = ImageFont.truetype(BAR % (peso * 100), 100).getlength(st) * px / 100; X, Y = s.T(x, y); escenas.CAJAS.append((st, X - w / 2, Y - px * .4, X + w / 2, Y + px * .4, a))
    def rect(s, x, y, w, h, col, a=1., rot=0., piv=(.5, .5)): s.s(s.tex("liso", _liso), x, y, h, a, col, rot, piv, w=w)
    def linea(s, p, q, g, col, a=1.): d = math.hypot(q[0] - p[0], q[1] - p[1]); d > .5 and s.rect((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, d, g, col, a, -math.atan2(q[1] - p[1], q[0] - p[0]))
    # piezas
    def placa(s, iso, x, y, h, t0=-9., a=1.): k = pop(s.t, t0, .42); k > .02 and s.s(s.tex(("placa", iso), _placa(iso)), x, y, h * 1.17 * k, a * min(1., k * 1.6), rot=.10 * (1 - min(1., k)) + .012 * math.sin(s.t * 1.3 + x))
    def horno(s, n, tipo, tam, fr=1., pitch=34., giro=.5, luz=1.55):
        im = s.e.horno(("h", n), lambda v: pila.pinta(s.e, v, [(_lon(v), _lat(v), tam, fr, tipo, 1., giro, 0.)], 1.3, sombra=False), pitch, luz=luz) if hasattr(s.e, "horno") and hasattr(s.e, "fm") else s.tex("liso", _liso); return im
    def icono(s, n):
        if n == "oro": return s.horno("pila", 0, .62, .55, 46, .5)
        if n == "pila": return s.horno("pilon", 0, .62, 1., 54, .5)
        if n == "lingote": return s.horno("uno", 2, 2.2, 1., 48, .16)
        if n == "barril": return s.horno("barril", 3, 1.5, 1., 66, .25, 1.35)
        if n == "barriles": return s.horno("tres", 4, .9, 1., 64, 0., 1.35)
        if n == "avion": return s.e.horno(("h", "avion"), lambda v: nave.pinta(s.e, v, [(_lon(v), _lat(v), .8, math.pi / 2, 1., 14, (.34, .40, .36, .6))], dict(h0=0.), 1., 0.) , 0.) if hasattr(s.e, "fm") else s.tex("liso", _liso)
        return s.tex(n, dict(dolar=_abanico, billete=lambda: _im(_a(_billete())), fajo=_fajo, escudo=_escudo, onza=_moneda("1 oz", ORO1, ORO2, (.36, .20, .02)), mdolar=_moneda("$", (.80, .90, .82), (.12, .34, .22), (.02, .16, .09)), yuan=_moneda("¥", (1., .52, .36), (.52, .05, .03), (1., .88, .42)), casco=_casco, papel=_papel)[n])
    def disco(s, n, x, y, d, t0=-9., a=1., col=BLANCO, icono=.70, giro=0.):
        """disco azul marino con cerco a trazos que gira y un objeto dentro"""
        k = pop(s.t, t0, .40)
        if k < .02 or a < .01: return
        a *= min(1., k * 1.6); d *= k; s.s(s.tex("disco", _disco), x, y, d * 1.2, a); s.s(s.tex("cerco", _cerco), x, y, d * 1.13, a, rot=s.t * .35)
        if n: im = s.icono(n); h = d * icono * min(1., im[1][1] / im[1][0]); s.s(im, x, y, h, a, col, rot=giro)
    def curva(s, P, Q, c, u): dx, dy = Q[0] - P[0], Q[1] - P[1]; b = 4 * c * u * (1 - u); return P[0] + dx * u - dy * b, P[1] + dy * u + dx * b
    def senda(s, P, Q, c, col, t0, dur=.55, a=1., r=15, paso=30, vel=36., fin=1e9):
        """camino de bolitas que se dibuja solo y sigue avanzando"""
        D = math.hypot(Q[0] - P[0], Q[1] - P[1]) * (1 + 2.6 * c * c); n = max(2, int(D / paso)); k = frena((s.t - t0) / dur) * 1.02; f = (s.t * vel / D) % (1 / n); b = s.tex("bola", _bola)
        for i in range(n + 1):
            u = i / n + f
            if u > min(1., k): continue
            e = min(1., u * n * .8, (1 - u) * n * .8 + .1, (k - u) * n * .6 + .25); x, y = s.curva(P, Q, c, u); s.s(b, x, y, r * (.45 + .55 * e), a * e, col)
    def viaja(s, n, P, Q, c, t0, d, N=3, vel=.22, a=1., icono=.70, margen=.16):
        """discos que recorren el camino sin parar"""
        for i in range(N): u = ((s.t - t0) * vel + i / N) % 1; x, y = s.curva(P, Q, c, u); k = min(1., u / margen, (1 - u) / margen) * L(t0, t0 + .3, s.t); s.disco(n, x, y, d * (.55 + .45 * k), a=a * k, icono=icono)
def _lon(v): import geo; return float(geo.inv(v.x, v.y)[0])
def _lat(v): import geo; return float(geo.inv(v.x, v.y)[1])

# ---------- gráficos ----------
def balanza(m, ang, izq=None, der=None, a=1.):
    """balanza de oro; ang > 0 baja el lado izquierdo. izq/der = función(x, y del plato)"""
    X, Y, B, K = CX, 486, 262, 1.08; m.sombra(X, 1046, 620, 90, a); m.s(m.tex("peana", _metal(420, 46, 20)), X, 1034, 46, a); m.s(m.tex("peana2", _metal(260, 34, 14)), X, 998, 34, a); m.s(m.tex("columna", _metal(34, 520, 10, True)), X, 742, 520, a)
    P = [(X - B * math.cos(ang), Y + B * math.sin(ang)), (X + B * math.cos(ang), Y - B * math.sin(ang))]
    for (x, y), o, sg in zip(P, (izq, der), (1, -1)):
        ba = .25 * ang * sg; m.s(m.tex("platillo", _platillo), x, y, 400 * K, a, rot=ba * .3, piv=(.5, .99)); o and o(x + 400 * K * .3 * ba, y + 326 * K)
    m.s(m.tex("brazo", _metal(600, 30, 15)), X, Y, 30, a, rot=ang); m.s(m.tex("eje", _moneda("", ORO1, ORO2, (0, 0, 0))), X, Y, 74, a)
def tiempo(m, t, y, x0, x1, ano, a=1., marca=None, px=34, sep=118., cada=5):
    """línea de tiempo que corre por debajo de un punto fijo; marca = (año exacto, texto, instante)"""
    if a < .01: return
    c = (x0 + x1) / 2; borde = lambda x: clamp((x - x0) / 130) * clamp((x1 - x) / 130); [m.rect(x0 + (x1 - x0) * (i + .5) / 24, y, (x1 - x0) / 24 + 1, 5, BLANCO, a * borde(x0 + (x1 - x0) * (i + .5) / 24) * .9) for i in range(24)]
    for q in range(int(ano) - 30, int(ano) + 31):
        x = c + (q - ano) * sep / cada
        if x0 < x < x1: b = borde(x) * a; m.rect(x, y, 4, 26 if q % cada == 0 else 12, BLANCO, b * .9); q % cada == 0 and m.txt(str(q), x, y + 40, px, b, (.88, .90, .86), 6, caja=False)
    m.brillo(c, y, 110, a * .8, (1., .8, .4)); m.s(m.tex("bola", _bola), c, y, 30, a, AMAR)
def anillo(m, t, t0, n_on, st, x=CX, y=CY, R=300, d=150, a=1., moneda=None):
    """diez barriles en círculo: se encienden n_on"""
    k = L(t0 - .1, t0 + .3, t) * a; m.sombra(x, y, R * 4.2, R * 4.2, k); m.sombra(x, y, R * 3.2, R * 3.2, k); im = m.icono("barril")
    for i in range(10):
        g = -math.pi / 2 + (i + .5) * 2 * math.pi / 10; q = pop(t, t0 + .035 * i, .35); on = L(t0 + .45 + .13 * i, t0 + .6 + .13 * i, t) if i < n_on else 0.; X, Y = x + R * math.cos(g), y + R * math.sin(g); ap = (1 - L(t0 + .9, t0 + 1.3, t) * (1 - on)) if i >= n_on else 1.
        on > 0 and m.brillo(X, Y, d * 2.1, .95 * on * a, (1., .55, .15)); m.s(im, X, Y, d * q * (1 + .10 * on * math.exp(-3 * max(0, t - t0 - .5 - .13 * i))), a * min(1., q * 1.5) * li(.62, 1, on), mez((.30, .31, .30), (1.55, 1.35, 1.2), on)); moneda and on > .05 and m.s(m.icono(moneda), X + d * .28, Y + d * .30, d * .46 * on, a * on)
    st and m.txt(st, x, y, 168, L(t0 + .4, t0 + .8, t) * a)
