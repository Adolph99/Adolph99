"""Las escenas. Todo en segundos; T() marca cuándo empieza cada una. El Sol siempre queda a la izquierda (-x) salvo cuando se viaja hacia él."""
import numpy as np
from motor import Camara, suave, mez, uni
from fisica import Viento, lineas, Rayos, cola, obst
ORO = np.array([1., .58, .20]); PLATA = np.array([1., .90, .74]); AZUL = np.array([.20, .55, 1.]); CIAN = np.array([.35, .85, 1.]); VIO = np.array([.62, .52, 1.])
SOL = uni((-1, .22, .42)); LUZ = np.array([1., .95, .88]) * 3.6; AIRE = np.array([.17, .42, 1.])
def ry(a): a = np.radians(a); return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
def rz(a): a = np.radians(a); return np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
def rx(a): a = np.radians(a); return np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]])
def orbita(D, az, el, c=(0, 0, 0)): a, e = np.radians(az), np.radians(el); return np.asarray(c, float) + D * np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
def ex(a, b, k): return float(np.exp(np.log(a) * (1 - k) + np.log(b) * k))
_v = {}
def viento(n, r, x0, x1, sem=1, rmin=0.):
    k = (n, r, x0, x1, sem, rmin)
    if k not in _v: _v[k] = Viento(*k[:4], sem, rmin)
    return _v[k]
def cielo(m, c, kv=.55, ke=.5, tinte=(.0018, .0030, .0075)): m._c, m._b = c, []; m.fondo('cielo', c, via='via', kv=kv * .5, ke=ke, tinte=tinte, M=ry(70) @ rx(35))
def tierra(m, c, lon=-60, incl=12, t=0., cen=(0, 0, 0), R=1., sol=SOL, luz=LUZ, Ha=.011, Ka=1.15, kn=1.6, kb=.30, seco=0., relleno=(.010, .016, .032), corte=0, esp=0., luP=(0, 0, 0), luC=(0, 0, 0), lat=0.):
    M = ry(lon) @ rx(-lat) @ rz(incl); m._b.append((cen, R)); m.fondo('planeta', c, suma=True, col='tierra', rel='relieve', noc='noche', nub='nubes', cen=cen, R=R, sol=sol, luz=luz, relleno=relleno, atm=AIRE, Ha=Ha, Ka=Ka, kn=kn, kb=kb, seco=seco, ta=t, tipo=0, corte=corte, esp=esp, M=M, luP=luP, luC=luC); return M
def astro(m, c, tipo, lon=0, incl=0, t=0., cen=(0, 0, 0), R=1., sol=SOL, luz=LUZ, kb=.5, atm=(1, .6, .3), Ka=0., Ha=.01, relleno=(.012, .014, .022), luP=(0, 0, 0), luC=(0, 0, 0), agua=0.):
    n = {1: 'marte', 2: 'luna', 3: 'venus'}[tipo]; m.fondo('planeta', c, suma=True, col=n, rel=n + '_h', noc='noche', nub='nubes', cen=cen, R=R, sol=sol, luz=luz, relleno=relleno, atm=atm, Ha=Ha, Ka=Ka, kn=0., kb=kb, seco=agua, ta=t, tipo=tipo, corte=0, esp=0., M=ry(lon) @ rz(incl), luP=luP, luC=luC)
def soplo(m, c, t, d, n=2600, rmax=11, x0=-17, x1=14, vel=9., largo=1.1, k=1., an=1.5, bolas=((0, 0, 0, 1),), sem=1, e0=None, esc=1., cen=(0, 0, 0), choque=True):
    """Viento solar que rodea el obstáculo: dorado al llegar, blanco azulado tras el choque."""
    P, eta, f, X = viento(n, rmax, x0, x1, sem).tiras(t, vel, largo, d, e0=e0); q = _v[(n, rmax, x0, x1, sem, 0.)]; g = (suave(0, .12, f) * suave(1, .85, f) * suave(rmax, rmax * .6, q.r0))[:, None] * (.18 + 1.5 * q.b[:, None]) * cola(9)[None]
    z = suave(1.42, 1.22, eta) if choque else 0 * eta; co = ORO * (1 - z)[..., None] + np.array([.62, .82, 1.]) * z[..., None]; g = g * (1 + 1.6 * z * np.exp(-np.maximum(X, 0) * .22)); m.cintas(c, np.asarray(cen) + P * esc, co * (g * k)[..., None], an, bolas)
def choques(m, c, t, R=1., cen=(0, 0, 0), n=90, k=1., sem=2, col=(1., .72, .38)):
    """Donde no hay escudo: el viento pega en la cara de día y salta."""
    r = np.random.default_rng(sem); u = r.random(n); v = r.random(n) ** .6; ph = r.random(n) * 2 * np.pi; th = v * 1.05; N = np.stack([-np.cos(th), np.sin(th) * np.sin(ph), np.sin(th) * np.cos(ph)], 1); a = (u + t * (1.2 + r.random(n))) % 1; b = r.random(n) ** 2
    m.puntos(c, cen + N * (1.012 * R), np.asarray(col) * ((2.4 * b + .3) * np.exp(-a * 5) * k)[:, None] * np.cos(th)[:, None], 5 + 9 * b * (1 + a), [(*cen, R * .999)])
    T = N * .55 + r.normal(size=(n, 3)) * .5 + [.35, 0, 0]; s = np.linspace(0, 1, 5)[None, :, None]; L = cen + R * (N[:, None] * 1.01 + T[:, None] * (np.maximum(a[:, None, None] * .55 - s * .10, 0)) + np.array([1.2, 0, 0]) * (np.maximum(a[:, None, None] - s * .15, 0)) ** 2 * .6)
    m.cintas(c, L, np.asarray(col) * ((.9 * b + .1) * (1 - a) ** 2 * k)[:, None, None] * cola(5)[None, :, None], 1.3, [(*cen, R * .999)])
def fuga(m, c, t, col, n=420, R=1., cen=(0, 0, 0), k=1., sem=5, largo=7.):
    """Aire que se escapa por detrás, arrancado por el viento."""
    r = np.random.default_rng(sem); ph = r.random(n) * 2 * np.pi; ra = .72 + .36 * r.random(n) ** .7; a = (r.random(n) + t * (.20 + .22 * r.random(n))) % 1; m_ = 12; s = np.maximum(a[:, None] - np.linspace(0, .16, m_)[None], 0); x = -.25 + s * largo; ro = ra[:, None] * (1.03 + .10 * s + .05 * np.sin(s * 9 + ph[:, None] * 3)) + .02
    L = np.stack([x, ro * np.sin(ph)[:, None], ro * np.cos(ph)[:, None]], -1) * R + cen; g = (suave(0, .06, a) * (1 - a) ** 1.3 * (.12 + 1.0 * r.random(n) ** 3))[:, None] * cola(m_)[None]; m.cintas(c, L, np.asarray(col) * (g * k)[..., None], 1.6, [(*cen, R * .995)])
