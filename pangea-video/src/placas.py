"""Dónde está cada placa en cada momento. Tiempo en millones de años: negativo = pasado, positivo = futuro."""
import os, sys, math, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "datos")); from rotaciones import FRP
PL = "AFR ARA MAD IND AUS ZEA ANT NAM GRN EUR IB SAM NCH SCH TIB SEA IRN".split(); ID = np.array([1., 0, 0, 0])
def v3(lon, lat): a, b = math.radians(lon), math.radians(lat); return np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)])
def eje(v, g): a = math.radians(g) / 2; return np.r_[math.cos(a), np.asarray(v) * math.sin(a)]
def mul(p, q): a, b, c, d = p; e, f, g, h = q; return np.array([a * e - b * f - c * g - d * h, a * f + b * e + c * h - d * g, a * g - b * h + c * e + d * f, a * h + b * g - c * f + d * e])
def inv(q): return q * [1, -1, -1, -1]
def nlerp(a, b, u): b = -b if a @ b < 0 else b; w = math.acos(min(1, a @ b)); q = a * (1 - u) + b * u if w < 1e-4 else (a * math.sin((1 - u) * w) + b * math.sin(u * w)) / math.sin(w); return q / np.linalg.norm(q)
def mat(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
def tabla(k, a):
    L = [[0, 0, 0, 0]] + FRP[k]
    if k == "EUR": L = [r for r in L if r[0] <= 200]      # antes de 200 la tabla cambia de ajuste (Pangea B): se conserva el de 200
    a = min(a, L[-1][0])
    for p, q in zip(L, L[1:]):
        if a <= q[0]: return nlerp(eje(v3(p[2], p[1]), p[3]), eje(v3(q[2], q[1]), q[3]), (a - p[0]) / (q[0] - p[0]))
def pose(c, d, giro):
    """lleva el punto c (lon, lat) al punto d y gira la placa sobre él (grados, antihorario)"""
    p, q = v3(*c), v3(*d); n = np.cross(p, q); s = np.linalg.norm(n); g = eje(n / s, math.degrees(math.atan2(s, p @ q))) if s > 1e-9 else ID; return mul(eje(q, giro), g)
def claves(K, t):
    t = min(max(t, K[0][0]), K[-1][0])
    if len(K) == 1: return K[0][1]
    for p, q in zip(K, K[1:]):
        if t <= q[0]: u = (t - p[0]) / (q[0] - p[0]); return nlerp(p[1], q[1], u)
# bloques que la tabla no trae: posición aproximada respecto a la placa de referencia (en las coordenadas de hoy de esa placa)
CEN = dict(ARA=(46, 23), ZEA=(170, -40), NCH=(118, 39), SCH=(111, 27), TIB=(88, 33), SEA=(108, 8), IRN=(55, 34))
REF = dict(ARA="AFR", ZEA="AUS", NCH="EUR", SCH="EUR", TIB="EUR", SEA="EUR", IRN="EUR")
K_ = dict(      # (edad, centro, giro) en coordenadas de hoy de la placa de referencia; con "abs", sobre el globo de esa época
    ARA=[(-250, (43.2, 20.0), 7), (-30, (43.2, 20.0), 7), (0, None, 0)],
    ZEA=[(-250, (158, -45.5), -18), (-85, (158, -45.5), -18), (-52, (169, -40.5), 0), (0, None, 0)],
    NCH=[(-250, (121, 24), 20, "abs"), (-200, (126, 44), 18, "abs"), (-140, None, 0), (0, None, 0)],
    SCH=[(-250, (114, 3), 0, "abs"), (-200, (128, 29), 12, "abs"), (-140, (111.4, 26.7), 0), (0, None, 0)],
    TIB=[(-250, (92, -14), 0, "abs"), (-200, (98, 14), 0, "abs"), (-115, (88, 31.5), 0), (-50, (88, 32), 0), (0, None, 0)],
    SEA=[(-250, (108, -20), 0, "abs"), (-200, (122, 6), 5, "abs"), (-140, (109.5, 6), -6), (-40, (107.5, 8), -3), (0, None, 0)],
    IRN=[(-250, (72, -10), -20, "abs"), (-200, (76, 17), -10, "abs"), (-110, (55.5, 32.6), 0), (0, None, 0)])
def _k(p, a, d, g, *f):
    if f: return mul(inv(pasado(REF[p], a)), pose(CEN[p], d, g))
    return ID if d is None else pose(CEN[p], d, g)
def pasado(p, t):
    a = -t; base = tabla("ABS", a) if a > 0 else ID; base = nlerp(ID, base, min(1, a / 12))
    if p == "AFR": return base
    if p in FRP: return mul(base, tabla(p, a))
    return mul(pasado(REF[p], t), claves(KR[p], t))
KR = {p: [(k[0], _k(p, *k)) for k in K] for p, K in K_.items()}
from futuro import FUT
def crudo(p, t): return pasado(p, t) if t <= 0 else claves(FUT[p], t)
def pos(p, t):
    """posición suavizada; en el presente la suavidad se cierra para que el mapa de hoy sea exacto"""
    s = min(9., abs(t) / 2.6)
    if s < .02: return crudo(p, t)
    r = np.zeros(4); q0 = crudo(p, t)
    for j in range(-6, 7): x = j / 6 * 2.4; q = crudo(p, min(250, max(-250, t + x * s))); r += math.exp(-x * x / 2) * (q if q @ q0 > 0 else -q)
    return r / np.linalg.norm(r)
def todas(t): return np.array([pos(p, t) for p in PL])
