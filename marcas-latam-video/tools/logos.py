"""Foto de perfil oficial de cada marca (datos/perfiles, 150 px) -> logo recortado y suavizado con transparencia (public/logos, 1200 px)."""
import os, sys, numpy as np, cv2
# marca: (cuenta de Instagram, recorte x0 y0 x1 y1 en tanto por uno, modo, contraste, centro) · modo: b = blanco, n = negro, c = sus colores
L = {
 "totto": ("tottobrand", (.14, .345, .86, .645), "c"), "velez": ("velezartisan", (.1, .38, .9, .62), "b"), "arturocalle": ("arturocalleoficial", (.1, .28, .9, .72), "b"), "studiof": ("studiofcolombia", (.05, .38, .95, .62), "n"), "leonisa": ("leonisa", (.1, .4, .695, .62), "b"),
 "charly": ("charlyfutbol", (.15, .15, .85, .85), "b"), "pirma": ("pirma_oficial", (.08, .25, .92, .75), "n"), "panam": ("panamoficial", (.08, .2, .92, .8), "n"), "flexi": ("flexizapateria", (.1, .28, .9, .70), "b"), "cuidado": ("cuidadoconelperromx", (.08, .28, .92, .7), "b"),
 "saul": ("saul", (.15, .3, .85, .7), "b"), "adoc": ("adoc_sv", (.1, .4, .9, .62), "b"), "clandestina": ("clandestina99", (.15, .15, .85, .85), "b"), "ovejita": ("ovejitavenezuela", (.05, .04, .95, .95), "b"),
 "marathon": ("marathon_ecuador", (.06, .38, .94, .64), "b"), "deprati": ("deprati", (.1, .15, .9, .85), "b"), "etafashion": ("etafashion_ec", (.03, .4, .97, .6), "b"),
 "topitop": ("topitop_pe", (.1, .1, .9, .9), "c"), "platanitos": ("platanitosperu", (.15, .1, .85, .9), "c"), "renzocosta": ("renzocostaperu", (.05, .35, .95, .66), "b"),
 "lippi": ("lippioutdoor", (.1, .28, .9, .72), "b"), "tricot": ("tricotchile", (.08, .33, .95, .66), "b"), "guante": ("zapatosguante", (.1, .4, .9, .6), "b"),
 "topper": ("topper_argentina", (.12, .22, .88, .8), "b"), "lamartina": ("lamartinapolo", (.12, .2, .88, .75), "b"), "rapsodia": ("rapsodiaoficial", (.08, .4, .92, .6), "b"), "prune": ("pruneoficial", (.1, .35, .9, .65), "n"), "kosiuko": ("kosiuko", (.05, .4, .95, .6), "b"),
 "indian": ("indianuruguay", (.2, .12, .8, .85), "b"), "manos": ("manosdeluruguay", (.15, .12, .85, .85), "n"), "martel": ("martelpy", (.03, .28, .97, .74), "n"),
 "havaianas": ("havaianas", (.15, .12, .85, .85), "b"), "melissa": ("melissaoficial", (.05, .2, .95, .625), "n"), "olympikus": ("olympikus", (.1, .3, .9, .7), "b"), "hering": ("hering_oficial", (.08, .18, .92, .88), "b"), "osklen": ("osklen", (.18, .18, .82, .82), "n"), "farmrio": ("adorofarm", (.05, .35, .95, .65), "n")}
MARCA_R = "flexi pirma panam cuidado lippi topper".split()      # se les quita el «®», ilegible a este tamaño
def limpia(s, n):
    """quita el ® y lo que toca el borde del recorte (las luces navideñas de la foto de Totto)"""
    k, e, b, c = cv2.connectedComponentsWithStats((s > .3).astype(np.uint8), connectivity=8); X = np.argwhere(s > .5)[:, 1]; x0, x1 = X.min(), X.max(); W = x1 - x0; s = s.copy()
    for i in range(1, k):
        x, y, w, h, a = b[i]; borde = n == "totto" and (x <= 1 or y <= 1 or x + w >= s.shape[1] - 1 or y + h >= s.shape[0] - 1 or a < 900); r = n in MARCA_R and c[i][0] > x0 + .935 * W and w < .1 * W and h < .1 * W
        if borde or r: s[cv2.dilate((e == i).astype(np.uint8), np.ones((9, 9))) > 0] = 0
    return s
def saca(n):
    c, (x0, y0, x1, y1), m = L[n]; im = cv2.imread(f"datos/perfiles/{c}.jpg").astype(np.float32); im = im[:, :, ::-1]; h, w = im.shape[:2]; im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    fondo = np.median(np.concatenate([im[:3].reshape(-1, 3), im[-3:].reshape(-1, 3), im[:, :3].reshape(-1, 3), im[:, -3:].reshape(-1, 3)]), 0); d = np.linalg.norm(im - fondo, axis=2); a = d / np.percentile(d[d > d.max() * .5], 60)
    k = 8; A = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); A = cv2.GaussianBlur(A, (0, 0), k * .34); fino = cv2.GaussianBlur(cv2.dilate(a, np.ones((3, 3))), (0, 0), 1.2); fino = np.clip(cv2.resize(fino, A.shape[::-1], interpolation=cv2.INTER_LINEAR), .35, 1); u = .47 * fino      # umbral más bajo en los trazos finos
    s = np.clip((A - u) / .16 + .5, 0, 1); s = limpia(s * s * (3 - 2 * s), n)
    if m == "c":
        C = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); nuc = cv2.erode((s > .98).astype(np.uint8), np.ones((5, 5))); C = cv2.inpaint(np.clip(C, 0, 255).astype(np.uint8), 1 - nuc, 5, cv2.INPAINT_TELEA) if nuc.sum() else C.astype(np.uint8)
        if n == "totto": q = C.astype(np.float32); C = np.where((q.max(2) - q.min(2) < 70)[..., None], 255, C).astype(np.uint8)      # letras en blanco puro; los puntos, en su color
    else: C = np.full((*s.shape, 3), 255 if m == "b" else 12, np.uint8)
    q = np.argwhere(s > .5); (p0, r0), (p1, r1) = q.min(0), q.max(0); e = 12; p0, r0 = max(0, p0 - e), max(0, r0 - e); o = np.dstack([C[..., ::-1], (s * 255).astype(np.uint8)])[p0:p1 + e, r0:r1 + e]; cv2.imwrite(f"public/logos/{n}.png", o); return o.shape
if __name__ == "__main__":
    from PIL import Image, ImageDraw
    for n in L: print(n, saca(n)[:2], end=" · ")
    o = Image.new("RGB", (8 * 250, 5 * 190), (190, 90, 60)); d = ImageDraw.Draw(o)
    for i, n in enumerate(L): im = Image.open(f"public/logos/{n}.png"); im.thumbnail((230, 155), Image.LANCZOS); o.paste(im, (i % 8 * 250 + 10, i // 8 * 190 + 8), im); d.text((i % 8 * 250 + 10, i // 8 * 190 + 172), n, "white")
    o.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/logos.png")
