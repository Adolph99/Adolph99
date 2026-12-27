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
def cielo(m, c, kv=.55, ke=.5, tinte=(.0018, .0030, .0075)): m.fondo('cielo', c, via='via', kv=kv * .5, ke=ke, tinte=tinte, M=ry(70) @ rx(35))
def tierra(m, c, lon=-60, incl=12, t=0., cen=(0, 0, 0), R=1., sol=SOL, luz=LUZ, Ha=.011, Ka=1.15, kn=1.6, kb=.30, seco=0., relleno=(.010, .016, .032), corte=0, esp=0., luP=(0, 0, 0), luC=(0, 0, 0), lat=0.):
    M = ry(lon) @ rx(-lat) @ rz(incl); m.fondo('planeta', c, suma=True, col='tierra', rel='relieve', noc='noche', nub='nubes', cen=cen, R=R, sol=sol, luz=luz, relleno=relleno, atm=AIRE, Ha=Ha, Ka=Ka, kn=kn, kb=kb, seco=seco, ta=t, tipo=0, corte=corte, esp=esp, M=M, luP=luP, luC=luC); return M
def astro(m, c, tipo, lon=0, incl=0, t=0., cen=(0, 0, 0), R=1., sol=SOL, luz=LUZ, kb=.5, atm=(1, .6, .3), Ka=0., Ha=.01, relleno=(.012, .014, .022), luP=(0, 0, 0), luC=(0, 0, 0)):
    n = {1: 'marte', 2: 'luna', 3: 'venus'}[tipo]; m.fondo('planeta', c, suma=True, col=n, rel=n + '_h', noc='noche', nub='nubes', cen=cen, R=R, sol=sol, luz=luz, relleno=relleno, atm=atm, Ha=Ha, Ka=Ka, kn=0., kb=kb, seco=0., ta=t, tipo=tipo, corte=0, esp=0., M=ry(lon) @ rz(incl), luP=luP, luC=luC)
def soplo(m, c, t, d, n=2600, rmax=11, x0=-17, x1=14, vel=9., largo=1.1, k=1., an=1.5, bolas=((0, 0, 0, 1),), sem=1, e0=None, esc=1., cen=(0, 0, 0), choque=True):
    """Viento solar que rodea el obstáculo: dorado al llegar, blanco azulado tras el choque."""
    P, eta, f, X = viento(n, rmax, x0, x1, sem).tiras(t, vel, largo, d, e0=e0); q = _v[(n, rmax, x0, x1, sem, 0.)]; g = (suave(0, .12, f) * suave(1, .85, f))[:, None] * (.18 + 1.5 * q.b[:, None]) * cola(9)[None]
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
def escudo(m, c, t, d=3., kp=1., kc=.4, ks=.10, gol=(), cen=(0, 0, 0), esc=1., anc=.036, Rp=1., colP=(.16, .50, 1.), colC=(.55, .62, .85)):
    g = list(gol)[:4] + [(0, 0, 0, 0)] * (4 - len(gol)); m.fondo('escudo', c, medio=True, cen=cen, d=d, e0=obst(d), t=t, kp=kp * .55, kc=kc * .16, ks=ks * .5, Rp=Rp, esc=esc, anc=anc, colP=colP, colC=colC, gol=g)
def golpes(t, d=3., n=4, sem=9):
    """Sacudidas que recorren el escudo cuando el viento aprieta."""
    r = np.random.default_rng(sem); P = []; e0 = obst(d)
    for i in range(n): xi = .2 + 1.1 * r.random(); ph = r.random() * 6.28; ro = xi * e0; P.append(((xi**2 - e0**2) / 2 - d + e0*e0/2, ro * np.sin(ph), ro * np.cos(ph), .001 + (t * .55 + i / n) % 1 * 1.6))
    return P

