"""Capas de cada zona: a qué nivel del mar se inunda cada punto, ríos del fondo descubierto, hielo glacial, color y luz."""
import os, sys, json, math, numpy as np, cv2, numba as nb
from scipy import ndimage as ndi
from baja import ZONAS, CACHE, satelite, relieve
RIO0 = -122.
def G(a, r): return cv2.GaussianBlur(a, (0, 0), r)
def anillos(geo):
    ps = geo["coordinates"] if geo["type"] == "MultiPolygon" else [geo["coordinates"]]
    for p in ps: yield [np.asarray(r, float)[:, :2] for r in p]
def pinta(geos, n, aa=False):
    """rellena polígonos lon/lat en la rejilla de la zona"""
    lo0, la0, lo1, la1, W, H = ZONAS[n]; m = np.zeros((H, W), np.uint8)
    for g in geos:
        for rs in anillos(g):
            for d in (0, 360) if n != "mundo" else (0,):
                q = [np.c_[(r[:, 0] + d - lo0) / (lo1 - lo0) * W - .5, (la1 - r[:, 1]) / (la1 - la0) * H - .5] for r in rs]
                if q[0][:, 0].max() < -50 or q[0][:, 0].min() > W + 50 or q[0][:, 1].max() < -50 or q[0][:, 1].min() > H + 50: continue
                t = np.zeros_like(m) if len(q) > 1 else m
                cv2.fillPoly(t, [np.round(a * 16).astype(np.int32) for a in q], 255, cv2.LINE_AA if aa else 8, 4)
                if len(q) > 1: np.maximum(m, t, out=m)
    return m
@nb.njit(cache=True)
def inunda(h, semilla, tope, ciclo, azar=0., Q=4.):
    """cola de cubos (0,25 m): F = nivel al que el agua llega a cada celda; padre = por dónde desagua; orden = de abajo arriba"""
    H, W = h.shape; base = -260.; NB = int((tope - base) * Q) + 2
    F = np.full((H, W), 9999., np.float32); padre = np.full(H * W, -1, np.int32); cab = np.full(NB, -1, np.int32); sig = np.full(H * W, -1, np.int32); orden = np.empty(H * W, np.int32); no = 0
    for i in range(H * W):
        s = semilla.flat[i]
        if s < 9000:
            v = max(s, h.flat[i]); 
            if v < tope: F.flat[i] = v; b = max(0, int((v - base) * Q)); sig[i] = cab[b]; cab[b] = i
    b = 0
    while b < NB:
        i = cab[b]
        if i < 0: b += 1; continue
        cab[b] = sig[i]; orden[no] = i; no += 1; y, x = i // W, i % W; f = F[y, x]
        for k in range(8):
            dy = (-1, 1, 0, 0, -1, -1, 1, 1)[k]; dx = (0, 0, -1, 1, -1, 1, -1, 1)[k]; yy = y + dy; xx = x + dx
            if ciclo: xx %= W
            if yy < 0 or yy >= H or xx < 0 or xx >= W or F[yy, xx] < 9998: continue
            v = max(h[yy, xx], f)
            if azar > 0: v = max(v, f + azar * np.random.random() ** 2)
            if v >= tope: continue
            F[yy, xx] = v; j = yy * W + xx; padre[j] = i; q = max(b, int((v - base) * Q)); sig[j] = cab[q]; cab[q] = j
    return F, padre, orden[:no]
@nb.njit(cache=True)
def acumula(padre, orden, area):
    a = area.copy()
    for k in range(len(orden) - 1, -1, -1):
        i = orden[k]; p = padre[i]
        if p >= 0: a[p] += a[i]
    return a
def ruido(H, W, esc, sem=0, oct=5):
    r = np.random.default_rng(sem); s = np.zeros((H, W), np.float32); a = 1.; t = 0
    for o in range(oct):
        q = max(1.5, esc / 2 ** o); g = r.standard_normal((int(H / q) + 4, int(W / q) + 4)).astype(np.float32); s += a * cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC); t += a * a; a *= .55
    return s / math.sqrt(t)
