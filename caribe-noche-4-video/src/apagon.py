"""Apagón de un país: sus luces parpadean (el «pestañazo») y se apagan; los vecinos siguen encendidos. Después vuelven por zonas.
brillo(u): 0..1 según los segundos desde el primer parpadeo; el sonido usa la misma curva."""
from motor import *
CLAVES = [(0, 1), (.05, .06), (.13, .06), (.18, 1.12), (.42, 1.0), (.47, .10), (.53, .10), (.58, .85), (.74, .80), (.78, .03), (.98, .03), (1.03, .62), (1.32, .52), (1.62, 0)]; FIN = CLAVES[-1][0]
def brillo(u): return float(np.interp(u, [k[0] for k in CLAVES], [k[1] for k in CLAVES])) * (1 + (.10 * math.sin(u * 71) if 1.03 < u < 1.5 else 0))
@functools.lru_cache(None)
def _ruido(): return cv2.GaussianBlur(np.random.default_rng(12).random((64, 64)).astype(np.float32), (0, 0), 1.2)
def mascara(v, c, margen=.16, niv=0):
    k = 2; z = np.zeros((H // k, W // k), np.uint8); g = margen * v.px_grado() / k
    cv2.fillPoly(z, [np.round(v.px(q) / k * 16).astype(np.int32) for q in pais(c, niv, False)], 255, cv2.LINE_AA, 4); r = max(1, int(g)); z = cv2.dilate(z, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))); return cv2.resize(G(z.astype(np.float32) / 255, g * .45), (W, H), interpolation=cv2.INTER_LINEAR)
def campo(v, esc=2.2):
    """ruido suave fijo al terreno, 0..1: cada zona se apaga y vuelve a su propio ritmo"""
    n = _ruido(); q = (n - n.min()) / np.ptp(n); yy, xx = np.mgrid[:H // 4, :W // 4].astype(np.float32) * 4; P = np.stack([xx, yy, np.ones_like(xx)], -1) @ v.Mi.T.astype(np.float32); X = P[..., 0] / P[..., 2] * 360 * esc % 63; Y = P[..., 1] / P[..., 2] * 360 * esc % 63
    return cv2.resize(cv2.remap(q, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR), (W, H), interpolation=cv2.INTER_LINEAR)
def aplica(f, q): f.luz = q if f.luz is None else f.luz * q
def apagon(f, c, t, t0, vuelve=None, dura=2.6):
    if t < t0: return
    m = mascara(f.v, c); r = campo(f.v); u = t - t0
    b = brillo(u) if u < 1.03 else np.clip(brillo(1.03) * (1 - (u - 1.12 - .30 * r) / .16), 0, brillo(u) + .5) if u < FIN + .2 else 0.
    if vuelve is not None and t > vuelve: x = np.clip((t - vuelve - r * dura) / .35, 0, 1); b = x * (1 + .35 * np.sin(x * 9) * (1 - x))
    aplica(f, 1 - m * (1 - b)); f.fondo = .10      # también baja el resplandor pintado en el terreno
