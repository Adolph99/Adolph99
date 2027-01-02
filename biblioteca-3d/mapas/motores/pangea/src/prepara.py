"""Divide la corteza continental en 17 placas y guarda las texturas del globo.
Uso: python3 src/prepara.py CARPETA   (CARPETA/w/mundo.jpg y mundo_m.png del vídeo «El mar no es plano»; CARPETA/te = teselas Terrarium z4)"""
import sys, numpy as np, cv2
from scipy import ndimage as nd
from scipy.spatial import cKDTree
S = sys.argv[1]; W, H = 2048, 1024
PL = "AFR ARA MAD IND AUS ZEA ANT NAM GRN EUR IB SAM NCH SCH TIB SEA IRN".split()
POL = [   # (placa, contorno lon/lat); lo que va después pisa a lo anterior
 ("EUR", [(-14, 45), (-9, 45), (-1.8, 43.4), (3.2, 42.4), (4.6, 40.5), (7, 38.6), (11.5, 37.2), (15, 35.5), (22, 34.3), (28, 35), (45, 38), (60, 36), (180, 36), (180, 90), (-9, 90), (-9, 68), (-20, 60)]),
 ("EUR", [(-180, 60), (-169.5, 60), (-169, 66), (-170, 78), (-180, 78)]),
 ("AFR", [(-20, 35.9), (-5.5, 35.9), (0, 37.3), (10, 38.2), (11.5, 37.2), (15, 35.5), (22, 34.3), (28, 33.5), (35, 34), (35.5, 33), (34.7, 28), (35.2, 26), (37.5, 21.5), (40, 17), (43, 12.7), (44, 11.8), (53, 13), (53, 0), (42.5, -11), (42.5, -27), (35, -42), (10, -42), (5, 0), (-20, 3)]),
 ("IRN", [(26, 35.8), (26, 40.3), (30, 41.2), (42, 41.5), (44, 38.5), (48, 38.3), (54, 37.3), (60, 37.5), (66, 37), (74, 37), (74, 35), (70, 33), (66.7, 29), (66.5, 24), (60, 24.6), (56.3, 26.8), (51, 28.5), (48, 32.5), (44, 37), (36.5, 36.6), (35, 35)]),
 ("ARA", [(34.7, 28), (35.5, 33), (35, 35), (36.5, 36.6), (40, 38), (44, 37), (48, 32.5), (51, 28.5), (56.3, 26.8), (61, 25), (61, 16), (52, 13), (44, 11.8), (43, 12.7), (40, 17), (37.5, 21.5), (35.2, 26)]),
 ("MAD", [(42.5, -27), (52, -27), (52, -11), (42.5, -11)]),
 ("TIB", [(74, 35), (74, 37), (78, 36.5), (85, 36.8), (92, 37.5), (98, 36), (102, 33), (100, 30), (99, 27.5), (95, 28.5), (88, 27.8), (81, 30.3), (78, 33)]),
 ("IND", [(66.5, 24), (66.7, 29), (70, 33), (74, 35), (78, 33), (81, 30.3), (88, 27.8), (95, 28.5), (96, 27), (94, 24), (92, 20), (88, 5), (72, 3), (66, 15)]),
 ("NCH", [(98, 41), (105, 42), (113, 42.5), (122, 44), (130, 45), (137, 46), (143, 46), (150, 44), (145, 32), (132, 28), (124, 31.5), (118, 32.5), (110, 33), (104, 34), (98, 36)]),
 ("SCH", [(104, 34), (110, 33), (118, 32.5), (124, 31.5), (132, 28), (125, 21), (119, 18.5), (110, 17.5), (108, 21), (104, 23), (100, 26), (100, 30), (102, 33)]),
 ("SEA", [(95, 28.5), (99, 27.5), (100, 26), (104, 23), (108, 21), (110, 17.5), (119, 18.5), (125, 21), (128, 18), (130, 3), (131, -7.5), (125, -10), (118, -11), (105, -10), (95, 0), (92, 6), (92, 20), (94, 24), (96, 27)]),
 ("AUS", [(108, -45), (108, -15), (118, -12.5), (125, -10.2), (131, -7.8), (130, -1), (135, .8), (142, -1), (153, -3), (157, -11), (156, -30), (153, -38), (152, -49), (140, -50), (120, -45)]),
 ("ZEA", [(157, -22), (172, -17), (180, -30), (180, -56), (163, -56), (157, -45)]), ("ZEA", [(-180, -38), (-172, -40), (-172, -54), (-180, -54)]),
 ("ANT", [(-180, -60), (180, -60), (180, -90), (-180, -90)]),
 ("NAM", [(-169.5, 50), (-169, 66), (-170, 85), (-62, 85), (-60, 60), (-45, 53), (-48, 40), (-80, 24), (-72, 18), (-66, 17), (-80, 12), (-77.3, 8.3), (-79, 6), (-95, 12), (-118, 25), (-135, 48)]),
 ("SAM", [(-77.3, 8.3), (-77, 12), (-58, 13), (-45, 3), (-30, -3), (-30, -20), (-45, -57), (-60, -58), (-78, -57), (-78, -20), (-84, -5), (-80, 5)]),
 ("GRN", [(-75, 78.3), (-68, 80.3), (-60, 82.4), (-55, 86), (-9, 86), (-9, 70), (-24, 66.5), (-35, 60), (-45, 56), (-54, 62), (-58, 67), (-62, 72), (-70, 75.5)]),
 ("IB", [(-14, 35.9), (-5.5, 35.9), (0, 37.3), (4.6, 40.5), (3.2, 42.4), (-1.8, 43.4), (-9, 45), (-14, 44.5)])]
