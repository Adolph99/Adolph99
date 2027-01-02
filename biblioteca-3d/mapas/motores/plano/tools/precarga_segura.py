"""Prepara las losetas que falten, cada pieza cercana en un proceso propio: si uno muere por memoria o por la red, se repite. ESC=1 python3 tools/precarga_segura.py"""
import sys, os, subprocess, hashlib, time; sys.path.insert(0, "src")
import precarga as P, costafina; C = P.geo.CACHE
def hecha(q):
    if len(q) == 3: return os.path.exists(f"{C}/fino9/{q[0]}_{q[1]}_{q[2]}.npz")
    z, a, b, c, d = q; return os.path.exists(f"{C}/lev/" + hashlib.md5(f"v{(28 if costafina.toca(z, a, b, c, d) else 23 if z > 11 else 22)} {z} {a} {b} {c} {d}".encode()).hexdigest()[:16] + ".npz")
if __name__ == "__main__":
    if len(sys.argv) > 1: [P.una(tuple(map(int, q.split(",")))) for q in sys.argv[1:]]; sys.exit()
    t = time.time()
    for vuelta in range(4):
        F = [q for q in P.lista() if not hecha(q)]; L = [[",".join(map(str, q))] for q in F if len(q) > 3]; G = [",".join(map(str, q)) for q in F if len(q) == 3]; L = [G[i:i + 30] for i in range(0, len(G), 30)] + L; print("vuelta", vuelta, "faltan", len(F), flush=True)
        if not F: sys.exit()
        n = 3 if G else 1; act = []
        while L or act:
            act = [p for p in act if p.poll() is None]; cerca = L and L[0][0].count(",") > 2
            if L and len(act) < (1 if cerca else 3): act.append(subprocess.Popen([sys.executable, __file__, *L.pop(0)], stderr=subprocess.DEVNULL)); print(len(L), "grupos por lanzar", f"{time.time() - t:.0f}s", flush=True)
            time.sleep(.5)
    sys.exit(1)
