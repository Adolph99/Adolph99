"""«2027, un territorio por descubrir»: cada cifra es una isla hecha con la superficie y el relieve reales de un lugar de la Tierra.
territorio.py historia|post salida.(png|jpg) [escala]      (escala 2 → 2160 px de ancho)"""
import os, io, sys, math, time, numpy as np, cv2, requests
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)) + "/.."; C = os.environ.get("CACHE", AQ + "/cache"); F = AQ + "/fonts/barlow-condensed-latin-600-normal.ttf"
B = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/"
URL = dict(color=B + "BlueMarble_NextGeneration/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg", mar=B + "BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg", alt="https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png")
FMT = dict(post=dict(H=1350, cx=540, y=250, cap=458, sep=50, an=1.20, hueco=44, tit=136, tam=118, sub=194, firma=1318), historia=dict(H=1920, cx=502, y=562, cap=362, sep=42, an=1.32, hueco=40, tit=452, tam=112, sub=510, firma=None))
# cifra, fila, columna, lon y lat del lugar, y en qué punto de la cifra cae (0..1 de su caja)
LUGAR = [("2", 0, 0, -67.5, -20.25, .47, .60), ("0", 0, 1, 86.92, 27.99, .50, .90), ("2", 1, 0, -11.40, 21.12, .80, .30), ("7", 1, 1, -112.3, 36.25, .55, .09)]
S = requests.Session(); G = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(s, .3))
def ss(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def Gg(a, s):
    k = max(1, int(s // 5)); return G(a, s) if k == 1 else cv2.resize(G(cv2.resize(a, (a.shape[1] // k, a.shape[0] // k), interpolation=cv2.INTER_AREA), s / k), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC)
def tesela(a):
    n, z, x, y = a; p = f"{C}/t/{n}_{z}_{x}_{y}"
    if not os.path.exists(p):
        for i in range(6):
            try: r = S.get(URL[n].format(z=z, x=x, y=y), timeout=30); r.raise_for_status(); break
            except Exception as e: err = e; time.sleep(1 + 2 * i)
        else: raise err
        open(p + f".{os.getpid()}", "wb").write(r.content); os.replace(p + f".{os.getpid()}", p)
    return np.asarray(Image.open(p).convert("RGB"))
def trozo(n, z, lon, lat, ax, ay, w, h, paso):
    """ventana w×h px; (lon, lat) cae en el píxel (ax, ay); paso = píxeles de tesela por píxel de salida"""
    N = 256 << z; X = (lon / 360 + .5) * N - ax * paso; Y = (.5 - math.asinh(math.tan(math.radians(lat))) / (2 * math.pi)) * N - ay * paso; x0, y0, x1, y1 = int(X // 256), int(Y // 256), int((X + w * paso) // 256) + 1, int((Y + h * paso) // 256) + 1
    Q = [(n, z, x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    with ThreadPoolExecutor(12) as ex: T = list(ex.map(tesela, Q))
    A = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256, 3), np.float32)
    for (_, _, x, y), t in zip(Q, T): A[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = t
    if n == "alt": A = (A[..., 0] * 256 + A[..., 1] + A[..., 2] / 256 - 32768)
    if paso > 1.3: A = G(A, paso * .42)
    M = np.float32([[paso, 0, X - x0 * 256], [0, paso, Y - y0 * 256]]); return cv2.warpAffine(A, M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
def ruido(W, H, e, g, oct=7, p=.55):
    """ruido fractal; e = tamaño de la forma mayor en píxeles"""
    o = np.zeros((H, W), np.float32); a = 1.
    for _ in range(oct):
        if e < 2: break
        n = g.normal(0, 1, (int(H / e) + 4, int(W / e) + 4)).astype(np.float32); M = np.float32([[1 / e, 0, 1 + g.random()], [0, 1 / e, 1 + g.random()]]); o += a * cv2.warpAffine(n, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP); a *= p; e /= 2
    return o
def luz_relieve(h, m_px, k, ex):
    """sombreado del noroeste + sombras que arrojan las montañas"""
    z = h * ex / m_px; gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8; n = np.sqrt(gx * gx + gy * gy + 1); L = np.array([-.60, -.52, .61]); d = np.clip((-gx * L[0] - gy * L[1] + L[2]) / n, 0, None) / L[2]; s = np.zeros_like(z); H, W = z.shape; zz = G(z, .7 * k)
    for j in range(1, 12): e = 1.6 * k * j ** 1.45; q = cv2.warpAffine(zz, np.float32([[1, 0, -.756 * e], [0, 1, -.655 * e]]), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); s = np.maximum(s, ss((q - zz - e * .62) / e, 0, .4))
    return d, s
def compone(n, k):
    p = FMT[n]; W, H = int(1080 * k), int(p["H"] * k); g = np.random.default_rng(27); os.makedirs(C + "/t", exist_ok=True); em = p["cap"] * k / .70; f = ImageFont.truetype(F, int(em)); an = lambda c: f.getlength(c) * p["an"]
    o = trozo("mar", 6, -140, 8, W / 2, H / 2, W, H, 1.5 / k) / 255; l = o.mean(2, keepdims=True); mh = trozo("alt", 6, -140, 8, W / 2, H / 2, W, H, 1.5 / k); d, _ = luz_relieve(G(mh, 2 * k), 2446 * 1.5 / k * .91, k, 9); o = np.array([.014, .046, .098], np.float32) + l * np.array([.10, .26, .46], np.float32); o = o * (.42 + .58 * np.clip(d, 0, 1.7))[..., None]
    nr = ruido(W, H, 46 * k, g); nr /= nr.std(); nf = ruido(W, H, 190 * k, g, 5); nf /= nf.std(); wx, wy = ruido(W, H, 70 * k, g, 3), ruido(W, H, 70 * k, g, 3); YY, XX = np.mgrid[:H, :W].astype(np.float32)
    M = np.zeros((H, W), np.float32); D = np.full((H, W), -1e4, np.float32); T = np.zeros((H, W, 3), np.float32)
    for c, fi, co, lon, lat, ax, ay in LUGAR:
        fila = [q[0] for q in LUGAR if q[1] == fi]; tot = sum(map(an, fila)) + p["hueco"] * k; x0 = p["cx"] * k - tot / 2 + co * (an(fila[0]) + p["hueco"] * k); y0 = (p["y"] + fi * (p["cap"] + p["sep"])) * k; w, h = an(c), p["cap"] * k
        a = Image.new("L", (int(f.getlength(c)) + 40, int(h) + 80)); ImageDraw.Draw(a).text((20, h + 40), c, 255, f, anchor="ls"); a = cv2.warpAffine(np.asarray(a), np.float32([[p["an"], 0, x0 - 20 * p["an"]], [0, 1, y0 - 40]]), (W, H), flags=cv2.INTER_LINEAR)
        sd = (cv2.distanceTransform((a > 127).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform((a <= 127).astype(np.uint8), cv2.DIST_L2, 5)).astype(np.float32); sd = cv2.remap(sd, XX + wx * 3.2 * k, YY + wy * 3.2 * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) + 2.5 * k + nr * 4.6 * k
        u0, v0, u1, v1 = [int(v) for v in (max(0, x0 - 40 * k), max(0, y0 - 40 * k), min(W, x0 + w + 40 * k), min(H, y0 + h + 40 * k))]; q = (slice(v0, v1), slice(u0, u1)); bx, by = x0 + ax * w - u0, y0 + ay * h - v0
        col = trozo("color", 8, lon, lat, bx, by, u1 - u0, v1 - v0, 2 / k) / 255; al = trozo("alt", 9, lon, lat, bx, by, u1 - u0, v1 - v0, 4 / k); s = sd[q]; den = s > 0; b0 = np.percentile(al[den], 4); al = np.maximum(al - b0, 0) * ss(s, 0, 26 * k) + 260 * ss(s, -1 * k, 5 * k) + nr[q] * 30 * ss(s, 0, 12 * k)
        mp = 611.5 * 2 / k * math.cos(math.radians(lat)); d, so = luz_relieve(al, mp, k, 3.4); lu = (np.clip(d, 0, 1.9) ** 1.15 * (1 - .62 * so))[..., None]
        ci = (col @ np.array([.3, .55, .15], np.float32))[..., None]; col = ci + (col - ci) * 1.12; col = col + (col - G(col, 4 * k)) * .45; t = col * lu * (np.array([.80, .96, 1.22], np.float32) * (1 - ss(lu, .3, 1.15)) + np.array([1.10, 1.01, .86], np.float32) * ss(lu, .3, 1.15)); t = t * 1.02
        m = ss(s, -.5, .9); pl = np.exp(-np.maximum(s, 0) / (1.5 * k))[..., None] * .30; t = t * (1 - pl) + np.array([.66, .58, .44], np.float32) * lu.clip(.5, 1.2) * pl
        T[q] = np.where((m > M[q])[..., None], t, T[q]); M[q] = np.maximum(M[q], m); D = np.maximum(D, sd)
    # plataforma: aguas someras con bordes irregulares, hasta el azul marino
    e = np.maximum(-D, 0) / k; e = np.maximum(e + nf * 11 * ss(e, 1, 22) + nr * 2.2, 0)[..., None]; pf = np.exp(-(e / 26) ** 1.25); so = np.exp(-(e / 8.5) ** 1.2)
    o = o * (1 - .62 * pf) + np.array([.030, .165, .265], np.float32) * pf * .62; o = o * (1 - .58 * so) + np.array([.14, .40, .44], np.float32) * so * .58; o += np.exp(-e / 75) * np.array([.002, .014, .028], np.float32)
    es = np.exp(-np.abs(D / k + .9) / .55)[..., None] * (.35 + .25 * np.clip(nf, -1, 1))[..., None]; o = o * (1 - es) + np.array([.82, .90, .90], np.float32) * es
    sb = Gg(np.roll(M, (int(5 * k), int(6 * k)), (0, 1)), 5 * k)[..., None]; o = o * (1 - .38 * sb); o = o * (1 - M[..., None]) + T * M[..., None]
    # luz de la tarde que entra por el noroeste y viñeta
    r = np.hypot((XX / W - .5) * 1.0, (YY / H - (.52 if n == "post" else .48)) * p["H"] / 1350 * .95)[..., None]; o = o * (1 - .62 * ss(r, .36, .86)); o = np.maximum(o, 0)
    o += np.exp(-np.hypot(XX / W + .05, YY / W - p["y"] / 1080 + .15) ** 2 / .34)[..., None] * np.array([1, .62, .25], np.float32) * .045
    br = np.maximum(o - .55, 0); o += (Gg(br, 6 * k) * .25 + Gg(br, 24 * k) * .25); q = np.maximum(o - .74, 0); o = np.minimum(o, .74) + .26 * (1 - np.exp(-q / .26))
    def txt(t, x, y, tam, col, tr, o):
        f = ImageFont.truetype(F, int(tam * k)); im = Image.new("L", (W, H)); d = ImageDraw.Draw(im); X = x * k - (sum(f.getlength(c) + tr * k for c in t) - tr * k) / 2
        for c in t: d.text((X, y * k), c, 255, f, anchor="ls"); X += f.getlength(c) + tr * k
        m = np.asarray(im, np.float32) / 255; s = np.clip(Gg(m, 14 * k) * .9, 0, .6)[..., None]; return o * (1 - s) * (1 - m[..., None]) + np.array(col, np.float32) / 255 * m[..., None]
    o = txt("FELIZ AÑO NUEVO", p["cx"], p["tit"], p["tam"], (245, 243, 238), 3, o); o = txt("Un territorio por descubrir", p["cx"], p["sub"], 46, (255, 186, 66), 1.2, o)
    if p["firma"]: o = txt("@geomad.mapas", p["cx"], p["firma"], 38, (214, 220, 228), 1.5, o)
    o += g.normal(0, 1.1 / 255, (H, W, 1)).astype(np.float32); return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == "__main__": Image.fromarray(compone(sys.argv[1], float(sys.argv[3]) if len(sys.argv) > 3 else 2)).save(sys.argv[2], quality=95, subsampling=0)
