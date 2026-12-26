"""CO₂ real hora a hora (simulación GEOS/DYAMOND de la NASA, 14 ene – 3 mar 2020; SVS 5196) sacado de sus dos globos y llevado a longitud/latitud.
La cámara de esos vídeos se calibró contra las costas. Un fotograma = una hora. → cache/gas_zoom.npy, gas_orbita.npy y datos/amazonia.json"""
import os, sys, json, subprocess, numpy as np, cv2
from multiprocessing import Pool
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); C = R + "/cache/"; U = "https://science.nasa.gov/wp-content/uploads/2024/07/dyamondpointcloud-"
V = dict(zoom=(U + "3-29-2023a-dyamond-co2-anim-globe-zoom-2160p30-colorbar.mp4", 0, 200), orbita=(U + "12-1-2023b-dyamond-co2-anim-globe-orbit-2160p30-colorbar.mp4", 760, 1172))
LO0, LO1, LA0, LA1, W, H = -170., -10., -62., 84., 1600, 1460; F = 1.48
def camara(v, f):
    if v == "zoom": return -96.84, 37.8, float(np.interp(f, (0, 50, 105, 157, 210), (5.956, 5.583, 5.158, 4.794, 4.447)))
    return float(np.interp(f, (730, 830, 930, 1030, 1150, 1176), ORB)), 0., 5.99
ORB = (-7.06, -27.49, -47.96, -68.41, -91.9, -95.4)
lo = np.radians(LO0 + (np.arange(W) + .5) * (LO1 - LO0) / W)[None]; la = np.radians(LA1 - (np.arange(H) + .5) * (LA1 - LA0) / H)[:, None]; PT = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la) * np.ones_like(lo)], -1).astype(np.float32)
def mapas(v, f, w, h):
    lon, lat, D = camara(v, f); a, b = np.radians(lon), np.radians(lat); n = np.array([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)]); e = np.array([-np.sin(a), np.cos(a), 0]); u = np.cross(n, e); z = D - PT @ n
    x = (PT @ e) / z * F * w + w / 2; y = -(PT @ u) / z * F * w + h / 2; q = n * D - PT; mu = (PT * q).sum(-1) / np.linalg.norm(q, axis=-1); return x.astype(np.float32) - .5, y.astype(np.float32) - .5, mu.astype(np.float32)
def tramo(a):
    v, f0, f1, o = a; c = cv2.VideoCapture(f"{C}{v}.mp4"); c.set(cv2.CAP_PROP_POS_FRAMES, f0); cv2.setNumThreads(1); M = np.load(f"{C}crudo_{v}.npy", mmap_mode="r+")
    for f in range(f0, f1):
        ok, im = c.read(); im = cv2.resize(im, (2560, 1440), interpolation=cv2.INTER_AREA).astype(np.float32); d = im[..., 2] - im[..., 0]; x, y, mu = mapas(v, f, 2560, 1440); q = cv2.remap(d, x, y, cv2.INTER_LINEAR, borderValue=0); M[f - o] = np.where((mu > .06) & (y < 1438), np.clip(q, 1, 255), 0)      # 0 = sin dato
    return f1 - f0
def base(a):
    v, y0, y1 = a; M = np.load(f"{C}crudo_{v}.npy", mmap_mode="r"); q = np.asarray(M[::5, y0:y1]).astype(np.float32); q[q == 0] = np.nan
    import warnings; warnings.simplefilter("ignore"); return y0, np.nan_to_num(np.nanpercentile(q, 7, axis=0), nan=20.)
if __name__ == "__main__":
    for v, (u, a, b) in V.items():
        if not os.path.exists(f"{C}{v}.mp4"): subprocess.run(["curl", "-sL", "-o", f"{C}{v}.mp4", u], check=True)
        np.lib.format.open_memmap(f"{C}crudo_{v}.npy", "w+", np.uint8, (b - a, H, W))
    with Pool(4) as p:
        L = [(v, f, min(f + 26, b), a) for v, (_, a, b) in V.items() for f in range(a, b, 26)]; print(sum(p.imap_unordered(tramo, L)), "horas")
        for v in V: B = np.zeros((H, W), np.float32); [B.__setitem__(slice(y, y + len(q)), q) for y, q in p.imap_unordered(base, [(v, y, min(y + 146, H)) for y in range(0, H, 146)])]; np.save(f"{C}base_{v}.npy", cv2.GaussianBlur(B, (0, 0), 1.2))
    o = {}      # pulso de la Amazonía, hora a hora
    for v, y, x, k in (("zoom", (760, 890), (950, 1100), 145), ("orbita", (700, 860), (1000, 1200), 125)):
        M = np.load(f"{C}crudo_{v}.npy", mmap_mode="r")[:, y[0]:y[1], x[0]:x[1]]; B = np.load(f"{C}base_{v}.npy")[y[0]:y[1], x[0]:x[1]]; o[v] = [round(float(np.clip(m.astype(float) - B, 0, None).mean()) / k, 3) for m in M]
    json.dump(o, open(R + "/datos/amazonia.json", "w"))
