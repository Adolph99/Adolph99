"""El capibara: mira a +z, de pie. Sale public/capibara.bin/.json"""
import os, sys; sys.path.insert(0, os.path.dirname(__file__)); from sdf import *
B = {n: i for i, n in enumerate('cadera pecho cuello cabeza mandibula orejaI orejaD dI1 dI2 dI3 dD1 dD2 dD3 tI1 tI2 tI3 tD1 tD2 tD3'.split())}
PADRE = dict(cadera=None, pecho='cadera', cuello='pecho', cabeza='cuello', mandibula='cabeza', orejaI='cabeza', orejaD='cabeza')
for l in 'ID': PADRE.update({f'd{l}1': 'pecho', f'd{l}2': f'd{l}1', f'd{l}3': f'd{l}2', f't{l}1': 'cadera', f't{l}2': f't{l}1', f't{l}3': f't{l}2'})
J = dict(cadera=(0, .70, -.45), pecho=(0, .74, .10), cuello=(0, .86, .46), cabeza=(0, 1.02, .72), mandibula=(0, .96, .86), orejaI=(.135, 1.225, .70), orejaD=(-.135, 1.225, .70))
for l, s in (('I', 1), ('D', -1)): J.update({f'd{l}1': (s * .20, .60, .38), f'd{l}2': (s * .205, .36, .31), f'd{l}3': (s * .20, .09, .36), f't{l}1': (s * .21, .60, -.50), f't{l}2': (s * .235, .36, -.40), f't{l}3': (s * .215, .13, -.62)})
z = []
def pon(h, f): z.append((B[h], f))
pon('cadera', lambda p: smin(elip(p, (0, .73, -.46), (.345, .375, .43)), elip(p, (0, .665, -.10), (.355, .372, .48)), .14))
pon('pecho', lambda p: smin(elip(p, (0, .72, .16), (.325, .355, .42)), elip(p, (0, .73, .40), (.275, .32, .28)), .12))
pon('cuello', lambda p: caps(p, (0, .80, .42), (0, .98, .70), .27, .205))
pon('cabeza', lambda p: smin(smin(elip(p, (0, 1.075, .80), (.205, .200, .27)), caja(p, (0, 1.070, 1.09), (.126, .148, .27), .080, rotx(5)), .10), caja(p, (0, 1.045, 1.275), (.134, .140, .082), .066, rotx(8)), .05))
pon('mandibula', lambda p: smin(caja(p, (0, .888, 1.07), (.092, .050, .215), .045, rotx(4)), elip(p, (0, .92, .86), (.16, .11, .16)), .07))
for l, s in (('I', 1), ('D', -1)):
    pon(f'oreja{l}', lambda p, s=s: elip(p, (s * .146, 1.275, .690), (.043, .056, .025), rotz(s * -22)))
    pon(f'd{l}1', lambda p, s=s: caps(p, (s * .17, .62, .37), (s * .205, .36, .31), .135, .075))
    pon(f'd{l}2', lambda p, s=s: caps(p, (s * .205, .36, .31), (s * .20, .09, .36), .072, .046))
    pon(f'd{l}3', lambda p, s=s: np.minimum.reduce([smin(elip(p, (s * .20, .055, .385), (.058, .045, .07)), caps(p, (s * .20 + d, .045, .40), (s * .20 + d * 2.0, .022, .492 - abs(d) * .7), .024, .017), .018) for d in (-.036, -.013, .013, .036)]))
    pon(f't{l}1', lambda p, s=s: smin(elip(p, (s * .195, .56, -.47), (.155, .26, .235), rotx(-12)), caps(p, (s * .21, .50, -.44), (s * .235, .36, -.40), .14, .098), .06))
    pon(f't{l}2', lambda p, s=s: caps(p, (s * .235, .36, -.41), (s * .215, .13, -.62), .088, .047))
    pon(f't{l}3', lambda p, s=s: np.minimum.reduce([smin(caps(p, (s * .215, .12, -.615), (s * .215, .045, -.53), .046, .044), caps(p, (s * .215 + d * .7, .045, -.52), (s * .215 + d * 1.8, .022, -.41 - abs(d) * .6), .026, .018), .02) for d in (-.034, 0, .034)]))
