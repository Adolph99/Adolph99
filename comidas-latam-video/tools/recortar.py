"""Recorta el plato de una foto: python3 tools/recortar.py foto.jpg salida.png [modelo isnet] [x0,y0,x1,y1 en fracción] [elipse]
Con «elipse» el borde sale de un óvalo (platos redondos vistos desde arriba); sin él, de ISNet (github.com/danielgatis/rembg/releases)."""
import sys, os, numpy as np, cv2
from PIL import Image, ImageOps
def alfa(im, modelo, u=[None]):
    import onnxruntime as ort
    if u[0] is None: o = ort.SessionOptions(); o.intra_op_num_threads = 4; u[0] = ort.InferenceSession(modelo, o, providers=["CPUExecutionProvider"])
    x = np.asarray(im.resize((1024, 1024), Image.LANCZOS), np.float32); x = x / max(x.max(), 1e-6) - .5; y = u[0].run(None, {u[0].get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]; y = (y - y.min()) / (y.max() - y.min()); return cv2.resize(y, im.size, interpolation=cv2.INTER_CUBIC).clip(0, 1)
def recorta(foto, modelo, caja=None, elipse=None, varias=False, lado=900):
    im = ImageOps.exif_transpose(Image.open(foto)).convert("RGB"); w, h = im.size
    if caja: im = im.crop([int(q * s) for q, s in zip(caja, (w, h, w, h))]); w, h = im.size
    if elipse: cx, cy, rx, ry, g = elipse; m = np.zeros((h * 4, w * 4), np.uint8); cv2.ellipse(m, (int(cx * w * 4), int(cy * h * 4)), (int(rx * w * 4), int(ry * w * 4)), g, 0, 360, 255, -1); a = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA) / 255.
    else:
        a = np.clip((alfa(im, modelo) - .35) / .4, 0, 1); n, l, st, _ = cv2.connectedComponentsWithStats((a > .5).astype(np.uint8)); k = 1 + np.argmax(st[1:, 4]); ok = [i for i in range(1, n) if i == k or (varias and st[i, 4] > .08 * st[k, 4])]; m = np.isin(l, ok).astype(np.uint8); c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); f = np.zeros_like(m); cv2.drawContours(f, c, -1, 1, -1); a = np.where(f > 0, np.maximum(a, cv2.erode(f, np.ones((5, 5), np.uint8))), 0); a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), .8)
    x = np.asarray(im, np.float32) / 255; g = cv2.GaussianBlur(x, (0, 0), 1.2); x = np.clip(x + .5 * (x - g), 0, 1); q = x.mean(2, keepdims=True); x = np.clip(q + (x - q) * 1.14, 0, 1); x = np.clip((x - .5) * 1.05 + .52, 0, 1)      # un punto de nitidez y color
    ys, xs = np.where(a > .05); o = Image.fromarray((np.dstack([x, a]) * 255).astype(np.uint8), "RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); r = lado / max(o.size)
    return o.resize((round(o.width * r), round(o.height * r)), Image.LANCZOS)
if __name__ == "__main__": recorta(sys.argv[1], sys.argv[3], *[tuple(map(float, q.split(","))) if q != "-" else None for q in sys.argv[4:6]]).save(sys.argv[2])