def campo(m, c, t, d=3., k=1., an=1.3, incl=0., nl=16, vis=1., bolas=((0, 0, 0, 1),), cen=(0, 0, 0), esc=1., lats=(60, 65, 69, 72.5, 76, 80), puls=1.):
    L = lineas(d, nl, lats); n, M, _ = L.shape; s = np.linspace(0, 1, M)[None]; h = (np.arange(n) * .618) % 1; pu = np.exp(-(((s - t * .32 - h[:, None] + 5) % 1 - .5) * 11) ** 2) * puls
    r = np.linalg.norm(L, axis=-1); g = (.20 + 1.7 * pu) * np.exp(-np.maximum(r - 2, 0) * .10) * suave(0, .05, s) * suave(1.0, .90, s) * suave(vis + .08, vis - .02, s); col = AZUL * .8 * (1 - pu[..., None]) + CIAN * pu[..., None]
    m.cintas(c, np.asarray(cen) + (L @ rz(incl)) * esc, col * (g * k)[..., None], an, bolas)
    if d == 3. and nl >= 16: granos(m, c, t, d, .8 * k * suave(.8, 1, vis), incl, cen, esc, bolas)
def escudo(m, c, t, d=3., kp=1., kc=.4, ks=.10, gol=(), cen=(0, 0, 0), esc=1., anc=.036, Rp=1., colP=(.16, .50, 1.), colC=(.55, .62, .85), lej=0.):
    g = list(gol)[:4] + [(0, 0, 0, 0)] * (4 - len(gol)); m.fondo('escudo', c, medio=True, cen=cen, d=d, e0=obst(d), t=t, kp=kp * .55, kc=kc * .16, ks=ks * .5, Rp=Rp, esc=esc, anc=anc, lej=lej, colP=colP, colC=colC, gol=g)
    if d > 1.24: chispas(m, c, t, d, .55 * kp, cen, esc)
def golpes(t, d=3., n=4, sem=9):
    """Sacudidas que recorren el escudo cuando el viento aprieta."""
    r = np.random.default_rng(sem); P = []; e0 = obst(d)
    for i in range(n): xi = .2 + 1.1 * r.random(); ph = r.random() * 6.28; ro = xi * e0; P.append(((xi**2 - e0**2) / 2 - d + e0*e0/2, ro * np.sin(ph), ro * np.cos(ph), .001 + (t * .55 + i / n) % 1 * 1.6))
    return P

def toma(t, D, L, cen=(.465, .40)):
    """Ángulos encadenados al ritmo: L = [(inicio, (az0, az1), (el0, el1), (dist0, dist1), mira, abertura, giro[, centro de giro])]. Cada uno entra de latigazo y sigue flotando."""
    i = max(j for j, q in enumerate(L) if q[0] <= t + 1e-6); a, az, el, d, mi, fov, gi = L[i][:7]; org = L[i][7] if len(L[i]) > 7 else mi; b = L[i + 1][0] if i + 1 < len(L) else D; u = t - a; q = min(u / (b - a), 1); e = .55 * (1 - np.exp(-u * 13)) + .45 * q; e /= .55 * (1 - np.exp(-(b - a) * 13)) + .45
    return Camara(orbita(mez(*d, e) * (1 + .10 * np.exp(-u * 15)), mez(*az, e), mez(*el, e), org), mi, fov + 5 * np.exp(-u * 11), gi * (1 + .6 * np.exp(-u * 10)), cen=cen)
def polvo(m, c, t, k=1.):
    """Polvo y chispas en todo el cuadro, con profundidad: las cercanas grandes y desenfocadas. Cajas de tamaño 4^j que se relevan, así vale a cualquier escala."""
    x = np.log(max(c.dist, 1e-3) * 1.5) / np.log(4.); B = [(*b[0], b[1]) for b in m._b][:3]
    for j in range(int(np.floor(x)) - 2, int(np.floor(x)) + 2):
        w = float(np.clip(1.5 - abs(x - .5 - j), 0, 1)); La = 4. ** j; n = 4200
        if w < .02: continue
        r = np.random.default_rng(200 + j % 9); p = r.random((n, 3)); v = np.array([.085, .008, .004]) * (.5 + r.random((n, 1))); b = r.random(n) ** 3.5; tono = r.random(n)[:, None]; q = c.pos + c.f * La * .42
        P = ((p + v * t) * La - q) % La - La / 2 + np.sin(t * 1.3 + p * 40) * La * .004; ed = np.abs(P).max(1) / (La / 2); P = P + q; u = ((P - c.pos) @ c.f) / La; rb = np.clip(2.1 / (np.maximum(u, 0) + .045), 2.6, 34) * (.7 + .6 * p[:, 1])
        g = suave(.015, .07, u) * suave(1, .72, ed) * (.20 + 6.5 * b) * (2.6 / rb) ** .95 * (.75 + .25 * np.sin(t * 5 + p[:, 0] * 90)) * w * k; ve = (u > .015) & (g > .012); m.puntos(c, P[ve], ((np.array([1., .62, .24]) * (tono > .42) + np.array([.26, .62, 1.]) * (tono <= .42)) * g[:, None])[ve], rb[ve], B)
def granos(m, c, t, d, k, incl, cen, esc, bolas, n=1500):
    """Partículas que corren por las líneas del campo hacia los polos."""
    L = lineas(d, 16); r = np.random.default_rng(14); i = r.integers(0, len(L), n); M_ = L.shape[1] - 1; u = (1 - (r.random(n) + t * (.13 + .10 * r.random(n))) % 1) * M_; o = np.maximum(u[:, None] + np.linspace(0, .9, 4)[None], 0); o = np.minimum(o, M_ - 1e-3); q0 = o.astype(int); f = (o - q0)[..., None]; P = L[i[:, None], q0] * (1 - f) + L[i[:, None], q0 + 1] * f; R = np.linalg.norm(P[:, 0], axis=1)
    m.cintas(c, np.asarray(cen) + (P @ rz(incl)) * esc, np.array([.78, .95, 1.]) * ((.25 + 2.6 * r.random(n) ** 3) * np.exp(-np.maximum(R - 3, 0) * .06) * suave(M_, M_ * .9, u) * k)[:, None, None] * cola(4)[None, :, None], 2.4, bolas)
