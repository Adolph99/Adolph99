# Ruta del canal por el agua de la foto de satélite: camino de mínimo coste por la máscara de agua, alejado de las orillas.
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.graph import route_through_array
m = np.asarray(Image.open(sys.argv[1] + '/canal_n.webp').convert('RGB'))[..., 2] / 255.; H, W = m.shape
g = np.asarray(Image.open(sys.argv[1] + '/miraflores_n.webp').convert('RGB'))[..., 2] / 255.
d = nd.distance_transform_edt(m > .5); c = np.where(m > .5, 1 + 5 / (1 + np.minimum(d, 9)), 60.)
px = lambda la, lo: (int((9.5 - la) / .7 * H), int((lo + 80.2) / .8 * W))
P = [(9.44, -79.93), (9.312, -79.9184), (9.300, -79.9203), (9.288, -79.9217), (9.277, -79.9229), (9.262, -79.9258), (9.0175, -79.6128), (8.9965, -79.5915), (8.86, -79.51)]; R = []
for a, b in zip(P, P[1:]): R += route_through_array(c, px(*a), px(*b), fully_connected=True, geometric=True)[0]
R = np.array(R, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(R, axis=0).T))]; q = np.linspace(0, s[-1], 400); R = np.stack([np.interp(q, s, R[:, i]) for i in (0, 1)], 1)
S = nd.gaussian_filter1d(R, 2, axis=0, mode='nearest'); S = np.vstack([S[::6], S[-1:]])
la, lo = 9.5 - (S[:, 0] + .5) / H * .7, -80.2 + (S[:, 1] + .5) / W * .8
print('fuera del agua:', [(round(a, 3), round(o, 3)) for a, o, (y, x) in zip(la, lo, S) if m[int(y), int(x)] < .5], file=sys.stderr)
print('[' + ', '.join(f'[{a:.4f}, {o:.4f}]' for a, o in zip(la, lo)) + ']')
