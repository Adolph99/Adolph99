"""Guion visual: una sola toma sobre la Tierra abierta, entre dos planos del lago de lava. Todo cuelga de las palabras (tiempos.cue)."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from motor import Camara, suave, mez, uni
from tiempos import cue, FIN, P
def geo(la, lo): la, lo = np.radians([la, lo]); return np.array([np.cos(la) * np.sin(lo), np.sin(la), np.cos(la) * np.cos(lo)])
HAW = geo(19.4, -155.4); NN = uni(np.cross(HAW, geo(-18, -67))); W90 = np.cross(NN, HAW)
def E(g): g = np.radians(g); return np.cos(g) * HAW + np.sin(g) * W90
MM, AX = E(20), E(110); N = np.array([0, 1., 0]); DOR, FOSA = 56., 84.3; RN = .546
def sol(t):
    """La luz acompaña a la cámara para que la zona de la que se habla sea de día."""
    a = A; g = -8 + 50 * suave(A['volc'] - 1.5, A['volc'] + .1, t) * (1 - suave(A['abre'] - 1.2, A['abre'] + .8, t)) + 48 * suave(a['prim'] - 2.5, a['prim'], t) + 26 * suave(a['enfria'], a['hunde'], t) - 80 * suave(a['haw'] - .9, a['haw'] + 1.9, t) + 28 * suave(a['fondo'], a['fondo'] + 1.5, t) - 24 * suave(a['giro'], a['rhaw'], t); return uni(E(g) * .66 - NN * .56)
# --- instantes
A = dict(metal=cue('gancho', 'metal') - .35, sube=cue('gancho', fin=True) + .05, volc=cue('pregunta', 'volcanes'), abre=cue('nucleo') - .55, km=cue('nucleo', 'dos'), hierro=cue('nucleo', 'hierro'), liq=cue('nucleo', 'líquido'), solido=cue('nucleo', 'sólido'), manto=cue('manto'), prim=cue('manto', 'primeros'), mar=cue('manto', 'mar'), roca=cue('manto', 'roca'), fluye=cue('manto', 'fluye'),
         fus=cue('fusion'), pierde=cue('fusion', 'pierde'), derr=cue('fusion', 'derrite'), ciclo=cue('ciclo'), enfria=cue('ciclo', 'enfría'), viaja=cue('ciclo', 'viaja'), hunde=cue('ciclo', 'hunde'), vuelve=cue('ciclo', 'vuelve', 1), haw=cue('hawai'), huella=cue('hawai', 'huella'), fondo=cue('hawai', 'fondo'), hundio=cue('hawai', 'hundió'), salir=cue('hawai', 'salir'),
         cuenta=cue('cuenta'), vaciar=cue('cuenta', 'vaciar'), treinta=cue('cuenta', 'años', 0) + .25, doble=cue('cuenta', 'doble'), fcue=cue('cuenta', fin=True), calor=cue('calor'), quedo=cue('calor', 'quedó'), rad=cue('calor', 'rocas'), giro=cue('giro'), otro=cue('giro', 'otro'), rhaw=cue('giro', 'hawái'), rastros=cue('giro', 'rastros'), asi=cue('giro', 'así'), pero2=cue('giro', 'pero', 1), poq=cue('giro', 'poquito'))
T1 = A['sube'] + .95          # del lago al globo, dentro del humo
T2 = A['asi'] - .25           # y de vuelta al lago
# --- cámara: instante, punto mirado, dirección hacia la cámara, distancia, arriba
def D(s, el, lad=0.): return uni(-NN * np.cos(np.radians(el)) + E(s) * np.sin(np.radians(el)) + E(s + 90) * lad)
K = [(T1 - .3, E(0), uni(E(0) - NN * .25), .30, N), (T1 + .95, E(16) * .4, uni(E(34) - NN * .15), 3.0, N), (A['volc'] + .75, E(30) * .02, uni(E(66) + NN * .16), 3.75, N), (A['volc'] + 3.0, E(30) * .02, uni(E(52) + NN * .02), 3.85, N), (A['abre'] + .1, E(20) * .02, uni(E(26) - NN * .40), 4.1, N),
     (A['km'] + 1.1, MM * .16, uni(MM * .55 - NN), 3.4, uni(N + MM * .35)), (A['hierro'] - .2, MM * .20, uni(MM * .50 - NN), 2.7, uni(N + MM * .6)), (A['liq'] + .4, MM * .20, uni(MM * .50 - NN), 1.75, uni(N + MM * .8)), (A['solido'] + 1.3, MM * .10, uni(MM * .62 - NN * .9), 1.15, uni(N + MM * .8)),
     (A['manto'] + .4, MM * .22, uni(MM * .52 - NN), 1.45, uni(N + MM)), (A['prim'] - .3, E(DOR) * .965, D(DOR, 32), .95, E(DOR)), (A['prim'] + 1.6, E(DOR) * .965, D(DOR, 32), .80, E(DOR)),
     (A['mar'] + .5, E(44) * .90, D(44, 12), .55, E(44)), (A['roca'] + .9, E(38) * .86, D(38, 8, .25), .26, E(38)), (A['fluye'] + .5, E(38) * .87, D(38, 8, .15), .34, E(38)),
     (A['pierde'], E(DOR) * .945, D(DOR, 22), .60, E(DOR)), (A['derr'] + 1.4, E(DOR) * .968, D(DOR, 26), .40, E(DOR)), (A['ciclo'] + .8, E(DOR + 1) * .975, D(DOR, 36), .52, E(DOR)),
     (A['enfria'] + .8, E(DOR + 3) * .978, D(DOR + 3, 40), .48, E(DOR + 3)), (A['viaja'] + .5, E(70) * .97, D(70, 38), .66, E(70)), (A['hunde'], E(FOSA + 1) * .955, D(FOSA, 28), .62, E(FOSA)), (A['vuelve'] + .3, E(FOSA + 6) * .87, D(FOSA + 4, 18), .98, E(FOSA + 2)),
     (A['haw'] - .1, E(48) * .90, D(48, 26), 1.35, E(48)), (A['haw'] + 1.9, E(1) * .985, D(1, 38), .60, E(1)), (A['huella'] + .9, E(0) * .975, D(0, 32), .46, E(0)), (A['fondo'] + .7, E(41) * .66, D(41, 12), 3.0, E(41)), (A['salir'] + .2, E(38) * .66, D(38, 12), 2.85, E(38)),
     (A['cuenta'] + 1.8, MM * .52, uni(-NN + MM * .16), 3.35, MM), (A['fcue'] + .1, MM * .52, uni(-NN + MM * .16), 3.2, MM), (A['quedo'] + .4, MM * .40, uni(-NN + MM * .36), 2.6, MM), (A['giro'] + .2, MM * .36, uni(-NN + MM * .32), 2.2, MM),
     (A['otro'] + .3, E(4) * .60, D(4, 7), 1.05, E(6)), (A['rhaw'], E(0) * .955, D(0, 28), .52, E(0)), (A['rastros'] + .9, E(0) * .985, D(0, 34), .32, E(0)), (T2 + .5, E(0) * 1.0, D(0, 42), .12, E(0))]
_t = np.array([k[0] for k in K]); assert (np.diff(_t) > .15).all(), [(round(a, 2), round(b, 2)) for a, b in zip(_t, _t[1:]) if b - a <= .15]
_i = [PchipInterpolator(_t, np.array([k[j] for k in K], float)) for j in (1, 2)] + [PchipInterpolator(_t, np.log([k[3] for k in K])), PchipInterpolator(_t, np.array([k[4] for k in K], float))]
def _cru(t): t = np.clip(t, _t[0], _t[-1]); return [i(t) for i in _i]
_g = np.linspace(-1, 1, 9); _w = np.exp(-_g ** 2 * 3); _w /= _w.sum()
def camara(t):
    v = [_cru(t + g * .42) for g in _g]; q, b, l, u = [sum(w * x[j] for w, x in zip(_w, v)) for j in range(4)]; b, u = uni(b), uni(u); d = np.exp(l); return Camara(q + b * d, q, fov=36, cen=(.465, .435), arriba=u)
def r(a, b, t): return float(suave(a, b, t))
def estado(t):
    a = A; ce = r(a['prim'] - 1.6, a['prim'] + .3, t) * (1 - r(a['fondo'] - .3, a['fondo'] + 1.2, t)); ce = max(ce, r(a['otro'] + .5, a['rhaw'], t))
    o = dict(th=np.radians(104) * r(a['abre'], a['abre'] + 2.0, t), k=2 + 22 * ce - 9 * ce * max(r(a['haw'] - .2, a['haw'] + 1.2, t), 0), ta=t, roca=r(a['mar'] - .2, a['roca'] + .3, t) * (1 - r(a['fus'], a['fus'] + 1., t)), fus=r(a['prim'], a['prim'] + 1., t) * (1 - .8 * r(a['mar'], a['roca'], t) * (1 - r(a['fus'], a['derr'], t))),
             plu=.25 + .75 * r(a['haw'], a['haw'] + 1.2, t), cic=r(a['fluye'], a['fluye'] + 1, t), av=.012 * max(t - a['fluye'], 0), marca=r(a['hunde'] - .4, a['hunde'] + .7, t) * (1 - r(a['calor'], a['calor'] + 1, t)), kn=.85 * (1 - r(a['abre'], a['abre'] + 1.5, t)), amb=1., fil=1.12 * r(a['otro'] + .4, a['rastros'] + .5, t))
    o['vac'] = vacio(t) * (1 - r(a['calor'] - .1, a['calor'] + 1.0, t)); return o
def vacio(t): return float(np.clip((t - A['vaciar'] + .1) / (A['treinta'] - A['vaciar']), 0, 1))
# --- volcanes reales (lat, lon aproximadas del catálogo del Smithsonian)
VOL = np.array([(19.4,-155.3),(19.5,-155.6),(61.3,-152.3),(60.5,-152.7),(59.4,-153.4),(58.2,-155.3),(56.2,-159.4),(55.4,-161.9),(54.8,-164),(53.9,-166.9),(52.8,-170.1),(52.1,-174.2),(51.9,-178.1),(52,179.6),(46.9,-121.8),(46.2,-122.2),(45.4,-121.7),(41.4,-122.2),(19.5,-103.6),(19,-98.6),(19,-97.3),(17.4,-93.2),(14.8,-91.6),(14.5,-90.9),(14.4,-90.6),(13.9,-89.6),(13.4,-88.3),(12.7,-87),(12,-86.2),(11.5,-85.6),(10.5,-84.7),(10.2,-84.2),(4.9,-75.3),(2.3,-76.4),(1.2,-77.4),(-.1,-77.7),(-.7,-78.4),(-1.5,-78.4),(-2,-78.3),(-.4,-91.1),(-.8,-91.2),(-15.8,-71.9),(-16.3,-70.9),(-16.4,-71.4),(-19.2,-68.8),(-23.4,-67.7),(-33.8,-69.9),(-37.9,-71.2),(-38.7,-71.7),(-39.4,-71.9),(-41.1,-72.5),(-45.9,-73),(56.1,160.6),(55.8,160.3),(54,159.4),(52.5,158.2),(48,153),(44,145.5),(36.4,138.5),(35.4,138.7),(32.9,131.1),(31.6,130.7),(24.8,141.3),(18.1,145.8),(-15.4,167.8),(-16.3,168.1),(-19.5,169.4),(-29.3,-177.9),(-38,176.8),(-39.2,175.6),(-20.5,-175.4),(-13.6,-172.5),(16.7,-62.2),(14.8,-61.2),(13.3,-61.2)])
VP = np.array([geo(*v) for v in VOL]); VF = np.random.default_rng(4).random(len(VP))
def volcanes(m, cam, t):
    k = r(A['volc'] - .2, A['volc'] + .4, t) * (1 - r(A['abre'], A['abre'] + .9, t))
    if k < .01: return
    d = uni(cam.pos); on = np.clip((t - A['volc'] + .2 - VF * 1.3) / .35, 0, 1) * k; la = .75 + .35 * np.sin(t * (3 + 4 * VF) + VF * 40)
    m.puntos(cam, VP * 1.004, np.outer(on * la, (9, 2.6, .35)), 4.6, bolas=[(0, 0, 0, .999)]); m.puntos(cam, VP * 1.004, np.outer(on * la, (.8, .16, .02)), 17., bolas=[(0, 0, 0, .999)])
    f = (t * .55 + VF) % 1; L = np.linspace(0, 1, 7); al = .10 * f[:, None] * L[None]; Q = VP[:, None] * (1.003 + al)[..., None]; m.cintas(cam, Q, (on * (1 - f) ** 1.3)[:, None, None] * (1 - L)[None, :, None] ** .7 * np.array([5, 1.3, .16]), 3.2, bolas=[(0, 0, 0, .999)])
# --- viaje del fondo marino: fosa de Izu-Bonin/Perú -> base del manto -> pluma de Hawái (ilustrativo)
def _ruta():
    y = np.linspace(0, .40, 40); x = .20 * (1 - np.exp(-y / .13)) + .10 * y; a = [(np.radians(FOSA) + q, 1 - w) for q, w in zip(x, y)]; s1, r1 = a[-1]
    b = [(s1 * (1 - u) + .015 * u, r1 + (.572 - r1) * np.sin(min(u * 1.7, 1) * np.pi / 2)) for u in np.linspace(0, 1, 60)[1:]]; c = [(.035 * np.sin(q * 17) * suave(1, .8, q), q) for q in np.linspace(.58, .992, 40)]
    S = np.array(a + b + c); P_ = np.array([(np.cos(s) * HAW + np.sin(s) * W90) * q for s, q in S]); G = np.ones(9) / 9; P_ = np.stack([np.convolve(np.pad(P_[:, i], 4, mode='edge'), G, 'valid') for i in range(3)], 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; u = np.linspace(0, l[-1], 240); return np.stack([np.interp(u, l, P_[:, i]) for i in range(3)], 1) - NN * .004
RUTA = _ruta()
def viaje(m, cam, t):
    a = A; k = r(a['fondo'] + .1, a['fondo'] + .5, t) * (1 - r(a['cuenta'] + .1, a['cuenta'] + .9, t))
    if k < .01: return
    f = float(np.interp(t, [a['fondo'] + .1, a['hundio'] - .1, a['salir'] - .5, a['salir'] + .35], [0, .06, .66, 1.])); u = np.linspace(0, 1, 240); v = np.clip((f - u) * 60, 0, 1) * (.30 + .7 * np.exp(-np.maximum(f - u, 0) * 7)); fr = np.array([.35, .95, 1.6]); ca = np.array([2.6, 1.0, .2]); c = fr[None] * (1 - u[:, None]) + ca[None] * u[:, None]
    m.cintas(cam, RUTA[None], (c * v[:, None] * k * 1.5)[None], 6.5); m.cintas(cam, RUTA[None], (c * v[:, None] * k * .16)[None], 24.); i = min(int(f * 239), 239)
    if f < .999: m.puntos(cam, RUTA[i:i+1], (c[i] * k * 5)[None], 9.); m.puntos(cam, RUTA[i:i+1], (c[i] * k * .5)[None], 34.)
# --- lago de lava
def lago(m, t, fase):
    """fase 0: principio; 1: final (llega desde el humo y acaba como empieza)"""
    if fase == 0: s, me = t, 1.02 * r(A['metal'], A['metal'] + 1.5, t); u = r(A['sube'] - .1, T1 + .2, t); hu = u * 1.15
    else: s, me = t - FIN, 0.; u = 1 - r(T2 + .1, T2 + 1.5, t); hu = u * 1.15
    z = s * .10; h = .62 + 1.9 * u ** 1.5; cam = Camara((.12 * np.sin(s * .25), h, 0 - z), (0, .10 + h * .22, -4.2 - z), fov=52, cen=(.5, .50)); k = (1 - me * .8) * (1 - min(u * 1.6, 1)); co = m.previa('costra', cam, m.W, int(m.H * 1.4), ta=s + 40.) ; pu = (.72 + .28 * np.sin(s * 1.7 + np.arange(3) * 2)) * k
    m.fondo('lava', cam, cos_=co, ta=s + 40., metal=me, humo=hu, cae=0., fue=(FU - np.array([0, 0, z])).T, fuk=pu); chispas(m, cam, s, k, z); zf = 1.9 + 1.6 * u; pavesas(m, cam, s, k, zf); m.foco = (zf, 4.0 * (1 - .5 * me))
    return dict(expo=1.10, gan=.18, vin=.6, sat=1.04)
_R = np.random.default_rng(8); NC = 900; CH = dict(f=_R.random(NC), v=np.c_[_R.normal(0, .34, NC), _R.uniform(1.0, 2.5, NC), _R.normal(0, .28, NC)], o=_R.integers(0, 3, NC), r=_R.uniform(.6, 1.6, NC), p=_R.uniform(1.5, 2.6, NC)); FU = np.array([[-1.0, 0, -5.2], [1.35, 0, -6.6], [.15, 0, -8.6]])
def chispas(m, cam, s, k, z):
    """Fuentes de lava: gotas balísticas con estela corta."""
    p = (s / CH['p'] + CH['f']) % 1; T = p * CH['p'] * .62; q = np.stack([np.maximum(T - d, 0) for d in np.linspace(0, .055, 5)], 1); pu = .72 + .28 * np.sin(s * 1.7 + CH['o'] * 2)
    X = FU[CH['o']][:, None] + np.array([0, 0, -z]) + CH['v'][:, None] * q[..., None] * pu[:, None, None]; X[..., 1] -= 1.55 * q ** 2 * 1.6; v = (X[:, 0, 1] > 0) * k * np.clip(1.25 - T * .75, .1, 1); X[..., 1] = np.maximum(X[..., 1], 0)
    m.cintas(cam, X, v[:, None, None] * np.array([4.6, 1.1, .10]) * np.linspace(1, .15, 5)[None, :, None], CH['r'][:, None] * .020, pers=1.)
_Q = np.random.default_rng(21); NP = 130; PV = dict(x=_Q.uniform(-1, 1, NP), d=_Q.uniform(.45, 5.5, NP) , f=_Q.random(NP), p=_Q.uniform(4.5, 9., NP), a=_Q.random((NP, 3)) * 6.28, r=_Q.uniform(.5, 1.3, NP))
def pavesas(m, cam, s, k, zf):
    """Pavesas que suben con el aire caliente: las cercanas salen desenfocadas, en discos."""
    if k < .01: return
    p = (s / PV['p'] + PV['f']) % 1; w = np.sin(s * .9 + PV['a'][:, 0]) * .10 + np.sin(s * 2.1 + PV['a'][:, 1]) * .04; h = p * 1.9 * (.45 + PV['d'] * .28)
    X = np.stack([cam.pos[0] + PV['x'] * PV['d'] * .62 + w, h, cam.pos[2] - PV['d']], 1); vi = np.minimum(p / .12, 1) * np.clip((1 - p) / .35, 0, 1) * (.55 + .45 * np.sin(s * (5 + 4 * PV['f']) + PV['a'][:, 2]))
    bokeh(m, cam, X, (vi * k)[:, None] * np.array([7., 1.9, .22]), PV['r'] * 1.7 / np.sqrt(PV['d']), zf, 5.)
def bokeh(m, cam, X, col, rad, zf, ap, bolas=()):
    """Puntos con su propio desenfoque: la misma luz repartida en un disco mayor."""
    z = np.maximum((X - cam.pos) @ cam.f, 1e-3); q = np.minimum(np.maximum(abs(z - zf) / z - .10, 0) * ap, 15.); R = np.sqrt(rad ** 2 + q ** 2); m.puntos(cam, X, col * ((rad / R) ** 1.5)[:, None], R, bolas)
NM = 320; _M = np.random.default_rng(33); MO = dict(f=_M.random(NM), p=_M.uniform(4., 8., NM), an=_M.uniform(.05, .95, NM), z=_M.normal(0, .42, NM), a=_M.random((NM, 2)) * 6.28, r=_M.uniform(.6, 1.6, NM))
RIM = 520; RB = dict(s=_M.random(RIM) * 6.28, l=_M.integers(0, 2, RIM), v=_M.normal(0, 1, (RIM, 3)), r=_M.uniform(.5, 1.7, RIM), d=_M.random(RIM))
NG = 150; GO = dict(f=_M.random(NG), p=_M.uniform(1.3, 2.2, NG), v=_M.normal(0, .30, (NG, 2)), u=_M.uniform(.5, 1.15, NG), r=_M.uniform(.6, 1.4, NG))
def particulas(m, cam, t, o):
    """Motas al rojo que suben del núcleo por el hueco, polvo de roca al abrirse la Tierra y gotas de lava en los volcanes."""
    a = A; th = o['th']; zf, ap = m.foco; Y = -NN
    if th > .5:
        k = r(a['abre'] + 1., a['abre'] + 2.4, t) * (1 - .75 * r(a['manto'], a['prim'], t) * (1 - r(a['fondo'], a['salir'], t))); p = (t / MO['p'] + MO['f']) % 1; f = MO['an'] * th + .05 * np.sin(t * .5 + MO['a'][:, 0]); q = RN * .96 + p * .52; la = MO['z'] + .06 * np.sin(t * .4 + MO['a'][:, 1])
        X = ((np.cos(f)[:, None] * MM + np.sin(f)[:, None] * Y) * np.cos(la)[:, None] + np.sin(la)[:, None] * AX) * q[:, None]; vi = np.minimum(p / .1, 1) * (1 - p) ** 1.2 * (.6 + .4 * np.sin(t * 3 + MO['a'][:, 0] * 5)); bokeh(m, cam, X, (vi * k)[:, None] * np.array([8., 2.1, .24]), MO['r'] * 2.0 * min(1.6, 2.2 / cam.dist), zf, max(ap, 3.), [(0, 0, 0, RN * .352)])
    k = r(a['abre'], a['abre'] + .25, t) * (1 - r(a['abre'] + 1.6, a['abre'] + 3.4, t))
    if k > .01:
        d = t - a['abre']; f = np.where(RB['l'] == 0, 0, th); s_ = RB['s'] / 2 - np.pi / 2; b = (np.cos(f)[:, None] * MM + np.sin(f)[:, None] * Y) * np.cos(s_)[:, None] + np.sin(s_)[:, None] * AX; q = 1 - .05 * RB['d'] ** 2
        X = b * q[:, None] + (b * .05 + RB['v'] * .028) * (1 - np.exp(-d * (1.1 + RB['d'])))[:, None]; bokeh(m, cam, X, k * (.35 + .65 * RB['d'])[:, None] * np.array([.85, .70, .55]) * .8, RB['r'] * 1.5, zf, 3.)
    for g, on, es in ((0., r(a['haw'] + .4, a['haw'] + 1.4, t) * (1 - r(a['fondo'], a['fondo'] + 1., t)) + r(a['otro'] + .8, a['rhaw'], t), .030), (89.4, r(a['hunde'] - .3, a['hunde'] + .4, t) * (1 - r(a['haw'], a['haw'] + .8, t)), .034)):
        if on < .01: continue
        b, e1 = E(g), E(g + 90); T = ((t / GO['p'] + GO['f']) % 1) * GO['p']; L = np.maximum(T[:, None] - np.linspace(0, .10, 5)[None], 0); H = 1 + 4.2 * o['k'] / 6371 if g else 1.0018
        X = b * H + es * ((GO['u'][:, None] * L * 1.25 - .80 * L ** 2)[..., None] * b + (GO['v'][:, :1] * L)[..., None] * e1 - (abs(GO['v'][:, 1:]) * L * .5)[..., None] * NN); vi = ((X[:, 0] @ b) > H - es * .02) * np.clip(1.3 - T * .8, 0, 1)
        m.cintas(cam, X, (vi * on)[:, None, None] * np.array([5., 1.35, .14]) * np.linspace(1, .1, 5)[None, :, None], GO['r'][:, None] * es * .022, pers=1.)
CIELO = np.eye(3)
def globo(m, t):
    cam = camara(t); o = estado(t); m.fondo('cielo', cam, via='via', kv=.32, ke=.8, tinte=(.004, .006, .010), M=CIELO); m.fondo('tierra', cam, suma=True, col='tierra', alt='altura', nub='nubes', mm=MM, nn=NN, ax=AX, sol=sol(t), desnuda=0., **o); volcanes(m, cam, t); viaje(m, cam, t); m._cam = cam; m.foco = (cam.dist, 17. * min(1., .5 / cam.dist) * (1 - r(.9, 2.2, cam.dist))); particulas(m, cam, t, o)
    return dict(expo=1.12, gan=.13, vin=.42, sat=1.05)
def proy(cam, p):
    d = np.asarray(p, float) - cam.pos; z = d @ cam.f; x = d @ cam.r / (z * cam.t) + cam.des[0]; y = d @ cam.u / (z * cam.t * 16 / 9) + cam.des[1]; return (x + 1) * 540, (1 - y) * 960, z