def chispas(m, c, t, d, k, cen, esc, n=1300):
    """Viento que resbala por la pared del escudo, encendido."""
    r = np.random.default_rng(15); e0 = obst(d); ph = r.random(n) * 6.2832; b = r.random(n) ** 3; a = (r.random(n) + t * (.30 + .22 * r.random(n))) % 1; s = np.maximum(a[:, None] - np.linspace(0, .022, 6)[None], 0); xi = .08 + 5.6 * s ** 1.25; eta = e0 * (1.015 + .16 * r.random(n) ** 2)[:, None]; ro = xi * eta; X = (xi ** 2 - eta ** 2) / 2 - d + e0 * e0 / 2
    m.cintas(c, np.asarray(cen) + np.stack([X, ro * np.sin(ph)[:, None], ro * np.cos(ph)[:, None]], -1) * esc, np.array([.72, .88, 1.]) * ((.12 + 2.4 * b) * suave(0, .04, a) * (1 - a) ** 1.2 * k)[:, None, None] * cola(6)[None, :, None], (1.3 + 1.2 * b)[:, None], [(*np.asarray(cen, float), esc)])
# ---------------------------------------------------------------- 1. el Sol
def e_sol(m, t, D):
    k = suave(0, 1, t / 2.75) ** .9; dist = ex(46, 2.15, k) * (1 + .03 * max(t - 2.75, 0)); q = suave(.45, 1., t / 2.75); c = Camara((0.62 * q * 1.5, .05 * q, dist), (.98 * q, .06 * q, 0), 40, giro=-5 * q); cielo(m, c, .8, .8); br = 2.3
    m.fondo('sol', c, suma=True, cen=(0, 0, 0), R=1., t=t * .9, br=br * (1.25 - .45 * k), cor=1.0 - .25 * k, det=30.)
    r = np.random.default_rng(1); n = 700; di = r.normal(size=(n, 3)); di[:, 2] = np.abs(di[:, 2]) * .7; di /= np.linalg.norm(di, axis=1)[:, None]; a = (r.random(n) + t * (.10 + .07 * r.random(n))) % 1; b = r.random(n) ** 2.5; s = np.maximum(a[:, None] - np.linspace(0, .030, 6)[None], 0); ro = 1.02 + 34 * s ** 1.5; g = suave(0, .05, a) * (1 - a) * (.10 + 1.5 * b)
    m.cintas(c, di[:, None] * ro[..., None], ORO * (g[:, None] * cola(6)[None])[..., None] * 1.1, 1.4, [(0, 0, 0, 1)])
    # arcos magnéticos en el borde
    if q > .02:
        L, G = [], []; r = np.random.default_rng(6); zl = 1 / 2.6
        for th, de, al, nn in ((44, 6.5, .17, 26), (4, 4.2, .13, 24), (-33, 7.5, .22, 30), (63, 3.5, .08, 14)):
            for i in range(nn):
                e = r.normal(size=5); s = np.linspace(0, 1, 26); dd = de * (.45 + .75 * r.random()); A = np.radians(th + e[0] * 1.2 + dd * (s * 2 - 1)); h = al * (dd / de) * (.6 + .5 * r.random()) * np.sin(np.pi * s) ** .75; u = np.stack([np.cos(A), np.sin(A), np.full_like(A, zl + e[1] * .025) + (s - .5) * e[2] * .09], 1); u /= np.linalg.norm(u, axis=1)[:, None]
                L.append(u * (.998 + h)[:, None]); f = (s - t * (.35 + .3 * r.random()) - r.random()) % 1; G.append((.35 + 1.9 * np.exp(-((f - .5) * 5) ** 2)) * (.3 + r.random() ** 2) * (1.15 - .75 * np.sin(np.pi * s)))
        m.cintas(c, L, np.array([1., .43, .10]) * (np.array(G) * q * 2.1)[..., None], 2.6, [(0, 0, 0, .985)])
    tg = []
    if t > 2.9:
        u = t - 2.9; r = np.random.default_rng(21); n = 2600; o = np.array([.925, .06, .375]); a = r.normal(size=n) * .20 + .03; bb = r.normal(size=n) * .20; di = np.stack([np.cos(a) * np.cos(bb), np.sin(a), np.sin(bb) * .8 + .15], 1); v = (.55 + 1.9 * r.random(n) ** 1.5); s0 = r.random(n) * .16; e = np.maximum(u - s0, 0); X = np.maximum(e[:, None] * v[:, None] - np.linspace(0, .16, 6)[None] * v[:, None] * np.minimum(e[:, None] * 5, 1), 0)
        b = r.random(n) ** 3; m.cintas(c, o + di[:, None] * X[..., None], (ORO * .6 + PLATA * .5) * (((.15 + 2.4 * b) * (e > 0) * np.exp(-u * 1.2))[:, None] * cola(6)[None])[..., None], 1.5 + 1.3 * b[:, None], [(0, 0, 0, .985)])
        w = np.linspace(-.62, .62, 40); L = np.stack([o + (.10 + 1.55 * u) * (1 - .02 * i) * np.stack([np.cos(w), np.sin(w + .03), .15 + 0 * w + .02 * i], -1) for i in range(7)]); m.cintas(c, L, np.array([1., .74, .42]) * (np.cos(w * 2.4) ** 2 * 1.5 * np.exp(-u * 3.4))[None, :, None] * np.linspace(1, .2, 7)[:, None, None], 3.2)
        m.puntos(c, [o + [.01, 0, .02]], np.array([[1., .80, .50]]) * 16 * np.exp(-u * 4.5), 46 + 120 * u); pe = np.array([1.33, -.16, .30]); m.fondo('planeta', c, suma=True, col='tierra', rel='relieve', noc='noche', nub='nubes', cen=pe, R=.0092, sol=uni((-1, .2, .3)), luz=LUZ, relleno=(.02, .03, .05), atm=AIRE, Ha=.0001, Ka=1.1, kn=0., kb=.1, seco=0., ta=0., tipo=0, corte=0, esp=0., M=ry(-60), luP=(0, 0, 0), luC=(0, 0, 0))
        m.puntos(c, [pe], np.array([[.25, .55, 1.]]) * .7, 11); x, y = pant(c, pe); tg = [('Tierra, a escala', x * 1080 - 20, (1 - y) * 1920 - 30, 38, suave(0, .12, u))]
    es = float(np.exp(-(t - 2.9) * 5)) if t > 2.9 else 0.; return dict(expo=.95 * (1 + .5 * es), gan=.24 + .12 * es, kana=.35 + 1.6 * es, kdest=1. * (1 - q * .6), dest=pant(c, (0, 0, 0)), vin=.35, _tag=tg)