def desplaza(a, dx, dy):
    H, W = a.shape[:2]; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); return cv2.remap(a, X + dx, Y + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def km_px(n):
    lo0, la0, lo1, la1, W, H = ZONAS[n]; lat = la1 - (np.arange(H) + .5) / H * (la1 - la0); return (111.2 * (la1 - la0) / H), (111.32 * (lo1 - lo0) / W * np.cos(np.radians(lat))).astype(np.float32)[:, None], lat.astype(np.float32)[:, None]

def niveles(n):
    """h corregida con la costa de OpenStreetMap, F (nivel de inundación), agua dulce y distancia a la costa de hoy"""
    lo0, la0, lo1, la1, W, H = ZONAS[n]; h = np.array(relieve(n)); d = json.load(open(f"{CACHE}/ne/package/map.geo.json"))
    tierra = pinta([f["geometry"] for f in d["features"]], n) > 127; ky, kx, lat = km_px(n)
    if n == "mundo": tierra |= (lat < -84) & (h > 0)
    mar = ~tierra; h = np.where(mar, np.minimum(h, -.6), h)
    # hoyos menores de la batimetría: se allanan para que no salpiquen el fondo descubierto
    if n == "mundo": sem = np.where((h < -210), h, 9999).astype(np.float32); sem[:, :] = np.where((lat < 64) & (lat > 30), np.where(h < -2300, h, 9999), sem)
    else:
        Fg = np.load(f"{CACHE}/mundo_F.npy", mmap_mode="r"); GW, GH = 16384, 8192; X = ((lo0 + (np.arange(W) + .5) / W * (lo1 - lo0) + 180) / 360 * GW).astype(int) % GW; Y = ((90 - la1 + (np.arange(H) + .5) / H * (la1 - la0)) / 180 * GH).astype(int)
        fg = np.asarray(Fg[Y][:, X]); sem = np.where((fg < -150) & (h < -150), np.maximum(h, fg), 9999).astype(np.float32); b = np.zeros((H, W), bool); b[:2] = b[-2:] = True; b[:, :2] = b[:, -2:] = True; sem = np.where(b & (fg < 90), np.maximum(h, fg), sem).astype(np.float32)
    hr = h + ruido(H, W, 60 if n != "mundo" else 12, 3) * 2.2 * np.clip(1 - np.abs(h + 50) / 90, 0, 1); hr = np.where(mar, np.minimum(hr, -.5), np.maximum(hr, np.where(h > .5, .5, h)))
    ht = np.where(tierra, np.maximum(hr, .5), hr).astype(np.float32); F, padre, orden = inunda(ht, sem, 110., n == "mundo")
    F = np.where(F > 9000, np.maximum(h, 110), F); lago = F - h
    chico = mar & (lago > .01) & (lago < 14); F = np.where(chico, h, F); F = np.where(mar, np.minimum(F, -.5), np.maximum(F, .5)).astype(np.float32)
    # ríos: agua que se junta al bajar por el fondo descubierto
    _, padre, orden = inunda(ht, sem, 40., False, .10, 40.) if n != "mundo" else (0, padre, orden)
    area = np.broadcast_to(ky * kx, (H, W)).astype(np.float32).ravel().copy(); ac = acumula(padre, orden, area).reshape(H, W)
    rio = np.zeros((H, W), np.float32)
    if n != "mundo":
        for lim, r in ((5000, .6), (20000, .85), (80000, 1.25), (300000, 1.8)):
            m = ((ac > lim) & (ht < 0) & (ht > -125)).astype(np.float32); rio = np.maximum(rio, np.clip(G(m, r) * (2.1 * r), 0, 1) * (.55 + .15 * min(3, math.log10(lim / 2500) * 1.6)))
        rio = np.clip(rio, 0, 1)
    np.save(f"{CACHE}/{n}_F.npy", F); np.save(f"{CACHE}/{n}_h2.npy", h.astype(np.float32)); np.save(f"{CACHE}/{n}_rio.npy", (rio * 255).astype(np.uint8)); np.save(f"{CACHE}/{n}_mar.npy", mar)
    e = cv2.distanceTransform(tierra.astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform(mar.astype(np.uint8), cv2.DIST_L2, 5); np.save(f"{CACHE}/{n}_costa.npy", np.clip(G(e, .7) * 12 + 128, 0, 255).astype(np.uint8))
    print(n, "niveles", float(mar.mean()), flush=True)

def hielo(n):
    """distancia (km) al borde del hielo del último máximo glacial y tamaño de cada manto"""
    d = json.load(open(f"{CACHE}/hielo.geojson")); g = [f["geometry"] for f in d["features"] if f["properties"]["key"] == "lgm"]
    if n == "mundo":      # en proyección polar equidistante, para medir bien las distancias, y vuelta a lat/lon
        N = 5200; KM = 13000 / N; m = np.zeros((N, N), np.uint8)
        def P(a): r = (90 - a[:, 1]) * 111.2 / KM; t = np.radians(a[:, 0]); return np.c_[N / 2 + r * np.sin(t), N / 2 + r * np.cos(t)]
        for q in g:
            for rs in anillos(q):
                fino = [np.concatenate([np.linspace(a, b, max(2, int(np.abs(b - a).max() * 2)), endpoint=False) for a, b in zip(r[:-1], r[1:])]) for r in rs]; t = np.zeros_like(m); cv2.fillPoly(t, [np.round(P(a) * 16).astype(np.int32) for a in fino], 1, 8, 4); np.maximum(m, t, out=m)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); D = cv2.distanceTransform(m, cv2.DIST_L2, 5) * KM; D = D * (1 + .10 * ruido(N, N, 60, 5)); lab, k = ndi.label(m); mx = ndi.maximum(D, lab, np.arange(k + 1)); T = np.asarray(mx, np.float32)[lab]; T = np.where(m > 0, T, 0)
        D = np.where(m > 0, D, -cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) * KM); T = np.where(m > 0, T, G(T, 6) / np.maximum(G(m.astype(np.float32), 6), .02)).astype(np.float32); D = np.where(m > 0, D, np.maximum(D, -200)).astype(np.float32); np.savez(f"{CACHE}/hielo_polar.npz", D=D, T=T)
    z = np.load(f"{CACHE}/hielo_polar.npz"); D, T = z["D"], z["T"]; N = D.shape[0]; KM = 13000 / N; lo0, la0, lo1, la1, W, H = ZONAS[n]; k = 1 if n == "mundo" else 2
    w, hh = W // (4 if n == "mundo" else k), H // (4 if n == "mundo" else k); lo = np.radians(lo0 + (np.arange(w) + .5) / w * (lo1 - lo0)); r = (90 - (la1 - (np.arange(hh) + .5) / hh * (la1 - la0))) * 111.2 / KM
    X = (N / 2 + r[:, None] * np.sin(lo)[None]).astype(np.float32); Y = (N / 2 + r[:, None] * np.cos(lo)[None]).astype(np.float32)
    np.save(f"{CACHE}/{n}_hielo.npy", np.dstack([cv2.remap(D, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=-200), cv2.remap(T, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)]).astype(np.float32)); print(n, "hielo", flush=True)