# ---------------------------------------------------------------- 1. el Sol
def e_sol(m, t, D):
    k = suave(0, 1, t / D) ** .9; dist = ex(46, 2.15, k); q = suave(.45, 1., t / D); c = Camara((0.62 * q * 1.5, .05 * q, dist), (.98 * q, .06 * q, 0), 40, giro=-5 * q); cielo(m, c, .8, .8); br = 2.3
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
    return dict(expo=.95, gan=.24, kana=.35, kdest=1. * (1 - q * .6), dest=pant(c, (0, 0, 0)), vin=.35)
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
    astro(m, c, 1, lon=-80 + 9 * a, incl=20, t=t, luz=LUZ * .7, kb=.55, atm=(.85, .50, .30), Ka=.16, Ha=.010, luP=(-1.5, 0, .3), luC=np.array([1., .5, .25]) * .22)
    escudo(m, c, t, 1.16, kp=.06, kc=.40, ks=.5, anc=.034, colP=(1., .5, .3), colC=(1., .55, .36)); soplo(m, c, t + 7, 1.10, 1900, 7, -11, 9, 10, 1.0, 1.0, sem=2); choques(m, c, t + 7, k=1.5, sem=3); fuga(m, c, t + 6, (.62, .72, 1.), n=620, k=1.25, sem=8); return dict(expo=1.05, gan=.20)
# ---------------------------------------------------------------- 3. el escudo
def solecito(m, c, x=-34., R=2.2): m.fondo('sol', c, suma=True, cen=(x, 1.5, -9), R=R, t=0., br=3., cor=1.7, det=9.)
def e_escudo(m, t, D):
    k = suave(0, 1, t / D) ** .85; ab = suave(.10, .95, t); c = Camara(orbita(ex(34, 9.6, k), -16 + 22 * k, 13 - 4 * k), mez((-5.5, 0, 0), (-.75, 0, 0), k), 42); cielo(m, c, .6, .5); solecito(m, c)
    tierra(m, c, -75 + 14 * t, 12, t, luP=(-2.6, .2, 1), luC=AZUL * .35 * ab); d = 1.25 + 1.75 * ab
    escudo(m, c, t, d, kp=1.5 * ab + .9 * np.exp(-((t - .8) * 5) ** 2), kc=.75, ks=.35, gol=golpes(t, d)); soplo(m, c, t + 2, d, 4200, 13, -24, 18, 11, 1.25, 1.0, 1.35); campo(m, c, t, k=.85 * suave(.6, 1.6, t), incl=12, vis=suave(.6, 1.9, t)); return dict(expo=1.05, gan=.21, kana=.25)
# ---------------------------------------------------------------- 4. polos
def e_polo(m, t, D, s=1):
    """Las líneas entran por los polos: óvalo de aurora visto desde arriba (s=1) o desde abajo (s=-1)."""
    a = t / D; c = Camara(orbita(6.9 - .7 * a, 30 - 26 * a, s * (52 - 6 * a)), (0, 0, 0), 40); cielo(m, c, .5, .5); sol = uni((-1, s * -.12, .15)); M = tierra(m, c, -60 if s > 0 else 100, 0, t, sol=sol, relleno=(.014, .024, .045), Ka=1.0, luP=(0, s * 1.25, 0), luC=np.array([.1, 1., .5]) * .05)
    m.fondo('aurora', c, medio=True, cen=(0, 0, 0), eje=(0, 1, 0), R=1., t=t * 1.6, k=1.5, la0=.37, an=.034, h0=.012, h1=.10, fr=11.)
    campo(m, c, t * 1.6, k=.9, nl=20, puls=1.5, an=1.4); soplo(m, c, t + 9, 3., 1500, 11, -17, 14, 9, 1.0, .55)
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
    m.fondo('aurora', c, medio=True, cen=(0, 0, 0), eje=uni((.12, .93, -.34)), R=1., t=t * 1.6 + 8, k=2.4 * suave(.25, .8, a), la0=.36, an=.030, h0=.012, h1=.085, fr=60.); return dict(expo=1.12, gan=.24)
def e_orbita(m, t, D):
    """Aurora vista desde una nave, con ciudades encendidas debajo."""
    a = t / D; el = 47 + 5 * a; pos = orbita(1.21, 6, el); c = Camara(pos, orbita(1.02, 6 - 3 * a, el + 25), 62, cen=(.465, .47), giro=-7 + 4 * a); cielo(m, c, 1.3, 1.); sol = uni((-.35, -.40, 1.) * np.array([1, 1, -1]) * np.array([1, 1, 1])); sol = uni((-.5, -.75, .55))
    tierra(m, c, 4, 0, t, sol=sol, Ha=.0045, Ka=1.2, relleno=(.012, .022, .040), kn=1.5, luP=orbita(1.06, 5, el + 20), luC=np.array([.1, 1., .5]) * .010)
    m.fondo('aurora', c, medio=True, cen=(0, 0, 0), eje=(0, 1, 0), R=1., t=t * 1.4 + 3, k=2.8, la0=.36, an=.035, h0=.010, h1=.075, fr=70.); return dict(expo=1.25, gan=.24)