def pant(c, p, asp=16/9): d = np.asarray(p, float) - c.pos; z = max(d @ c.f, 1e-3); return ((d @ c.r / (z * c.t) + c.des[0]) * .5 + .5, (d @ c.u / (z * c.t) / asp + c.des[1]) * .5 + .5)
# ---------------------------------------------------------------- 2. viento solar y Venus/Marte sin escudo
def e_viento(m, t, D):
    a = suave(0, D, t); c = Camara((-1.5 + a, .5, 9), (-1.5 + a, 0, 0), 46, giro=-3); cielo(m, c, .5, .35)
    xv = 9.5 - 9.5 * suave(D * .45, D * 1.02, t) ** 1.; r = np.random.default_rng(7); n = 2300; z = r.random(n) ** .8 * 14 - 7.5; an = 9 - z; y = (r.random(n) - .5) * an * 1.7; w = an * 1.1; f = (r.random(n) + t * (1.25 + .5 * r.random(n))) % 1; x = -w + 2 * w * f + c.pos[0]; b = r.random(n) ** 3; la = (.7 + 1.6 * r.random(n)) * (1 + .5 * b); s = np.linspace(0, 1, 5)
    L = np.stack([x[:, None] - la[:, None] * s, np.repeat((y + np.sin(x * .3 + y) * .1)[:, None], 5, 1), np.repeat(z[:, None], 5, 1)], -1); co = ORO * (1 - b)[:, None] + PLATA * b[:, None]
    B = [(xv, 0, 0, 1.)]; m.cintas(c, L, co[:, None] * ((.10 + 1.7 * b) * suave(0, .1, t))[:, None, None] * cola(5)[None, :, None], 1.5 + 1.6 * b[:, None], B)
    if xv < 8: astro(m, c, 3, t=t * 6, cen=(xv, 0, 0), kb=1., luz=LUZ * .62, atm=(1., .74, .40), Ka=.7, Ha=.016); choques(m, c, t, cen=np.array([xv, 0, 0]), k=suave(4, 1, xv) * 1.4)
    return dict(expo=1.05, gan=.20, kana=.25, ca=.0022 * (1 - a) + .001)
def e_venus(m, t, D):
    a = t / D; c = Camara(orbita(8.6 - 1.3 * suave(0, 1, a), 0 - 10 * a, 5 + 3 * a), (0, 0, 0), 40); cielo(m, c, .6, .5)
    astro(m, c, 3, lon=20, t=t * 6 + 12, kb=1., luz=LUZ * .62, atm=(1., .74, .40), Ka=.7, Ha=.016, luP=(-1.5, 0, .3), luC=np.array([1., .55, .25]) * .22)
    escudo(m, c, t, 1.22, kp=.10, kc=.55, ks=.7, anc=.034, colP=(1., .55, .28), colC=(1., .62, .36)); soplo(m, c, t + 3, 1.16, 1900, 7, -11, 9, 10, 1.0, 1.0); choques(m, c, t + 3, k=1.4); fuga(m, c, t + 5, (1., .74, .42), k=.8); return dict(expo=1.02, gan=.20)
def e_marte(m, t, D):
    a = t / D; c = Camara(orbita(8.0 - 1.0 * suave(0, 1, a), 8 - 14 * a, 4), (0, 0, 0), 40); cielo(m, c, .6, .5)
    astro(m, c, 1, lon=-80 + 9 * a, incl=20, t=t, luz=LUZ * .7, agua=float(suave(.22, .34, t) * suave(.68, .56, t)), kb=.55, atm=(.85, .50, .30), Ka=.16, Ha=.010, luP=(-1.5, 0, .3), luC=np.array([1., .5, .25]) * .22)
    escudo(m, c, t, 1.16, kp=.06, kc=.40, ks=.5, anc=.034, colP=(1., .5, .3), colC=(1., .55, .36)); soplo(m, c, t + 7, 1.10, 1900, 7, -11, 9, 10, 1.0, 1.0, sem=2); choques(m, c, t + 7, k=1.5, sem=3); fuga(m, c, t + 6, (.62, .72, 1.), n=620, k=1.25, sem=8); return dict(expo=1.05, gan=.20)
# ---------------------------------------------------------------- 3. el escudo
def solecito(m, c, x=-34., R=2.2): m.fondo('sol', c, suma=True, cen=(x, 1.5, -9), R=R, t=0., br=3., cor=1.7, det=9.)
def e_escudo(m, t, D):
    ab = suave(.05, .62, t); c = toma(t, D, [(0, (-26, -8), (6, 10), (38, 18), (-4.2, 0, 0), 42, 0), (.86, (-86, -66), (-21, -13), (8.8, 7.2), (-.9, .1, 0), 60, -12), (1.40, (-6, 38), (74, 64), (11, 9), (.6, 0, 0), 54, 16), (1.68, (50, 70), (8, 3), (5.8, 4.5), (0, .1, 0), 56, 8)]); cielo(m, c, .6, .5); solecito(m, c)
    tierra(m, c, -75 + 14 * t, 12, t, luP=(-2.6, .2, 1), luC=AZUL * .35 * ab); d = 1.25 + 1.75 * ab
    escudo(m, c, t, d, kp=1.5 * ab + .9 * np.exp(-((t - .8) * 5) ** 2), kc=.75, ks=.35, gol=golpes(t, d)); soplo(m, c, t + 2, d, 13000, 25, -26, 18, 11, 1.25, 1.0, 1.35); campo(m, c, t, k=1.05 * suave(.3, .9, t), incl=12, vis=suave(.3, 1.0, t)); return dict(expo=1.05, gan=.21, kana=.25)
# ---------------------------------------------------------------- 4. polos
def e_polo(m, t, D, s=1):
    """Las líneas entran por los polos: óvalo de aurora visto desde arriba (s=1) o desde abajo (s=-1)."""
    c = toma(t, D, [(0, (70, 38), (26, 46), (5.6, 4.7), (0, .3, 0), 50, -8), (.40, (90, 70), (22, 30), (2.9, 2.4), (0, 1.12, 0), 64, -12), (.81, (0, 84), (82, 75), (6.8, 5.3), (0, .6, 0), 58, 0)] if s > 0 else [(0, (-46, -14), (-60, -48), (5.9, 5.0), (0, -.3, 0), 50, 6), (.25, (118, 101), (-20, -27), (3.0, 2.45), (0, -1.12, 0), 64, 12)]); cielo(m, c, .5, .5); solecito(m, c); sol = uni((-1, s * -.12, .15)); M = tierra(m, c, -60 if s > 0 else 100, 0, t, sol=sol, relleno=(.014, .024, .045), Ka=1.0, luP=(0, s * 1.25, 0), luC=np.array([.1, 1., .5]) * .05)
    m.fondo('aurora', c, medio=True, cen=(0, 0, 0), eje=(0, 1, 0), R=1., t=t * 1.6, k=1.5, la0=.37, an=.034, h0=.012, h1=.10, fr=11.)
    campo(m, c, t * 1.6, k=.9, nl=20, puls=1.5, an=1.4); soplo(m, c, t + 9, 3., 6000, 16, -17, 14, 9, 1.0, .55)
    L = lineas(3., 20); j = np.arange(len(L)); r = np.random.default_rng(4); n = 520; i = r.choice(j, n); u = 1 - (r.random(n) + t * .55) % 1; u = u * .55; M_ = L.shape[1] - 1; q = u * M_; q0 = q.astype(int); P = L[i, q0] * (1 - (q - q0))[:, None] + L[i, np.minimum(q0 + 1, M_)] * (q - q0)[:, None]; P[:, 1] = np.abs(P[:, 1]) * s
    m.puntos(c, P + r.normal(size=(n, 3)) * .012, np.array([.80, .95, 1.]) * (suave(0, .03, u) * suave(.55, .4, u) * (.4 + 2.2 * r.random(n) ** 2))[:, None], 3.2, [(0, 0, 0, 1)]); return dict(expo=1.1, gan=.22)
