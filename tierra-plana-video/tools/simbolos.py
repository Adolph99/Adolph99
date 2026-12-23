"""Símbolo de quien habla: mapa plano (arriba a la derecha) = terraplanista, globo (arriba a la izquierda) = quien desmiente.
python3 tools/simbolos.py iconos            → public/simbolos/{plana,globo}.png  (con el mismo mapa del vídeo)
python3 tools/simbolos.py prueba out/x.jpg  → muestra sobre fotogramas de out/imagen.mp4"""
import sys, os, subprocess, json, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../src"))
from PIL import Image, ImageDraw, ImageFilter
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); DIR = "public/simbolos"; N = 480
COL = dict(plana=(255, 178, 66), globo=(115, 204, 255)); LADO = dict(plana=1080 - 128, globo=128); Y, DIAM = 226, 172   # centro y tamaño, en 1080×1920

def iconos():
    from motor import Motor, Camara, unit, AQUI; from toma import grueso; os.makedirs(DIR, exist_ok=True); m = Motor(1., f"{AQUI}/cache/tex")
    for n, k, cam in (("plana", 0., Camara(90., -78., 0., 21., 54, 360, 0., 1.)), ("globo", 1., Camara(12., -70., 1., 6.8, 0, 360, 1., 1.))):
        L = unit(-.55 * cam.r + .55 * cam.u - .70 * cam.f) if k else unit(np.array([0, 0, .62]) - .55 * cam.r - .25 * cam.f * [1, 1, 0]); mu = 0. if k else 1.6
        m.empieza(); m.tierra(cam, k, 14, mu, [], L=L, luzE=.85 * k, atm=k, liso=0., noche=0., osc=0., foco=(0, 0, 0, 0), focoC=(0, 0, 0), limbo=k, bruma=0., claro=1.25, enfoque=None)
        if not k: m.canto(cam, grueso(0) * 1.8, unit(L + .25 * cam.r - .25 * cam.f), mu, 0., 14)
        m.fondo(cam, k, L, 0., 0., 0.); m.revela(); a = m.lee().astype(int); q = a.max(2) > 46; ys, xs = np.where(q); print(n, xs.min(), xs.max(), ys.min(), ys.max())
        cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2; r = (xs.max() - xs.min()) / 2 * (1.13 if not k else 1.16); im = Image.fromarray(a.astype("u1")).crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r))).resize((N, N), Image.LANCZOS)
        S = 2; M = Image.new("L", (N * S, N * S)); ImageDraw.Draw(M).ellipse([14 * S, 14 * S, (N - 14) * S, (N - 14) * S], fill=255); M = M.resize((N, N), Image.LANCZOS); o = Image.new("RGBA", (N, N)); o.paste(im, (0, 0), M)
        A = Image.new("RGBA", (N * S, N * S)); ImageDraw.Draw(A).ellipse([8 * S, 8 * S, (N - 8) * S, (N - 8) * S], outline=COL[n] + (255,), width=15 * S); o.alpha_composite(A.resize((N, N), Image.LANCZOS)); o.save(f"{DIR}/{n}.png")

def pega(im, n, a=1., pulso=0.):
    """dibuja el símbolo n sobre im (RGBA o RGB) con opacidad a y latido según la voz"""
    e = im.width / 1080; d = DIAM * e * (.80 + .20 * a) * (1 + .07 * pulso); ic = Image.open(f"{DIR}/{n}.png").resize((round(d), round(d)), Image.LANCZOS); g = round(26 * e); w = ic.width + 2 * g; cap = Image.new("RGBA", (w, w))
    so = Image.new("RGBA", (w, w)); ImageDraw.Draw(so).ellipse([g - 2, g - 2, w - g + 2, w - g + 2], fill=(0, 0, 0, 150)); cap.alpha_composite(so.filter(ImageFilter.GaussianBlur(9 * e))); cap.alpha_composite(ic, (g, g)); cap.putalpha(cap.getchannel("A").point(lambda x: int(x * a)))
    x = LADO[n] * e - w / 2; im.alpha_composite(cap, (round(x), round(Y * e - w / 2))); return im

def prueba(sal):
    F = []
    for t, n in ((1.2, "plana"), (12.2, "globo"), (17., "plana"), (45.5, "globo")):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", "out/ligera.mp4", "-frames:v", "1", "out/f.png"], check=True); F.append(np.array(pega(Image.open("out/f.png").convert("RGBA"), n).convert("RGB"))); F.append(np.full((F[-1].shape[0], 16, 3), 40, "u1"))
    Image.fromarray(np.concatenate(F[:-1], 1)).save(sal, quality=92)
if __name__ == "__main__": iconos() if sys.argv[1] == "iconos" else prueba(sys.argv[2])