lat8 = 90 - (np.arange(H) + .5) / H * 180; lon8 = (np.arange(W) + .5) / W * 360 - 180
# alturas
M = np.zeros((4096, 4096), np.float32)
for x in range(16):
    for y in range(16): a = cv2.imread(f"{S}/te/{x}_{y}.png").astype(np.float32); M[y * 256:y * 256 + 256, x * 256:x * 256 + 256] = a[..., 2] * 256 + a[..., 1] + a[..., 0] / 256 - 32768
M = cv2.GaussianBlur(M, (0, 0), 1.); my = (1 - np.arcsinh(np.tan(np.radians(np.clip(lat8, -85, 85)))) / np.pi) / 2 * 4096 - .5; mx = (lon8 + 180) / 360 * 4096 - .5
h = cv2.remap(M, *[q.astype(np.float32) for q in np.meshgrid(mx, my)], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); h[lat8 < -84.9] = 2500; h[lat8 > 84.9] = -4000
# color a pantalla completa (el original llega a ±85°)
c = cv2.imread(f"{S}/w/mundo.jpg"); m = cv2.imread(f"{S}/w/mundo_m.png", 0)
def lleno(a, WW, HH, sur, norte):
    o = np.zeros((HH, WW, *a.shape[2:]), np.uint8); q0, q1 = round(HH * 5 / 180), round(HH * 175 / 180); o[q0:q1] = cv2.resize(a, (WW, q1 - q0), interpolation=cv2.INTER_AREA if WW < a.shape[1] else cv2.INTER_LINEAR); n = q0
    for k, (borde, dest) in enumerate(((o[q0:q0 + 1], slice(0, q0)), (o[q1 - 1:q1], slice(q1, HH)))):
        b = cv2.GaussianBlur(np.tile(borde, (1, 3, *([1] * (a.ndim - 2)))).astype(np.float32), (0, 0), WW / 90)[:, WW:2 * WW].reshape(borde.shape); med = b.mean(1, keepdims=True); f = np.linspace(0, 1, dest.stop - dest.start) ** .25; f = f[::-1] if k == 0 else f; f = f.reshape(-1, 1, *([1] * (a.ndim - 2))); o[dest] = b * (1 - f) + med * f if k == 0 else b * (1 - f) + med * f
    return o