# ---------------------------------------------------------------- 5. algunas se cuelan
def e_cuelan(m, t, D):
    """Una partícula baja en espiral por su línea de campo hasta el aire."""
    a = t / D; pie = np.array([0., 1., 0.]); c = Camara((.10 + .25 * a, 1.55 - .06 * a, 2.05 - .25 * a), (.02, 1.28 - .05 * a, 0), 44); cielo(m, c, .8, .7); sol = uni((-1, .10, -.10))
    tierra(m, c, -100, 0, t, sol=sol, Ha=.0065, Ka=1.1, relleno=(.012, .020, .040), kn=2.4, lat=-28, luP=(0, 1.10, 0), luC=np.array([.15, 1., .55]) * .020 * suave(.5, .75, a))
    s = np.linspace(0, 1, 260); eje = lambda s: np.stack([.02 + .34 * s ** 2.0, 1.0 + 1.35 * s, -.10 * s], -1)
    for k in range(-2, 3): w = np.linspace(0, 1, 60); m.cintas(c, (eje(w) + [.10 * k * (.5 + w * 1.2)[0] , 0, 0] + np.stack([.09 * k * w, 0 * w, .02 * k * w], -1))[None], AZUL * (.42 * np.exp(-((w * 3 - t * 1.3 + k * .3) % 1 - .5) ** 2 * 14) + .13)[None, :, None], 1.6, [(0, 0, 0, 1)])
    r = np.random.default_rng(3)
    for j in range(9):
        ca = 1.02 - ((t / D * 1.25 + j * .137) % 1.12); q = np.clip(ca + np.linspace(0, .30, 220), 0, 1); f = 62 * q + j * 2.1 + 9 * t; ra = (.018 + .040 * q ** .7) * (1 + .3 * np.sin(j)); E = eje(q) + [.09 * ((j * 7 % 5) - 2) * .5, 0, 0]; H = E + np.stack([np.cos(f), .15 * np.sin(f), np.sin(f)], -1) * ra[:, None]; g = np.linspace(1, 0, 220) ** 1.5 * (ca < 1) * (q > .012) * (.5 if j % 3 else 1.3)
        m.cintas(c, H[None], (PLATA * .35 + CIAN * .65) * (g * 1.1)[None, :, None], 1.9, [(0, 0, 0, 1)])
        if ca > 0: m.puntos(c, H[:1], np.array([1., .97, .9]) * 5, 7, [(0, 0, 0, 1)])
    m.fondo('aurora', c, medio=True, cen=(0, 0, 0), eje=uni((.12, .93, -.34)), R=1., t=t * 1.6 + 8, k=2.4 * suave(.25, .8, a), la0=.36, an=.030, h0=.012, h1=.085, fr=60.); fg = suave(D - .42, D - .30, t) * float(np.exp(-max(t - D + .30, 0) * 2.5)); m.puntos(c, [[.02, 1.012, 0], [.02, 1.02, .02]], np.array([[.15, 1.6, .75], [3., 4., 3.4]]) * fg, np.array([170., 26.])); return dict(expo=1.12 * (1 + .35 * fg), gan=.24 + .1 * fg)
def e_orbita(m, t, D):
    """Aurora vista desde una nave, con ciudades encendidas debajo."""
    a = t / D; el = 47 + 5 * a; pos = orbita(1.21, 6, el); c = Camara(pos, orbita(1.02, 6 - 3 * a, el + 25), 62, cen=(.465, .47), giro=-7 + 4 * a); cielo(m, c, 1.3, 1.); sol = uni((-.35, -.40, 1.) * np.array([1, 1, -1]) * np.array([1, 1, 1])); sol = uni((-.5, -.75, .55))
    tierra(m, c, 4, 0, t, sol=sol, Ha=.0045, Ka=1.2, relleno=(.012, .022, .040), kn=1.5, luP=orbita(1.06, 5, el + 20), luC=np.array([.1, 1., .5]) * .010)
    m.fondo('aurora', c, medio=True, cen=(0, 0, 0), eje=(0, 1, 0), R=1., t=t * 1.4 + 3, k=2.8, la0=.36, an=.035, h0=.010, h1=.075, fr=70.); return dict(expo=1.25, gan=.24)
def e_aurora(m, t, D):
    a = t / D; c = Camara((-.1 + .25 * a, .16 + .10 * a, -.6 + .5 * a), (-.05, 1.30 + .1 * a, 5), 74, cen=(.465, .44)); m.fondo('sierra', c, montes='montes', t=t * 1.6 + 5, k=1.0 + .25 * suave(0, .4, a)); return dict(expo=1.25, gan=.26, vin=.35)
# ---------------------------------------------------------------- 6. la cola y la Luna
def e_cola(m, t, D):
    c = toma(t, D, [(0, (-30, 2), (4, 10), (10, 12.5), (mez(0, 3.5, suave(0, .82, t)), 0, 0), 46, 0), (.82, (-74, -60), (20, 14), (4.6, 3.7), (5, 0, .2), 62, -10, (0, 0, 0)), (1.36, (66, 54), (3, 7), (3.9, 3.3), (8, 0, .6), 54, 8, (14.6, -.2, 1.6))]); cielo(m, c, .7, .5); tierra(m, c, 0, 12, t); escudo(m, c, t, 3., kp=1.5, kc=.6, ks=.2, gol=golpes(t)); soplo(m, c, t + 5, 3., 11000, 22, -17, 34, 12, 1.4, .95, 1.4)
    campo(m, c, t * 1.4, k=1.15, incl=0, nl=18, an=1.5, puls=1.4)
    astro(m, c, 2, lon=20, cen=(14.6, -.2, 1.6), R=.62, kb=.75, luz=LUZ * 1.15, relleno=(.012, .020, .040)); return dict(expo=1.08, gan=.21)