def tira_y_afloja(f, m):
    """rellena los huecos con el color de alrededor, de grueso a fino"""
    P = [(f * m[..., None], m)]
    while min(P[-1][1].shape) > 3: a, b = P[-1]; s = ((a.shape[1] + 1) // 2, (a.shape[0] + 1) // 2); P.append((cv2.resize(a, s, interpolation=cv2.INTER_AREA), cv2.resize(b, s, interpolation=cv2.INTER_AREA)))
    c = P[-1][0] / np.maximum(P[-1][1], 1e-6)[..., None]
    for a, b in P[-2::-1]: c = cv2.resize(c, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR); w = np.clip(b * 1.0, 0, 1)[..., None]; c = np.where(b[..., None] > 1e-4, a / np.maximum(b, 1e-6)[..., None], c) * w + c * (1 - w)
    return c
# trozos de tierra real de los que se toma el grano del terreno descubierto: (lon0, lat0, lon1, lat1)
MUESTRA = {"mundo": (100, 58, 118, 66), "bering": (201.5, 63.2, 205.5, 65.6), "europa": (9.0, 52.2, 14.5, 54.0), "florida": (-88, 31.2, -83, 34.2)}
def grano(sat, n, muestra=None, entero=False):
    """textura del terreno descubierto: trozos barajados de una foto real cercana, sin su color"""
    lo0, la0, lo1, la1, W, H = ZONAS[n]; a, b, c, d = MUESTRA.get(n, (0, 0, 1, 1)); x0, x1 = int((a - lo0) / (lo1 - lo0) * W), int((c - lo0) / (lo1 - lo0) * W); y0, y1 = int((la1 - d) / (la1 - la0) * H), int((la1 - b) / (la1 - la0) * H)
    
    if muestra is not None: lo0, la0, lo1, la1, W_, H_ = ZONAS["mundo"]; x0, x1 = int((a - lo0) / (lo1 - lo0) * W_), int((c - lo0) / (lo1 - lo0) * W_); y0, y1 = int((la1 - d) / (la1 - la0) * H_), int((la1 - b) / (la1 - la0) * H_); sat = muestra
    if entero: y0, y1, x0, x1 = 0, sat.shape[0], 0, sat.shape[1]
    q = np.asarray(sat[y0:y1, x0:x1]).astype(np.float32) @ np.array([.3, .55, .15], np.float32); q = np.log((q + 8) / (G(q, 24) + 8)); q = np.clip(q, -.42, .42); h, w = q.shape; r = np.random.default_rng(11); s = np.zeros((H, W), np.float32); p = np.zeros((H, W), np.float32)
    X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); B = min(230, h - 60, w - 60); jy, jx = np.arange(H // B + 3), np.arange(W // B + 3)
    wx = ruido(H, W, 260, 21, 1) * 22; wy = ruido(H, W, 260, 22, 1) * 22
    for o in range(3):      # tres rejillas desfasadas que se funden sin perder contraste
        ox, oy = o * B / 3, (o * 2 % 3) * B / 3; u, v = (X + ox) / B, (Y + oy) / B; i, j = np.floor(v).astype(np.int32), np.floor(u).astype(np.int32); fx, fy = u - j, v - i; peso = (np.sin(np.pi * fx) * np.sin(np.pi * fy)) ** 2 + 1e-4
        rx, ry = r.random((len(jy) + 2, len(jx) + 2)).astype(np.float32) * (w - B - 40) + 20, r.random((len(jy) + 2, len(jx) + 2)).astype(np.float32) * (h - B - 40) + 20
        s += (peso * cv2.remap(q, (rx[i, j] + fx * B + wx).astype(np.float32), (ry[i, j] + fy * B + wy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)).astype(np.float32); p += (peso * peso).astype(np.float32)
    return s / np.sqrt(p)
def grano_polar():
    """el mismo grano, calculado en proyección polar: cerca del polo la rejilla lat/lon lo estiraría en vetas"""
    p = f"{CACHE}/grano_polar.npy"
    if os.path.exists(p): return np.load(p)
    lo0, la0, lo1, la1 = MUESTRA["mundo"]; W, H = ZONAS["mundo"][4:]; m = np.asarray(np.load(f"{CACHE}/mundo_sat.npy", mmap_mode="r")[int((90 - la1) / 180 * H):int((90 - la0) / 180 * H), int((lo0 + 180) / 360 * W):int((lo1 + 180) / 360 * W)]); m = cv2.resize(m, (int(m.shape[1] * .47), m.shape[0]), interpolation=cv2.INTER_AREA)
    N = 4600; ZONAS["polar"] = (0, 0, 1, 1, N, N); r = grano(m, "polar", entero=True); np.save(p, r); return r
def grano_mundo(sat, n, muestra):
    g = grano(sat, n, muestra); _, _, lat = km_px(n)
    if lat.max() < 44: return g
    lo0, la0, lo1, la1, W, H = ZONAS[n]; q = grano_polar(); N = q.shape[0]; r = (90 - lat) * 111.2 / 2.44; lo = np.radians(lo0 + (np.arange(W) + .5) / W * (lo1 - lo0))[None]; k = np.clip((lat - 44) / 6, 0, 1)
    return g * (1 - k) + k * cv2.remap(q, (N / 2 + r * np.sin(lo)).astype(np.float32), (N / 2 + r * np.cos(lo)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def color(n):
    """el mundo se hace por trozos con solape (memoria) y se funden las juntas"""
    if n != "mundo": c, a = _color(n, satelite(n), np.load(f"{CACHE}/{n}_h2.npy"), np.load(f"{CACHE}/{n}_mar.npy"), np.load(f"{CACHE}/{n}_rio.npy")); np.save(f"{CACHE}/{n}_c.npy", c); np.save(f"{CACHE}/{n}_agua.npy", a); return
    W, H = ZONAS[n][4:]; M, P = 700, 256; i0 = lambda q: np.load(f"{CACHE}/mundo_{q}.npy", mmap_mode="r"); C = np.zeros((H, W, 4), np.uint8); A = np.zeros((H, W), np.uint8); X = [0, 4096, 8192, 12288, W]; Y = [0, 2730, 5460, H]
    for j in range(3):
        for i in range(4):
            x0, x1, y0, y1 = X[i] - M, X[i + 1] + M, max(0, Y[j] - M), min(H, Y[j + 1] + M); ix = np.arange(x0, x1) % W; cr = lambda a: np.asarray(a[y0:y1])[:, ix]
            ZONAS["trozo"] = (-180 + x0 / W * 360, 90 - y1 / H * 180, -180 + x1 / W * 360, 90 - y0 / H * 180, x1 - x0, y1 - y0); MUESTRA["trozo"] = MUESTRA["mundo"]
            c, a = _color("trozo", cr(satelite(n)), cr(i0("h2")), cr(i0("mar")), cr(i0("rio")), satelite(n))
            def rampa(m, a0, a1, b, borde): q = np.arange(a0, a1); u = np.clip((q - (b[0] - P)) / (2 * P), 0, 1) if not borde else np.ones(len(q)); return u
            wx = rampa(0, x0, x1, (X[i],), i == 0)[None]; wy = rampa(0, y0, y1, (Y[j],), j == 0)[:, None]; w = np.broadcast_to(wx * wy, a.shape).astype(np.float32); u = slice(M if i == 0 else M - P, M + X[i + 1] - X[i] + (P if i < 3 else 0)); v = slice(0 if j == 0 else Y[j] - P - y0, Y[j + 1] - y0 + (P if j < 2 else 0)); X_ = slice(x0 + u.start, x0 + u.stop); Y_ = slice(y0 + v.start, y0 + v.stop)
            w = w[v, u]; C[Y_, X_] = (c[v, u] * w[..., None] + C[Y_, X_] * (1 - w[..., None])).astype(np.uint8); A[Y_, X_] = (a[v, u] * w + A[Y_, X_] * (1 - w)).astype(np.uint8)
    np.save(f"{CACHE}/mundo_c.npy", C); np.save(f"{CACHE}/mundo_agua.npy", A)
def _color(n, sat, h, mar, rio0, muestra=None):
    lo0, la0, lo1, la1, W, H = ZONAS[n]; ky, kx, lat = km_px(n); f = np.asarray(sat).astype(np.float32); gordo = n == "trozo"; w3 = np.array([.3, .55, .15], np.float32)
    azul = np.clip((34 - np.abs(f - np.array([2, 5, 20], np.float32)).sum(2)) / 14, 0, 1)      # agua en la foto de la NASA
    buena = ((~mar) & (azul < .05)).astype(np.uint8); buena = cv2.erode(buena, np.ones((3, 3), np.uint8)).astype(np.float32); l = f @ w3
    nieve = np.clip((l - 150) / 30, 0, 1) * np.clip(1 - (f[..., 0] - f[..., 2] - 14) / 20, 0, 1)
    # --- terreno descubierto: color de la tierra vecina + grano real
    m = buena * (nieve < .05); base = tira_y_afloja(f, m); base = np.dstack([G(base[..., i], 9 if not gordo else 4) for i in range(3)])
    g = grano_mundo(sat, n, muestra) if gordo else grano(sat, n); lb = (base @ w3)[..., None]; base = base * .86 + np.array([92, 88, 58], np.float32) * lb / 84 * .14; base = base * np.clip(66 / (lb + 8), .75, 1.5) ** .5
    r = ruido(H, W, 260 if not gordo else 60, 31, 6)[..., None] * np.clip(1 - (lat - 48) / 14, .12, 1)[..., None]; fondo = base * np.exp(.85 * g)[..., None] * (1 + .07 * r); fondo = fondo * (1 + r * np.array([.05, .0, -.03], np.float32))
    prof = np.clip(-h / 120, 0, 1)[..., None]; hondo = np.array([88, 92, 84], np.float32) * (1 + .10 * r); k = np.clip((-h - 125) / 60, 0, 1)[..., None]; fondo = fondo * (1 - k) + hondo * k
    # --- tierra de hoy: misma receta que mapa-realista (contraste local, arena, hielo)
    t = np.where((azul > .05)[..., None] & mar[..., None], fondo, f); l = t @ w3; d = .60 * (l - G(l, 14)) + .55 * (l - G(l, 1.6)); hi = np.clip((l - 185) / 40, 0, 1) * np.clip(1 - (t[..., 0] - t[..., 2] - 14) / 20, 0, 1); ar = np.clip((l - 105) / 45, 0, 1) * (1 - hi)
    t = t * (1 + np.clip(d * (1 + .35 * ar) / (l + 26), -.5, .6) * (1 - .6 * hi))[..., None]; t = 255 * np.clip(t / 255, 0, 1.2) ** (.86 + .22 * ar)[..., None] * (1 - .16 * hi[..., None])
    a = G(mar.astype(np.float32), .8)[..., None]; fondo = 255 * np.clip(fondo / 255, 0, 1.2) ** .90; c = t * (1 - a) + fondo * a
    # --- agua dulce: lagos de hoy (solo donde la foto es agua)
    lagos = pinta([q["geometry"] for q in json.load(open(f"{CACHE}/lakes.json"))["features"]], n) > 127; lg = cv2.dilate(lagos.astype(np.uint8), np.ones((3, 3), np.uint8)) * np.clip((58 - G(f @ w3, .8)) / 20, 0, 1) * (~mar); rio = np.maximum(rio0.astype(np.float32) / 255 * mar, G(np.maximum(lg, azul * (~mar) * (h > -80)), .6))
    # --- luz horneada: relieve a varias escalas, sol del noroeste
    px = ky * 1000; asp = kx / ky; E = 1.75 * (px / 300) ** .60; hs = h + np.where((h < 0) & (h > -140), 0, 0)
    vis = np.where(h > 0, np.where(h < 60, h * 2.2, h + 72), np.where(h > -130, h * 3.2, (h + 130) * 1.15 - 416)).astype(np.float32)      # las plataformas son casi llanas: se acentúan
    if not gordo: vis = np.where(h < 40, G(vis, 1.3), vis)
    vis += np.where(mar & (h > -135), g * 9, 0)
    def luz(a, e):
        gx, gy = cv2.Sobel(a, cv2.CV_32F, 1, 0, scale=e / 8) / (px * np.maximum(asp, .15)), cv2.Sobel(a, cv2.CV_32F, 0, 1, scale=e / 8) / px; nn = np.sqrt(gx * gx + gy * gy + 1); s = 0
        for az, al, w in ((-45, 40, .62), (0, 45, .20), (-90, 45, .18)): a_, b_ = math.radians(az), math.radians(al); s = s + w * np.clip((-gx * math.sin(a_) * math.cos(b_) + gy * math.cos(a_) * math.cos(b_) + math.sin(b_)) / nn / math.sin(b_), 0, 1.9)
        return s
    def oclu(a, e):
        t = np.zeros_like(a); r = np.zeros_like(a)
        for q, w in ((1.5, .20), (4, .26), (11, .30), (30, .34)): u = (G(a, q) - a) / (q * px) * e; t += w * np.clip(u, 0, 1.2); r += w * np.clip(-u, 0, .6)
        return np.exp(-2.6 * t) * (1 + .38 * r)
    st = np.clip(.16 + .84 * (.70 * luz(vis, E) + .30 * luz(G(vis, 5), E * 1.8)), .10, 1.75); st = np.clip(st * oclu(vis, E * 1.5), .08, 1.85)
    print(n, "color", c.mean((0, 1)), flush=True); return np.dstack([np.clip(c, 0, 255), np.clip(st * 128, 0, 255)]).astype(np.uint8), (np.clip(rio, 0, 1) * 255).astype(np.uint8)
if __name__ == "__main__":
    for q in sys.argv[2:]: {"niveles": niveles, "hielo": hielo, "color": color}[q](sys.argv[1])