C = lleno(c, 8192, 4096, 0, 0); T = lleno(m, W, H, 255, 0); T[lat8 < -85] = 255; T[lat8 > 84.9] = 0
# placas
idp = np.full((H, W), -1, np.int8)
for p, q in POL: cv2.fillPoly(idp_ := idp.astype(np.int16), [np.round(np.array([((a + 180) / 360 * W, (90 - b) / 180 * H) for a, b in q])).astype(np.int32)], PL.index(p)); idp = idp_.astype(np.int8)
q = (idp < 0) & (h > -200) & (lat8[:, None] > 20) & (lat8[:, None] < 60) & (lon8[None] > 25) & (lon8[None] < 140); idp[q] = idp[tuple(nd.distance_transform_edt(idp < 0, return_distances=False, return_indices=True)[:, q])]
A = (111.2 * 180 / H) ** 2 * np.cos(np.radians(lat8))[:, None] * np.ones((1, W)); km = 111.2 * 180 / H
cont = np.zeros((len(PL), H, W), bool); tierra = T > 110
for i, p in enumerate(PL):
    k = (idp == i) & ((h > -2300) | tierra)
    if p == "EUR": k |= (idp == i) & (lon8[None] > 26) & (lon8[None] < 56) & (lat8[:, None] > 36) & (lat8[:, None] < 48)
    if p in ("SEA", "NCH"): k = (idp == i) & ((h > -1500) | tierra)
    if p in ("NAM", "SAM", "AUS"): k = (idp == i) & ((h > -1700) | tierra)
    e = nd.binary_opening(k, np.ones((5, 5)), iterations=1) | (k & tierra); l, n = nd.label(e, np.ones((3, 3))); a = nd.sum(A, l, np.arange(1, n + 1)); at = nd.sum(A * tierra, l, np.arange(1, n + 1))
    keep = np.r_[False, (a > (6e4 if p not in ("ANT",) else 4e5)) & (at > .02 * a)]; k = keep[l]; cont[i] = nd.binary_fill_holes(k) & (idp == i)
LO, LA = np.meshgrid(np.radians(lon8), np.radians(lat8)); X = np.stack([np.cos(LA) * np.cos(LO), np.cos(LA) * np.sin(LO), np.sin(LA)], -1).astype(np.float32)
D = np.zeros((len(PL), H, W), np.float16)
for i in range(len(PL)):
    k = cont[i]; fuera, dentro = ~k & nd.binary_dilation(k, np.ones((3, 3))), k & nd.binary_dilation(~k, np.ones((3, 3)))
    fuera |= ~k & (np.roll(k, 1, 1) | np.roll(k, -1, 1))
    if PL[i] == "ANT": dentro &= lat8[:, None] > -88
    d = np.zeros((H, W), np.float32)
    for sel, borde, s in ((k, fuera, 1), (~k, dentro, -1)): q, _ = cKDTree(X[borde]).query(X[sel], workers=4); d[sel] = s * 2 * np.arcsin(np.minimum(q / 2, 1)) * 6371
    D[i] = cv2.GaussianBlur(d, (0, 0), .8, borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT)
# relleno de tierra: color del terreno cercano prolongado sobre la plataforma
s = cv2.resize(C, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); t = nd.binary_erosion(tierra, iterations=1).astype(np.float32); lum = s.mean(2); t *= (lum < 150) & (s[..., 2] > 1.22 * s[..., 0]); num, den = 0, 1e-6
for r, w in ((3, 1.), (9, .1), (28, .01), (80, 1e-4)): pad = 256; f = lambda a: cv2.GaussianBlur(np.pad(a, ((0, 0), (pad, pad), *([(0, 0)] * (a.ndim - 2))), mode="wrap"), (0, 0), r)[:, pad:-pad]; num = num + w * f(s * t[..., None]); den = den + w * f(t)
F = num / den[..., None]; rng = np.random.default_rng(3); ru = sum(cv2.GaussianBlur(rng.normal(size=(H, W)).astype(np.float32), (0, 0), q) * q * v for q, v in ((1, 1.), (2.5, 1.), (6, 1.), (15, 1.2))); F = F * (1 + .11 * ru[..., None] / ru.std())
cv2.imwrite(f"{S}/w/color.png", C); cv2.imwrite(f"{S}/w/relleno.png", np.clip(F, 0, 255)); cv2.imwrite(f"{S}/w/tierra.png", T); np.save(f"{S}/w/dist.npy", D); np.save(f"{S}/w/alt.npy", h.astype(np.float16))
v = cv2.resize(C, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); pal = np.random.default_rng(5).uniform(40, 255, (len(PL), 3))
for i in range(len(PL)): v[cont[i]] = v[cont[i]] * .45 + pal[i] * .55
cv2.imwrite(f"{S}/w/placas.jpg", v)
