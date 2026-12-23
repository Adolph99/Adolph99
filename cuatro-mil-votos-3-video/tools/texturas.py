"""Texturas de papel y acuarela (public/acuarela.png y public/grano.png)."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as g
r = np.random.default_rng(4000); H, W = 1920, 1080
def ruido(s):
    k = max(1, int(s/3)); a = g(r.standard_normal((H//k+8, W//k+8)), s/k, mode="wrap")
    a = np.array(Image.fromarray(((a-a.min())/np.ptp(a)*65535).astype(np.uint16).astype(np.float32)).resize((W, H), Image.BICUBIC)); return (a-a.mean())/a.std()
m = ruido(70)*.55 + ruido(28)*.6 + ruido(9)*.28
borde = np.abs(ruido(45)); m += np.exp(-(borde/.12)**2)*.35          # cercos de aguada
f = g(r.standard_normal((H, W)), (.6, 2.2)) + g(r.standard_normal((H, W)), (2.2, .6)); f /= f.std()
Image.fromarray(np.clip(128 + m*13 + f*3.2, 0, 255).astype(np.uint8)).save("public/acuarela.png")
n = r.standard_normal((540, 540)); Image.fromarray(np.clip(128 + n*16, 0, 255).astype(np.uint8)).save("public/grano.png")
