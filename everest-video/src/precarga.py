"""Prepara en cache/fino9 las losetas de mapa que usa el vídeo: precarga.py [procesos]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo; from engine import plan; from escenas import CAM, CORTES, MARTE
def lista(): return sorted({(z, i % ((256 << z) // 512), j) for a, b in zip(CORTES, CORTES[1:]) for q in plan(CAM, a, b) if q[0] <= 8 for z, i, j in geo.losetas(*q)})
def nivel(q): c, h = geo.level(*q); return q
def una(q): geo.cv2.setNumThreads(1); geo.loseta(*q); return q
if __name__ == "__main__":
    from multiprocessing import Pool; t = time.time(); L = [q for q in lista() if not os.path.exists(f"{geo.CACHE}/fino9/{q[0]}_{q[1]}_{q[2]}.npz")]; print(len(L), "losetas", flush=True)
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as p:
        for n, q in enumerate(p.imap_unordered(una, L)):
            if n % 40 == 39: print(n + 1, f"{time.time() - t:.0f}s", flush=True)
    # niveles de cerca: cada uno pide varios GB, así que de dos en dos y en un proceso nuevo cada vez
    Q = sorted({tuple(q) for a, b in zip(CORTES, CORTES[1:]) if not (MARTE[0] < a and b < MARTE[1]) for q in plan(CAM, a, b) if q[0] > 8}); print(len(Q), "niveles", flush=True)
    mp = lambda q: (q[3] - q[1]) * (q[4] - q[2]) / 1e6
    from concurrent.futures import ProcessPoolExecutor, as_completed      # si un proceso muere por memoria, avisa en vez de quedarse esperando
    for k, L in ((2, [q for q in Q if mp(q) <= 25]), (1, [q for q in Q if mp(q) > 25])):      # los más grandes, de uno en uno
        with ProcessPoolExecutor(k, max_tasks_per_child=1, mp_context=__import__("multiprocessing").get_context("spawn")) as p:
            for n, f in enumerate(as_completed([p.submit(nivel, q) for q in L])): print(n + 1, f.result(), f"{time.time() - t:.0f}s", flush=True)
    print("listo", f"{time.time() - t:.0f}s")