# ---------------------------------------------------------------- 7. el generador
def e_nucleo(m, t, D):
    a = t / D; c = toma(t, D, [(0, (27, 20), (16, 13), (6.4, 5.6), (0, 0, 0), 40, 0), (.79, (46, 38), (-8, -4), (4.7, 4.2), (.1, 0, 0), 42, -9)]); cielo(m, c, .5, .5); sol = uni((-1, .55, .75))
    tierra(m, c, -95, 0, t, sol=sol, luz=LUZ * .85, corte=1, esp=0., kb=.4)
    L = lineas(3., 14, (62, 68, 74)); campo(m, c, t * 1.7, k=1.0 * suave(0, .35, a), nl=14, lats=(62, 68, 74), puls=1.8, bolas=((0, 0, 0, .99),)); return dict(expo=1.0, gan=.24)
# ---------------------------------------------------------------- 8. con y sin
def e_doble(m, t, D):
    a = t / D; W, H = m.W, m.H; h2 = H - int(H * .44); ab = m.vista
    for i in (0, 1):
        m.vista = (0, h2 if i == 0 else 0, W, H - h2 if i == 0 else h2); m.g.scissor = m.vista; c = Camara(orbita(8.4 - .8 * a, -8 + 9 * a, 7), (.35, 0, 0), 44, cen=(.465, .655 if i == 0 else .205)); cielo(m, c, .6, .5); m.g.scissor = None
        if i == 0: tierra(m, c, -70 + 5 * t, 12, t, luP=(-2.6, .2, 1), luC=AZUL * .3); escudo(m, c, t, 2.5, kp=1.5, kc=.7, ks=.3, gol=golpes(t, 2.5)); soplo(m, c, t, 2.5, 2400, 9, -13, 10, 10, 1.1, .95); campo(m, c, t, d=2.5, k=.8, incl=12)
        else: tierra(m, c, -70 + 5 * t, 12, t, seco=1., Ka=.14, Ha=.012, luP=(-1.5, 0, .3), luC=np.array([1., .5, .25]) * .25, kb=.5); escudo(m, c, t, 1.18, kp=.08, kc=.5, ks=.6, anc=.034, colP=(1., .45, .25), colC=(1., .5, .3)); soplo(m, c, t + 4, 1.12, 2000, 7, -11, 9, 10, 1.0, 1.0, sem=2); choques(m, c, t, k=1.6); fuga(m, c, t + 4, (1., .52, .34), n=560, k=1.2)
    m.vista = ab; return dict(expo=1.05, gan=.20, vin=.3)
# ---------------------------------------------------------------- 9. falso final
def e_final(m, t, D):
    c = toma(t, D, [(0, (54, 30), (-25, -16), (6.2, 5.0), (-.2, 0, 0), 60, -12), (.75, (-66, -44), (32, 18), (10, 8.2), (-.4, 0, 0), 50, 9)]); cielo(m, c, .6, .5); de = 1 - .35 * suave(.5, .9, t)
    tierra(m, c, -92 + 7 * t, 12, t, luP=(-2.6, .2, 1), luC=AZUL * .3 * de); escudo(m, c, t, 3., kp=1.5 * de * (1 - .25 * suave(.5, 1, t / D) * (.5 + .5 * np.sin(t * 19))), kc=.6, ks=.25, gol=golpes(t)); soplo(m, c, t + 1, 3., 11000, 22, -22, 18, 9, 1.1, .85); campo(m, c, t, k=.9 * de, incl=12); return dict(expo=1.05, gan=.21)
def e_nada(m, t, D):
    """Un respiro a oscuras antes de la Tierra."""
    c = Camara((0, 0, 9), (0, 0, 0), 44); cielo(m, c, .3, .35); soplo(m, c, t + 11, .01, 500, 9, -12, 12, 7, 1.4, .30, 1.2, bolas=(), e0=.05, choque=False); return dict(expo=.9)
def e_ancho(m, t, D):
    c = toma(t, D, [(0, (12, 0), (9, 12), (33, 27), (-5.2, 0, 0), 42, 0), (.26, (-88, -64), (24, 14), (24, 16.5), (-1.5, 0, 0), 52, 14)]); cielo(m, c, .6, .5); solecito(m, c); tierra(m, c, -80 + 7 * t, 12, t); escudo(m, c, t, 3., kp=1.7, kc=.7, ks=.3, gol=golpes(t)); soplo(m, c, t + 6, 3., 13000, 25, -26, 18, 11, 1.25, 1.05, 1.35); campo(m, c, t, k=.8, incl=12); return dict(expo=1.05, gan=.21, kana=.25)
def e_vanallen(m, t, D):
    a = t / D; c = Camara(orbita(14.6 - 1.2 * a, -14 + 16 * a, 13 - 4 * a), (0, 0, 0), 42); cielo(m, c, .5, .5); tierra(m, c, -70 + 6 * t, 0, t); m.fondo('cinturon', c, medio=True, t=t * 2, k=1.15)
    r = np.random.default_rng(31); n = 620; L = np.where(r.random(n) < .25, 1.75 + .18 * r.normal(size=n), 4.1 + .42 * r.normal(size=n)); w = np.linspace(0, .10, 5)[None]; la = .75 * np.sin((r.random(n)[:, None] * 6.28 + t * (5 + 3 * r.random(n))[:, None]) - w * 3); ph = r.random(n)[:, None] * 6.28 + (t * .9 - w * .2) * np.sign(L - 3)[:, None]; R = L[:, None] * np.cos(la) ** 2; P = np.stack([R * np.cos(la) * np.cos(ph), R * np.sin(la), R * np.cos(la) * np.sin(ph)], -1); co = np.where(L[:, None] < 3, [[1., .66, .38]], [[.74, .66, 1.]]); m.cintas(c, P, co[:, None] * ((R[:, :1] > 1.04) * (.25 + 1.9 * r.random((n, 1)) ** 2) * cola(5)[None])[..., None], 2.2, [(0, 0, 0, 1)])
    campo(m, c, t, k=.35, nl=14, lats=(60, 65), puls=.6); return dict(expo=1.06, gan=.23)
