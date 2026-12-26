"""Prepara en cache/ las losetas de mapa que usa el vídeo: precarga.py [procesos]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo; from engine import plan; from escenas import CAM, CORTES
from concurrent.futures import ProcessPoolExecutor, as_completed; import multiprocessing as mp
def nivel(q): geo.level(*q); return q
def una(q): geo.cv2.setNumThreads(1); geo.loseta(*q); return q
if __name__ == "__main__":
    t = time.time(); n = int(sys.argv[1]) if len(sys.argv) > 1 else 4; Q = sorted({tuple(q) for a, b in zip(CORTES, CORTES[1:]) for q in plan(CAM, a, b)}); A = sorted({(z, i % ((256 << z) // 512), j) for q in Q if q[0] <= 8 for z, i, j in geo.losetas(*q)}); A = [q for q in A if not os.path.exists(f"{geo.CACHE}/fino9/{q[0]}_{q[1]}_{q[2]}.npz")]; print(len(A), "losetas", flush=True)
    with ProcessPoolExecutor(n) as p: list(p.map(una, A))
    print(f"{time.time() - t:.0f}s", flush=True); B = [q for q in Q if q[0] > 8]; Mp = lambda q: (q[3] - q[1]) * (q[4] - q[2]) / 1e6; print(len(B), "niveles", [(q[0], round(Mp(q))) for q in B], flush=True)
    for k, C in ((3, [q for q in B if Mp(q) <= 14]), (1, [q for q in B if Mp(q) > 14])):
        with ProcessPoolExecutor(k, max_tasks_per_child=1, mp_context=mp.get_context("spawn")) as p:
            for f in as_completed([p.submit(nivel, q) for q in C]): f.result()
    print("listo", f"{time.time() - t:.0f}s")
