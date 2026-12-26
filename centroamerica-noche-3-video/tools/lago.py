"""orilla del lago de Nicaragua y sus islas sacadas de la foto de Sentinel-2 (agua = infrarrojo bajo) -> datos/trazos.json"""
import sys, os, json; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, R + "/src")
import geo, numpy as np, cv2
z = 11; N = 256 << z; x0, y0, x1, y1 = [int(v) for v in (geo.mx(-86.05) * N, geo.my(12.2) * N, geo.mx(-84.68) * N, geo.my(10.95) * N)]
r, ok = geo.s2(z, x0, y0, x1, y1); g, n = r[..., 1], r[..., 3]; w = ((g - n) / (g + n + 1) > -.02) & (ok > .5) | (n < 900) & (ok > .5); w = cv2.medianBlur(w.astype(np.uint8) * 255, 5); w = cv2.morphologyEx(w, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
k, l, st, _ = cv2.connectedComponentsWithStats(w, connectivity=4); c = l[int((geo.my(11.4) * N) - y0), int((geo.mx(-85.3) * N) - x0)]; m = (l == c).astype(np.uint8) * 255; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); cv2.imwrite(sys.argv[1], cv2.resize(m, None, fx=.5, fy=.5))
C, H = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); ext = max((i for i in range(len(C)) if H[0][i][3] < 0), key=lambda i: cv2.contourArea(C[i])); S = [C[ext]] + [C[i] for i in range(len(C)) if H[0][i][3] == ext and cv2.contourArea(C[i]) > 60]
out = []
for q in S: q = cv2.approxPolyDP(q, .8, True)[:, 0].astype(float); lo, la = geo.inv((q[:, 0] + .5 + x0) / N, (q[:, 1] + .5 + y0) / N); out.append([[round(float(a), 5), round(float(b), 5)] for a, b in zip(lo, la)])
D = json.load(open(R + "/datos/trazos.json")); D["lago"] = out; json.dump(D, open(R + "/datos/trazos.json", "w"), ensure_ascii=False); print(len(out), [len(q) for q in out][:12], "componente", c, st[c])