def e_aurora(m, t, D):
    a = t / D; c = Camara((-.1 + .25 * a, .16 + .10 * a, -.6 + .5 * a), (-.05, 1.30 + .1 * a, 5), 74, cen=(.465, .44)); m.fondo('sierra', c, montes='montes', t=t * 1.6 + 5, k=1.0 + .25 * suave(0, .4, a)); return dict(expo=1.25, gan=.26, vin=.35)
# ---------------------------------------------------------------- 6. la cola y la Luna
def e_cola(m, t, D):
    k = suave(.10, .95, t / D); x = mez(0, 13.5, k); c = Camara((x - 1.0, 1.6 + 1.6 * k, 11 + 3 * k), (x, 0, 0), 46); cielo(m, c, .7, .5); tierra(m, c, 0, 12, t); escudo(m, c, t, 3., kp=1.5, kc=.6, ks=.2, gol=golpes(t)); soplo(m, c, t + 5, 3., 4200, 15, -17, 34, 12, 1.4, .95, 1.4)
    campo(m, c, t * 1.4, k=1.15, incl=0, nl=18, an=1.5, puls=1.4)
    astro(m, c, 2, lon=20, cen=(14.6, -.2, 1.6), R=.62, kb=.75, luz=LUZ * 1.15, relleno=(.012, .020, .040)); return dict(expo=1.08, gan=.21)
# ---------------------------------------------------------------- 7. el generador
def e_nucleo(m, t, D):
    a = t / D; c = Camara(orbita(6.4 - 1.5 * suave(0, 1, a), 27 - 15 * a, 16 - 5 * a), (.0, 0, 0), 40); cielo(m, c, .5, .5); sol = uni((-1, .55, .75))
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
    k = suave(0, 1, t / D); c = Camara(orbita(ex(12.5, 7.0, k), -14 + 16 * k, 9), (-.45 * (1 - k) - .25, 0, 0), 42); cielo(m, c, .6, .5); de = 1 - .5 * suave(D * .30, D * .65, t)
    tierra(m, c, -92 + 7 * t, 12, t, luP=(-2.6, .2, 1), luC=AZUL * .3 * de); escudo(m, c, t, 3., kp=1.5 * de * (1 - .25 * suave(.5, 1, t / D) * (.5 + .5 * np.sin(t * 19))), kc=.6, ks=.25, gol=golpes(t)); soplo(m, c, t + 1, 3., 3200, 12, -17, 14, 9, 1.1, .85); campo(m, c, t, k=.9 * de, incl=12); return dict(expo=1.05, gan=.21, negro=suave(D - 1.45, D - .65, t))
# ---------------------------------------------------------------- 10. la galaxia dispara
def e_cosmicos(m, t, D):
    a = t / D; c = Camara(orbita(ex(7.2, 15, suave(.1, 1, a)), 150 - 30 * a, 8), (0, 0, 0), 42); s = 1.; cielo(m, c, 1.5 * s, .9 * s, tinte=np.array([.0035, .0022, .0085]) * s); tierra(m, c, 40, 12, t, sol=uni((-1, .2, -.35)), luz=LUZ * (.25 + .75 * s), kn=2.6)
    r = np.random.default_rng(12); n = 620; di = r.normal(size=(n, 3)); di /= np.linalg.norm(di, axis=1)[:, None]; of = r.normal(size=(n, 3)) * 4.2; of[:46] *= .16; t0 = r.random(n) * (D + .55) - .42; t0[0] = -.30; t0[1:14] = np.linspace(-.36, -.05, 13); di[0] = uni((-.9, -.35, .25)); of[0] = (0, .3, 0); e = t - t0; w = np.linspace(0, 1, 7); v = 46.; X = (e[:, None] * v - 17) - 5.5 * w[None]; P = of[:, None] + di[:, None] * X[..., None]; b = .25 + 2.2 * r.random(n) ** 3; b[0] = 4
    m.cintas(c, P, (VIO * .6 + np.array([1., .85, 1.]) * .4) * (b * (e > 0) * (e < .95))[:, None, None] * cola(7)[None, :, None], 1.6 + 1.4 * (b[:, None] > 1.4), [(0, 0, 0, 1)])
    # las que dan en el aire se deshacen en una cascada
    q = (of * di).sum(1); d2 = (of ** 2).sum(1) - q * q; hit = d2 < .98; x = -q - np.sqrt(np.maximum(1.02 - d2, 0)); H = of + di * x[:, None]; ed = e - (x + 17) / v; g = hit & (ed > 0); g &= ((H * (c.pos / np.linalg.norm(c.pos))).sum(1) > .12) ; m.puntos(c, H[g], np.array([.75, .70, 1.]) * (7 * np.exp(-ed[g] * 6))[:, None], 7 + 40 * np.minimum(ed[g], .3))
    de = float(np.exp(-t * 6)); return dict(expo=1.1 * (1 + 1.5 * de), gan=.24 + .25 * de, kana=.6 + 1.2 * de, ca=.0012 + .0025 * de)