# ---------------------------------------------------------------- 10. una sola toma: de la Tierra a la burbuja del Sol, con la Tierra adentro
_r = []; PT = np.array([.42, 0., 0.]); RT = .012; GOLPE = 7.9
# la cámara gira siempre hacia el mismo lado: del escudo a la cola (en silencio), el Sol asoma por detrás de la Tierra, se aleja y lo rodea; con el golpe el Sol queda delante, dando la cara, con los rayos estrellándose al fondo; luego se abre hasta ver la burbuja con los ocho planetas adentro
from scipy.interpolate import PchipInterpolator as Pc
RUTA = Pc([0, .9, 1.9, 2.9, 4.15, 6.0, 7.6, 10.0, 11.5, 17.2], np.log([.112, .104, .128, .142, .152, 1.45, .98, .86, 4.1, 3.85])); GIRO = Pc([0, .8, 2.8, 4.15, 6.0, 7.6, 10.0, 11.6, 17.2], [-40, -34, 74, 90.5, 150, 186, 194, 204, 214]); ALTO = Pc([0, .8, 2.2, 2.9, 4.15, 6.0, 7.6, 10.0, 11.5, 17.2], [5, 6, 13, 11, .4, 15, 11, 10, 43, 40])
CARA = Pc([0, 5.4, 7.5, 10.05, 11.4, 18], [0, 0, 1, 1, 0, 0]); AMP = Pc([0, 4.6, 7.5, 10.05, 11.4, 18], [42, 42, 60, 58, 42, 42])      # cuánto está el Sol delante; apertura
TIE = Pc([0, 4.7, 7.7, 10.1, 18], [0, 0, -68, -80, -135])                                                                             # la Tierra avanza en su órbita
# nombre, radio de la órbita (comprimido: Neptuno está en realidad a 1/4 del borde), ángulo en t=12, color, tamaño
PLAN8 = [('Mercurio', .165, -20, (.85, .74, .62), 5), ('Venus', .265, -215, (1., .85, .58), 6.5), ('Tierra', .42, 0, (.30, .62, 1.), 9), ('Marte', .475, -300, (1., .40, .20), 6), ('Júpiter', .535, -40, (1., .76, .54), 12), ('Saturno', .59, -255, (.98, .82, .50), 10), ('Urano', .64, -345, (.50, .92, 1.), 8.5), ('Neptuno', .69, -190, (.25, .42, 1.), 8.5)]
def lugar(i, t): _, ra, ph, _, _ = PLAN8[i]; a = np.radians(float(TIE(t)) if i == 2 else ph - 9 * (.42 / ra) ** 1.5 * (t - 12)); return np.array([np.cos(a) * ra, 0, np.sin(a) * ra])
def espiral(t, nl=10, lats=(-58, -30, -9, 9, 30, 58), M=70):
    """Campo del Sol: líneas que el giro enrolla en espiral, hasta el borde de la burbuja."""
    s = np.linspace(0, 1, M); L, G, K = [], [], []
    for j, la in enumerate(lats):
        th = np.radians(la)
        for i in range(nl):
            r = .030 + .93 * s ** 1.25; ph = 2 * np.pi * (i + .5 * (j % 2)) / nl + 5.2 * r * np.cos(th) - t * .22; d = np.stack([np.cos(th) * np.cos(ph), np.full(M, np.sin(th)), np.cos(th) * np.sin(ph)], -1); r = r * (1 + 1.25 * (.5 - .5 * d[:, 0]) ** 2.2 * s ** 1.5); L.append(d * r[:, None])
            pu = np.exp(-(((s - t * .30 - i * .618 - j * .27) % 1 - .5) * 8) ** 2); G.append((.22 + 1.25 * pu) * suave(0, .04, s) * suave(1, .90, s)); K.append(s)
    w = np.array(K)[..., None]; return np.array(L), (np.array([1., .62, .24]) * (1 - w) + np.array([.30, .62, 1.]) * w) * np.array(G)[..., None]
def libre(c, P, R):
    """0 donde el rayo cruzaría por delante del Sol en pantalla."""
    d = P - c.pos; h = -c.pos; q = np.linalg.norm(h); h = h / q; z = d @ h; w = np.linalg.norm(d - z[..., None] * h, axis=-1) / np.maximum(z, 1e-3); return np.where(z > 0, suave(1.12 * R / q, 1.7 * R / q, w), 1.)
