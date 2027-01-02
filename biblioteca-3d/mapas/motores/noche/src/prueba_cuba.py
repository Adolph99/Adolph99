"""Prueba del apagón de Cuba, con tiempos de voz estimados (todavía no hay voz).  prueba_cuba.py hoja x.jpg t… | tramo x.mp4 f0 f1"""
import sys, subprocess
from motor import *; from apagon import *
DUR, T0, VUELVE = 16.5, 5.15, 12.6
CAM = Cam([(-1, -73.0, 19.6, 19), (.6, -73.4, 19.7, 18), (3.0, -79.55, 21.2, 13.6), (11.5, -79.55, 21.25, 12.7), (18, -79.6, 21.3, 12.3)])
FR = [(.4, 1.9, "¿Y la isla que se apagó entera?"), (2.3, 3.2, "Es esta: Cuba."), (3.7, 5.2, "Fíjate bien en sus luces…"), (7.7, 9.2, "Así se quedó el país entero."), (9.6, 12.2, "Al menos ocho veces, solo en dos mil veintiséis."), (12.6, 14.9, "Y cada vez hubo que encenderlo por partes.")]
def grupos():
    r = []
    for a, b, s in FR:
        w = s.split(); L = np.cumsum([0] + [len(x) + 1 for x in w]) / sum(len(x) + 1 for x in w); T = [a + (b - a) * x for x in L]; g = [[]]
        for x, u in zip(w, T):
            if g[-1] and len(" ".join(q[0] for q in g[-1]) + x) > 20: g.append([])
            g[-1].append((x.strip(".,:…"), u))
        for i, q in enumerate(g): r.append((q[0][1], g[i + 1][0][1] if i + 1 < len(g) else b + .25, q))
    return r
GR = grupos()
def sub(f, t):
    for a, b, q in GR:
        if a <= t < b:
            fu = fuente(800, round(80 * ESC)); e = 19 * ESC; an = [ancho_txt(w, fu, 0) for w, _ in q]; x = (W - sum(an) - e * (len(q) - 1)) / 2; act = max(i for i, (_, u) in enumerate(q) if t >= u or i == 0)
            for i, (w, u) in enumerate(q):
                if t >= u: f.sprite(sprite_txt(w, 80, ORO if i == act else BLANCO, 800, 0, 1.15), x + an[i] / 2, H * .625, clamp((t - u + .04) / .10))
                x += an[i] + e
def cuadro(n, fps=FPS):
    t = n / fps; f = Cuadro(CAM.at(t), t); osc = ss(t, T0 + 1.1, T0 + 1.7) * (1 - ss(t, VUELVE, VUELVE + 2)); f.limite("CUB", ss(t, 2.4, 3.0) * (.9 - .45 * osc), ss(t, 2.4, 3.9)); apagon(f, "CUB", t, T0, VUELVE)
    foco = ss(t, 2.4, 3.6) * .5; q = 1 - foco * (1 - mascara(f.v, "CUB")); f.luz = q if f.luz is None else f.luz * q      # los vecinos bajan un poco: siguen encendidos sin robar la atención
    f.sprite(sprite_txt("Cuba", 78, BLANCO), W * .5, H * .285, vis(t, 2.85, T0 + 1.35, .3)); a = vis(t, 10.0, 12.9, .35); f.sprite(sprite_txt("8 apagones nacionales", 62, BLANCO), W / 2, H * .268, a); f.sprite(sprite_txt("de enero a septiembre de 2026", 50, ORO), W / 2, H * .268 + 74 * ESC, a)
    sub(f, t); o = compone(f, n); k = min(1, .35 + t / .5) * (1 - ss(t, DUR - .5, DUR)); return o if k >= 1 else (o * k).astype(np.uint8)
if __name__ == "__main__":
    cv2.setNumThreads(1); m, p, *a = sys.argv[1:]
    if m == "hoja":
        I = [cuadro(round(float(q) * 60), 60) for q in a]; c = min(8, len(I)); o = np.zeros((-(-len(I) // c) * (H + 6), c * (W + 6), 3), np.uint8)
        for i, q in enumerate(I): o[i // c * (H + 6):, i % c * (W + 6):][:H, :W] = q
        Image.fromarray(o).save(p, quality=90)
    else:
        f0, f1 = map(int, a); ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-pix_fmt", "yuv420p", "-threads", "1", p], stdin=subprocess.PIPE)
        for n in range(f0, f1): ff.stdin.write(cuadro(n).tobytes())
        ff.stdin.close(); ff.wait()
