"""Luz por km² de cada país del Caribe (NASA Black Marble 2016) y brillo del golfo de Campeche."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import numpy as np, cv2, geo, capas as C
def main():
    P = geo.countries(); Z = 8; N = 256 << Z; T = {}
    for c in "CUB JAM HTI DOM PRI BHS TTO".split():
        if c not in P: print(c, "no está"); continue
        g = P[c][0]; a, b, e, d = g.bounds; x0, y0, x1, y1 = int(a * N) - 2, int(b * N) - 2, int(e * N) + 3, int(d * N) + 3; L = C.luces(C.bm(Z, x0, y0, x1, y1)); m = np.zeros(L.shape, np.uint8)
        for q in getattr(g, "geoms", [g]): cv2.fillPoly(m, [np.round((np.array(q.exterior.coords)[:, :2] * N - [x0, y0])).astype(np.int32)], 1)
        lat = geo.inv(0, (np.arange(y0, y1) + .5) / N)[1]; km = (40075 / N * np.cos(np.radians(lat)))[:, None] ** 2 * np.ones(L.shape); A = (km * m).sum(); S = (L * km * m).sum(); T[c] = (A, S); print(f"{c} {A:9.0f} km²  luz {S:8.0f}  luz/km² {S / A:.3f}  zona con luz {((L > .15) * km * m).sum() / A:.0%}")
    h, d = T["HTI"], T["DOM"]; print("Haití:", f"{h[0] / (h[0] + d[0]):.0%} de la superficie, {h[1] / (h[1] + d[1]):.0%} de la luz")
    b = C.caja(-94, 21, -90, 18, 8, 256); I = C.bm(8, *b); cv2.imwrite(sys.argv[1], cv2.resize(I[..., ::-1], None, fx=1.5, fy=1.5)); print("Campeche", geo.inv(b[0] / N, b[1] / N), geo.inv(b[2] / N, b[3] / N))

if __name__ == "__main__": main()