def lado(n, ta): return (0, 46 + ta) if n in ('Júpiter', 'Neptuno') else (0, -18 - ta)
def e_lejos(m, t, D):
    if not _r: _r.append(Rayos(720))
    P0 = np.array([.42, 0., 0.]); PT = lugar(2, t); ca_ = float(CARA(t)); ab_ = suave(10.05, 11.4, t); F = 4.9; z = suave(D - 1.35, D, t); dist = float(np.exp(RUTA(t))); k = float(np.clip(np.log(dist / .118) / np.log(F / .118), 0, 1)); dist = ex(dist, 1.25, z ** 1.3); mi = P0 - np.array([.128 * dist * suave(.25, 1.3, dist), 0, 0]); mi = mez(mi, PT * .06, suave(4.6, 7.3, t)) * (1 - ab_) * (1 - z); RS = mez(.034, .138 - .05 * ab_, suave(4.9, 7.6, t) * (1 - z)); c = Camara(orbita(dist, float(GIRO(t)), float(ALTO(t)) - 4 * z, mi), mi, float(AMP(t)), cen=(.465 + (.05 + .03 * ca_ - .06 * ab_) * suave(.5, .95, dist) * (1 - z), .40 - .02 * k * (1 - z))); c.cerca = 2e-3; col_ = suave(.8, 2.6, t)
    f = 1 - suave(.3, .95, z); cerca = suave(.75, .22, dist); go = suave(GOLPE - .30, GOLPE + .02, t); de = float(np.exp(-max(t - GOLPE, 0) * 3.2)) * (t >= GOLPE - .01); cielo(m, c, .6 + .9 * go * f, .6, tinte=np.array([.0030, .0020, .0075]) * go * f)
    m.fondo('sol', c, suma=True, cen=(0, 0, 0), R=RS, t=t, br=2.6 + 1.2 * f * suave(2, 5, dist), cor=1.15, det=17.)
    # la Tierra con su propio escudo
    gi = np.radians(float(TIE(t))); tierra(m, c, -40 + 5 * t, 12, t, cen=PT, R=RT, sol=np.array([[np.cos(gi), 0, -np.sin(gi)], [0, 1, 0], [np.sin(gi), 0, np.cos(gi)]]) @ SOL, Ha=.011 * RT, kn=1.6 + 9 * col_, Ka=1.15 + 1.6 * col_ * cerca); B = [(*PT, RT), (0, 0, 0, RS)]
    if cerca > .01:
        if col_ > .01: m.fondo('aurora', c, medio=True, cen=PT, eje=(0, 1, 0), R=RT, t=t * 1.6, k=1.0 * col_ * cerca, la0=.37, an=.05, h0=.012, h1=.12, fr=11.)
        escudo(m, c, t, 3., kp=1.6 * cerca, kc=.6 * cerca, ks=.25 * cerca, cen=PT, esc=RT, Rp=RT, lej=15 * float(suave(.7, 1.9, t))); campo(m, c, t, k=(1. + .8 * col_) * cerca, incl=12, cen=PT, esc=RT, bolas=B, puls=1 + .8 * col_); soplo(m, c, t + 1, 3., 11000, 26, -26, 20, 9, 1.1, .85 * cerca, cen=PT, esc=RT, bolas=B)
    lj = suave(.35, 1.1, dist); fin = lj * (1 - z * .97); m.puntos(c, [PT], np.array([[.30, .62, 1.]]) * 3.4 * fin * (1 - .93 * ca_), 9 + 26 * ca_); zt = float((PT - c.pos) @ c.f); so = -PT @ c.r, -PT @ c.u; an = np.linspace(-1.9, 1.9, 24) + float(np.arctan2(so[1], so[0])); q = PT + (c.r[None] * np.cos(an)[:, None] + c.u[None] * np.sin(an)[:, None]) * mez(dist * .0135, RT * 2.1, ca_); m.cintas(c, q[None], np.array([.30, .68, 1.]) * (1.7 * fin * np.cos(np.linspace(-1.35, 1.35, 24)))[None, :, None], 2.4)
    # los ocho planetas: cada uno se enciende con un golpe del ritmo, del Sol hacia fuera
    A = np.linspace(0, 2 * np.pi, 200); og = suave(.12, .5, dist) * (1 - .97 * z); nom = []
    for i_, (no, ra, _, co, ta) in enumerate(PLAN8):
        t0 = GOLPE + (5 + i_) * .5455; en_ = float(t >= t0 - .02); fl = en_ * float(np.exp(-max(t - t0, 0) * 3.2)); p_ = lugar(i_, t); co = np.array(co); base = (.62 if i_ == 2 else .24) + (.40 if i_ != 2 else .1) * en_
        m.cintas(c, (np.stack([np.cos(A), 0 * A, np.sin(A)], -1) * ra)[None], (np.array([.40, .60, 1.]) * base + co * 2.4 * fl) * og, 1.4 + .3 * en_ + 1.6 * fl, B)
        if i_ != 2: m.puntos(c, [p_], co[None] * (1.2 + 4.2 * en_ + 6 * fl) * og, ta * (.7 + .6 * en_ + .7 * fl), B)
        else: m.puntos(c, [p_], co[None] * 7 * fl * og, 22 * fl + 2, B)
        if no == 'Saturno': an_ = p_ + (np.stack([np.cos(A), .45 * np.sin(A), .89 * np.sin(A)], -1) * dist * .0068 * (.6 + .4 * en_)); m.cintas(c, an_[None], np.array([1., .86, .58]) * (.5 + 1.2 * en_ + 2 * fl) * og, 1.6, B)
        if i_ != 2: nom.append((no, p_, ta, float(suave(t0 - .02, t0 + .10, t) * suave(t0 + 1.05, t0 + .80, t))))
    L, C = espiral(t); en = suave(.10, .7, dist) * (1 - .97 * z); m.cintas(c, L, C * en * (1.15 + .45 * go + .5 * de) * (1 - .55 * ab_), 1.6, B)
    r = np.random.default_rng(1); n = 2600; di = r.normal(size=(n, 3)); di /= np.linalg.norm(di, axis=1)[:, None]; a = (r.random(n) + t * .42) % 1; s = np.maximum(a[:, None] - np.linspace(0, .06, 6)[None], 0); lim = .74 * (1 + 1.25 * (.5 - .5 * di[:, 0]) ** 2.2); m.cintas(c, di[:, None] * (.036 + lim[:, None] * s)[..., None], ORO * ((.10 + .8 * r.random(n) ** 3) * (1 - a) ** .7 * suave(0, .05, a) * suave(.15, .6, dist))[:, None, None] * cola(6)[None, :, None], 1.3, B)
    # el golpe: la galaxia dispara y la burbuja lo para
    vis = max(suave(1.9, 3.8, dist), go) * f; G = [(0, 0, 0, 0)] * 8
    if go > .01:
        R = _r[0]; P, viva, tras = R.tiras(t + .6, largo=.85, m=36); ch = np.where(R.pasa, .8, .5 + .5 * np.exp(-np.maximum(tras, 0) * 2)); u = R.H / np.linalg.norm(R.H, axis=1)[:, None]; hc = -c.pos / np.linalg.norm(c.pos); ch = ch * (1 - .985 * suave(-.05, .40, -(u @ hc)) ** .6) * (1 + 2.2 * ca_); co_ = (VIO * .55 + np.array([1., .86, 1.]) * .45); m.cintas(c, P, co_ * ((R.br * viva * ch)[:, None] * cola(36)[None] * libre(c, P, RS) * 2.6 * go * f)[..., None], 2.1 + .8 * ca_); P2, v2, _ = R.tiras(t + 1.7, largo=.6, m=36); P2 = P2 @ rx(97); m.cintas(c, P2, co_ * ((R.br * v2 * (1 - .985 * suave(-.05, .40, -(u @ rx(97) @ hc)) ** .6) * (1 + 2.2 * ca_))[:, None] * cola(36)[None] * libre(c, P2, RS) * 1.7 * go * f)[..., None], 1.6); e = (tras > 0) & (tras < .6) & ~R.pasa & ((u @ hc > .35) | (ca_ < .5)); o = np.argsort(np.where(e, tras, 9)); ga = go > .5
        m.puntos(c, R.H[e], np.array([.72, .80, 1.]) * (5 * np.exp(-tras[e] * 9) * vis * go)[:, None], 4 + 14 * tras[e]); G = [(*R.H[i], tras[i] + .001) if e[i] and ga else (0, 0, 0, 0) for i in o[:8]]
    m.fondo('heliosfera', c, medio=True, cara=ca_, t=t, k=1.5 * vis * (.30 + .70 * go + .9 * de * (1 - .7 * ca_)) * (1 - .45 * ca_), ab=1., kg=go, gol=G); tg = []; op = float(suave(5.9, 6.3, t) * f); os_ = op * float(suave(7.25, 6.85, t))
    for s_, p, dx, dy, k_ in (('Tierra', PT, 0, 62, op), ('Sol', (0, 0, 0), 0, -34 - RS / dist * 2500, os_), *((n_, p_, *lado(n_, ta_), k_ * f) for n_, p_, ta_, k_ in nom)): x, y = pant(c, p); tg.append((s_, x * 1080 + dx, (1 - y) * 1920 + dy, 42, k_))
    return dict(expo=1.06 * (1 + .9 * de), gan=.22 + .16 * de, kana=.35 + 1. * de, ca=.0010 + .0025 * de, kdest=max(z, .9 * float(np.exp(-((t - 4.75) * 2.2) ** 2))), dest=pant(c, (0, 0, 0)), _tag=tg)
