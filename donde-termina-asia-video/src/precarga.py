"""Prepara en cache/ las losetas de mapa y los detalles de satélite que usa el vídeo: precarga.py [procesos]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo; from engine import plan; from escenas import CAM, CORTES
def planes(): return [q for a, b in zip(CORTES, CORTES[1:]) for q in plan(CAM, a, b)]
def lista(): return sorted({(z, i % ((256 << z) // 512), j) for q in planes() if q[0] <= 8 for z, i, j in geo.losetas(*q)}) + sorted({q for q in planes() if q[0] > 8})
def una(q):
    geo.cv2.setNumThreads(1)
    if len(q) > 3: geo._level(*q)
    elif not os.path.exists(f"{geo.CACHE}/fino9/{q[0]}_{q[1]}_{q[2]}.npz"): geo.loseta(*q)
    return q
if __name__ == "__main__":
    from multiprocessing import Pool; t = time.time(); L = lista(); print(len(L), "piezas", flush=True)
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as p:
        for n, q in enumerate(p.imap_unordered(una, L)):
            if n % 40 == 39 or len(q) > 3: print(n + 1, q if len(q) > 3 else "", f"{time.time() - t:.0f}s", flush=True)
    print("listo", f"{time.time() - t:.0f}s")