# ---------------------------------------------------------------- 11. la burbuja del Sol
_r = []
def e_burbuja(m, t, D):
    if not _r: _r.append(Rayos(720))
    R = _r[0]; k = suave(.15, 2.15, t); z = suave(D - 1.35, D, t); dist = ex(.16, 7.4, k) if t < 2.15 else 7.4 * (1 - .10 * suave(2.15, D, t)); dist = ex(dist, .30, z ** 1.3); mi = np.array([-.42, 0, 0]) * k * (1 - z); c = Camara(orbita(dist, -8 + 22 * t / D, 20 - 7 * k + 4 * t / D, mi), mi, 44, cen=(.465, .40 - .03 * k * (1 - z)))
    f = 1 - suave(.35, 1., z); cielo(m, c, 1.5 * f + .5, .8, tinte=np.array([.0030, .0020, .0075]) * f)
    P, viva, tras = R.tiras(t + .6, largo=.85); g = (R.br * viva * suave(.55, 1.5, dist) * f)[:, None] * cola(12)[None]; ch = np.where(R.pasa, 1., .55 + .45 * np.exp(-np.maximum(tras, 0) * 2)); m.cintas(c, P, (VIO * .55 + np.array([1., .86, 1.]) * .45) * (g * ch[:, None] * 2.6)[..., None], 2.1)
    vis = suave(.45, 1.6, dist) * f; en = (tras > 0) & (tras < .6) & ~R.pasa; o = np.argsort(np.where(en, tras, 9)); G = [(*R.H[i], tras[i] + .001) if en[i] else (0, 0, 0, 0) for i in o[:8]]
    m.puntos(c, R.H[en], np.array([.72, .80, 1.]) * (5 * np.exp(-tras[en] * 9) * vis)[:, None], 4 + 14 * tras[en]); ga = suave(2.2, 4.5, dist); G = [(*g_[:3], g_[3]) if ga > .02 else (0, 0, 0, 0) for g_ in G]; m.fondo('heliosfera', c, medio=True, t=t, k=1.55 * vis + .03, ab=1., kg=1., gol=G)
    # viento solar que infla la burbuja, y órbitas de los planetas gigantes a escala
    r = np.random.default_rng(1); n = 900; di = r.normal(size=(n, 3)); di /= np.linalg.norm(di, axis=1)[:, None]; a = (r.random(n) + t * .55) % 1; s = np.maximum(a[:, None] - np.linspace(0, .10, 6)[None], 0); lim = .72 * (1 + 1.25 * (.5 - .5 * di[:, 0]) ** 2.2); ro = .010 + lim[:, None] * s; m.cintas(c, di[:, None] * ro[..., None], ORO * ((.12 + .9 * r.random(n) ** 3) * (1 - a) ** .7 * suave(0, .05, a))[:, None, None] * cola(6)[None, :, None], 1.3)
    A = np.linspace(0, 2 * np.pi, 160)
    for ra, vv in ((.0083, 0.), (.043, .6), (.079, 2.2), (.16, 4.), (.25, 5.3)): W = np.stack([np.cos(A), 0 * A, np.sin(A)], -1) * ra; m.cintas(c, W[None], np.array([.45, .62, .95]) * .30 * (1 - z), 1.2); m.puntos(c, [[np.cos(vv + t * .1) * ra, 0, np.sin(vv + t * .1) * ra]], np.array([.8, .9, 1.]) * 1.8 * (1 - z), 3.2)
    rs = .0065 * (1 + 0 * z); m.fondo('sol', c, suma=True, cen=(0, 0, 0), R=rs, t=t, br=2.9, cor=1.25, det=17.); return dict(expo=1.05, gan=.23, kdest=.6 * (1 - k) + z, dest=pant(c, (0, 0, 0)))
