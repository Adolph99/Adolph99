"""Portada 16:9 (1920x1080) con las imágenes reales del vídeo: python3 tools/portada.py"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os
R = os.path.dirname(os.path.abspath(__file__)) + '/../'; W, H = 1920, 1080; AMA, ROJ, BLA = (255, 205, 40), (240, 45, 40), (255, 255, 255)
fu = lambda n: ImageFont.truetype(R + 'material/fuentes/Archivo-800.ttf', n)


def recorte(f, w, h, cx, cy, z=1.0, luz=1.0, color=1.15, contraste=1.15):
    im = Image.open(R + 'material/' + f).convert('RGB'); s = max(w / im.width, h / im.height) * z; cw, ch = w / s, h / s
    x = min(max(cx * im.width - cw / 2, 0), im.width - cw); y = min(max(cy * im.height - ch / 2, 0), im.height - ch)
    im = im.resize((w, h), Image.LANCZOS, (x, y, x + cw, y + ch))
    for E, v in ((ImageEnhance.Contrast, contraste), (ImageEnhance.Color, color), (ImageEnhance.Brightness, luz)): im = E(im).enhance(v)
    return im


def texto(im, s, x, y, ancho, col, ancla='ls', n=0):
    """Texto ajustado a un ancho, con sombra; devuelve su altura de mayúscula."""
    fijo, n = n, n or 40
    while not fijo and fu(n + 4).getlength(s) < ancho: n += 4
    so = Image.new('L', im.size, 0); ImageDraw.Draw(so).text((x + 6, y + 10), s, 255, fu(n), ancla, stroke_width=10)
    im.paste((0, 0, 0), (0, 0), so.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .9)))
    ImageDraw.Draw(im).text((x, y), s, col, fu(n), ancla, stroke_width=max(4, n // 40), stroke_fill=(0, 0, 0)); return n


def degradado(im, f):
    m = Image.new('L', (W, H)); m.putdata([int(255 * f(x / W, y / H)) for y in range(H) for x in range(W)]); im.paste((6, 8, 14), (0, 0), m)


def portada():
    im = Image.new('RGB', (W, H)); I = recorte('img/danos.png', 1010, H, .74, .62, 1.2, .95); D = recorte('img/2021a.png', 1010, H, .38, .6, 1.0, .95)
    im.paste(D, (W - 1010, 0)); m = Image.new('L', (1010 * 2, H * 2), 0); ImageDraw.Draw(m).polygon([(0, 0), (2020, 0), (1820, 2160), (0, 2160)], fill=255); im.paste(I, (0, 0), m.resize((1010, H), Image.LANCZOS))
    degradado(im, lambda x, y: .42 * max(0, 1 - abs(y - .6) / .6)); ImageDraw.Draw(im).line([(1012, -10), (908, H + 10)], fill=BLA, width=14)
    for s, x, y, w, c in (('32 BOMBAS', 490, 345, 860, BLA), ('1 PROTESTA', 1430, 345, 860, BLA), ('MUERTOS', 465, 975, 760, AMA), ('MUERTO', 1395, 975, 700, ROJ)): texto(im, s, x, y, w, c, 'ms')
    for s, x, c in (('0', 465, AMA), ('1', 1395, ROJ)): texto(im, s, x, 795, 0, c, 'ms', 560)
    q = ImageDraw.Draw(im); q.rounded_rectangle([W / 2 - 185, 36, W / 2 + 185, 166], 18, fill=ROJ); q.text((W / 2, 101), 'CUBA', BLA, fu(116), 'mm')
    return im


def vertical():
    """9:16; todo cabe también en el recorte central 3:4 que usan los perfiles."""
    global W, H; W, H = 1080, 1920; im = Image.new('RGB', (W, H)); I = recorte('img/danos.png', W, 1000, .57, .6, 1.0, .85); D = recorte('img/2021a.png', W, 1000, .42, .6, 1.0, .85); im.paste(I, (0, 0)); m = Image.new('L', (W * 2, 2000), 0)
    ImageDraw.Draw(m).polygon([(0, 150), (2160, 0), (2160, 2000), (0, 2000)], fill=255); im.paste(D, (0, 920), m.resize((W, 1000), Image.LANCZOS)); degradado(im, lambda x, y: .4); ImageDraw.Draw(im).line([(-10, 996), (W + 10, 920)], fill=BLA, width=14)
    for s, y, w, c in (('32 BOMBAS', 520, 800, BLA), ('0 MUERTOS', 800, 860, AMA), ('1 PROTESTA', 1190, 800, BLA), ('1 MUERTO', 1450, 860, ROJ)): texto(im, s, 540, y, w, c, 'ms')
    q = ImageDraw.Draw(im); q.rounded_rectangle([370, 268, 710, 388], 18, fill=ROJ); q.text((540, 328), 'CUBA', BLA, fu(106), 'mm'); return im


os.makedirs(R + 'portada', exist_ok=True)
portada().save(R + 'portada/portada.jpg', quality=93)
vertical().save(R + 'portada/portada-vertical.jpg', quality=93)