BL = {0: .1, 1: .12, 2: .12, 3: .09, 4: .025, 5: .022, 6: .022}
def cuerpo(p):
    d = z[0][1](p)
    for h, f in z[1:]: n = [k for k, v in B.items() if v == h][0]; d = smin(d, f(p), BL.get(h, .055 if n[-1] == '1' else .035 if n[-1] == '2' else .022))
    a = np.abs(p[:, 0]); q = np.c_[a, p[:, 1:]]
    d = -smin(-d, elip(q, (.187, 1.176, .900), (.036, .034, .050)), .028)            # cuenca del ojo
    d = -smin(-d, elip(q, (.066, 1.128, 1.352), (.017, .027, .030), rotz(38)), .016)       # narina
    d = -smin(-d, elip(q, (.150, 1.275, .716), (.023, .036, .016), rotz(-22)), .012)       # hueco de la oreja
    d = -smin(-d, caps(q, (0, 1.085, 1.372), (0, .945, 1.345), .007, .009), .014)      # surco del labio
    return d
if __name__ == '__main__':
    P = float(sys.argv[1]) if len(sys.argv) > 1 else .0125; v, n, t = malla(cuerpo, (-.45, -.03, -1.0), (.45, 1.42, 1.45), P); i, w = pesos(v, z, len(B), .030)
    x, y, zz = np.abs(v[:, 0]), v[:, 1], v[:, 2]; S = lambda a, b, q: np.clip((q - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((q - a) / (b - a), 0, 1)); Q = np.c_[x, y, zz]
    ojo = np.exp(-(np.linalg.norm(Q - (.18, 1.176, .900), axis=1) / .056) ** 2); nar = np.exp(-(np.linalg.norm(Q - (.062, 1.125, 1.36), axis=1) / .046) ** 2); hoc = S(1.14, 1.32, zz) * S(.9, 1.0, y); ore = np.exp(-(np.linalg.norm(Q - (.146, 1.285, .70), axis=1) / .066) ** 4); pie = 1 - S(.03, .20, y)
    # largo del pelo: corto en morro y patas, largo en lomo y grupa
    L = .058 * (.55 + .45 * S(.5, 1.0, y)) * (1 - .80 * S(.80, 1.12, zz)) * (1 - .82 * pie) * (1 - .96 * np.maximum.reduce([ojo, nar, .85 * ore])) * (.72 + .28 * S(.2, .45, y)) + .0035 * (1 - np.maximum(ojo, nar))
    # peinado: del morro hacia la grupa y hacia abajo
    c = np.c_[v[:, 0] * .5, -.35 - .55 * S(.45, .9, 1 - y * .7), np.full(len(v), -1.)]; c[:, 1] -= 1.2 * (y < .45); c -= n * np.einsum('ij,ij->i', c, n)[:, None]; c /= np.linalg.norm(c, axis=1, keepdims=True) + 1e-6
    # tono: R oscuro (hocico, patas, orejas) · G claro (vientre, papada, lateral del morro) · B piel desnuda
    osc = np.maximum.reduce([.75 * hoc * S(.95, 1.1, y), .85 * ore, .7 * pie, ojo, nar]); cla = np.maximum(.8 * (1 - S(.36, .62, y)) * (x < .3), .6 * np.exp(-((zz - 1.05) / .2) ** 2) * np.exp(-((y - 1.0) / .09) ** 2)); des = np.maximum.reduce([ojo, nar, .5 * ore, .5 * pie])
    ao = np.clip(sum(np.clip(cuerpo(v + n * h) / h, 0, 1) * q for h, q in ((.03, .2), (.08, .3), (.18, .3), (.35, .2))), 0, 1)
    guarda(os.path.join(os.path.dirname(__file__), '../public/capibara'), dict(huesos=[dict(n=k, p=B[PADRE[k]] if PADRE[k] else -1, j=J[k]) for k in B]), pos=v, nor=n, idx=t.ravel(), hi=i, hw=(w * 255 + .5).astype('u1'), pelo=np.c_[c, L].astype('f4'), tono=(np.c_[osc, cla, des, ao].clip(0, 1) * 255).astype('u1'))
