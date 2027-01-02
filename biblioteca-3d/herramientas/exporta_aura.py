"""Capibara (con esqueleto) y caimán de codigo/aura -> GLB.  python herramientas/exporta_aura.py   (numpy, scipy, pygltflib)
En el vídeo el pelo son capas dibujadas con un sombreador; aquí se cambia por mechones planos."""
import os, json, numpy as np, pygltflib as G
from scipy.spatial import cKDTree
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); A = f"{R}/codigo/aura/public"
def lee(n):
    j = json.load(open(f"{A}/{n}.json")); b = open(f"{A}/{n}.bin", "rb").read(); return {k: np.frombuffer(b, "<" + p["t"], p["n"], p["o"]).reshape(-1, p["s"]).copy() for k, p in j["partes"].items()}, j.get("huesos")
def glb(sal, piezas, huesos=None):
    """piezas = [(nombre, pos, nor, idx, color lineal, rugosidad, huesos 4, pesos 4)]"""
    g = G.GLTF2(scene=0, scenes=[G.Scene(nodes=[])], asset=G.Asset(version="2.0", generator="biblioteca-3d")); b = b""
    def acc(a, tipo, comp, des=None, lim=False, norm=False):
        nonlocal b; d = a.tobytes(); g.bufferViews.append(G.BufferView(buffer=0, byteOffset=len(b), byteLength=len(d), target=des)); b += d + b"\0" * (-len(d) % 4)
        g.accessors.append(G.Accessor(bufferView=len(g.bufferViews) - 1, componentType=comp, normalized=norm, count=len(a), type=tipo, max=a.max(0).tolist() if lim else None, min=a.min(0).tolist() if lim else None)); return len(g.accessors) - 1
    sk = None
    if huesos:
        for h in huesos: p = huesos[h["p"]]["j"] if h["p"] >= 0 else [0, 0, 0]; g.nodes.append(G.Node(name=h["n"], translation=(np.array(h["j"]) - p).tolist(), children=[i for i, q in enumerate(huesos) if q["p"] >= 0 and huesos[q["p"]] is h]))
        ib = np.tile(np.eye(4, dtype="f4"), (len(huesos), 1, 1)); ib[:, 3, :3] = [[-c for c in h["j"]] for h in huesos]; g.skins.append(G.Skin(joints=list(range(len(huesos))), inverseBindMatrices=acc(ib.reshape(-1, 16), "MAT4", 5126), skeleton=0)); sk = 0; g.scenes[0].nodes.append(0)
    for nom, p, n, t, c, ru, hi, hw in piezas:
        at = G.Attributes(POSITION=acc(p.astype("f4"), "VEC3", 5126, 34962, True), NORMAL=acc(n.astype("f4"), "VEC3", 5126, 34962), COLOR_0=acc((np.c_[np.clip(c, 0, 1), np.ones(len(c))] * 65535).astype("u2"), "VEC4", 5123, 34962, norm=True))
        if huesos: w = hw.astype("f4"); w /= w.sum(1, keepdims=True); at.JOINTS_0 = acc(hi.astype("u1"), "VEC4", 5121, 34962); at.WEIGHTS_0 = acc(w, "VEC4", 5126, 34962)
        g.materials.append(G.Material(name=nom, doubleSided=True, pbrMetallicRoughness=G.PbrMetallicRoughness(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=ru))); g.meshes.append(G.Mesh(name=nom, primitives=[G.Primitive(attributes=at, indices=acc(t.reshape(-1).astype("u4"), "SCALAR", 5125, 34963), material=len(g.materials) - 1)]))
        g.nodes.append(G.Node(name=nom, mesh=len(g.meshes) - 1, skin=sk)); g.scenes[0].nodes.append(len(g.nodes) - 1)
    g.buffers = [G.Buffer(byteLength=len(b))]; g.set_binary_blob(b); os.makedirs(os.path.dirname(sal), exist_ok=True); g.save_binary(sal); print(f"{os.path.relpath(sal, R)}: {sum(len(q[3].reshape(-1)) for q in piezas) // 3} triángulos, {os.path.getsize(sal) // 1024} KB")
def esfera(c, r, n=24):
    u, v = np.meshgrid(np.linspace(0, np.pi, n + 1), np.linspace(0, 2 * np.pi, 2 * n + 1), indexing="ij"); s = np.stack([np.sin(u) * np.cos(v), np.cos(u), np.sin(u) * np.sin(v)], -1).reshape(-1, 3); k = 2 * n + 1
    return s * r + c, s, np.array([q for i in range(n) for j in range(2 * n) for q in ((i * k + j, i * k + j + 1, (i + 1) * k + j), ((i + 1) * k + j, i * k + j + 1, (i + 1) * k + j + 1))])
mez = lambda a, b, k: a + (b - a) * k[:, None]
def capibara(n=26000):
    d, H = lee("capibara"); P, N, K, hi, hw = d["pos"], d["nor"], d["tono"] / 255., d["hi"], d["hw"]; rg = np.random.default_rng(1); a, b = np.array([.070, .028, .012]), np.array([.33, .150, .058])
    def color(K, q, s): c = mez(a[None], b[None], np.clip(s * .70 + .18 + q, 0, 1)); c = mez(c, a[None] * [.30, .27, .27], K[:, 0] * .85); c = mez(c, b[None] * [1.15, 1.12, 1.05], K[:, 1] * .5); c = mez(c, np.array([[.035, .026, .026]]), K[:, 2] * .75); return c * (.45 + .55 * K[:, 3:4]) * 1.5
    L = d["pelo"][:, 3]; C = d["pelo"][:, :3]; T = d["idx"].reshape(-1, 3); ar = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1); cerca = np.linalg.norm(np.abs(P[T[:, 0]] - 0) - [.18, 1.18, .905], axis=1) < .045
    ar = ar * (L[T[:, 0]] > .006) * ~cerca; i = T[rg.choice(len(T), n, p=ar / ar.sum()), 0]; w = rg.normal(size=(n, 3)) * .16; l = L[i][:, None] * 1.15 * (.7 + .6 * rg.random((n, 1))); x0 = P[i] + rg.normal(size=(n, 3)) * .003
    d1 = N[i] * .55 + C[i] * .9 + w; d1 /= np.linalg.norm(d1, axis=1, keepdims=True); d2 = N[i] * .18 + C[i] * 1.1 + w; d2 /= np.linalg.norm(d2, axis=1, keepdims=True); x1 = x0 + d1 * l * .5; x2 = x1 + d2 * l * .55; z = np.cross(d1, N[i]); z /= np.linalg.norm(z, axis=1, keepdims=True) + 1e-9; an = .0025 * (.7 + .6 * rg.random((n, 1)))
    V = np.stack([x0 - z * an, x0 + z * an, x1 - z * an * .9, x1 + z * an * .9, x2], 1).reshape(-1, 3); k = np.arange(n)[:, None] * 5; F = np.concatenate([k + [0, 1, 3], k + [0, 3, 2], k + [2, 3, 4]]); q = (rg.random(n) - .5) * .5; cc = np.stack([color(K[i], q, s) for s in (.0, .0, .45, .45, .95)], 1).reshape(-1, 3); r5 = lambda a: np.repeat(a[i], 5, 0)
    pz = [("piel", P, N, T, color(K, 0 * K[:, 0], .15), .8, hi, hw), ("pelo", V, r5(N), F, cc, .65, r5(hi), r5(hw))]; cab = [h["n"] for h in H].index("cabeza")
    for s, l_ in ((1, "ojo_izq"), (-1, "ojo_der")): v, m, t = esfera(np.array([s * .169, 1.184, .912]), .0425); pz.append((l_, v, m, t, np.tile([.012, .006, .004], (len(v), 1)), .08, np.tile([cab, 0, 0, 0], (len(v), 1)), np.tile([1, 0, 0, 0], (len(v), 1))))
    glb(f"{R}/modelos/animales/capibara.glb", pz, H); v, m, t = esfera(np.zeros(3), .088); glb(f"{R}/modelos/objetos/naranja.glb", [("naranja", v, m, t, np.tile([.85, .22, .01], (len(v), 1)), .45, None, None)])
def caiman():
    d, _ = lee("caiman"); K = d["tono"] / 255.; P, N, T = d["pos"], d["nor"], d["idx"].reshape(-1, 3)
    c = mez(np.array([[.17, .15, .10]]), np.array([[.055, .064, .036]]), np.clip((N[:, 1] + .2 * P[:, 1] + .35) / .5, 0, 1)); c = mez(c, np.array([[.42, .12, .10]]), K[:, 0]); c = mez(c, mez(np.array([[.45, .33, .16]]), np.array([[.85, .78, .62]]), K[:, 2]), K[:, 1])
    ojo = np.linalg.norm(np.c_[np.abs(P[:, 0]), P[:, 1:]] - [.325, .465, .17], axis=1) < .072; c[ojo] = [.75, .42, .03]; c[ojo & (np.abs(P[:, 2] - .165) < .012)] = .004; c = c * 1.5
    u = d["hue"][:, 0]; m = u[T].max(1) > 1.5; pz = []      # dos piezas: la mandíbula se abre girando alrededor de (0, .12, -.12)
    for nom, s in (("cuerpo", ~m), ("mandibula", m)): t = T[s]; q, iv = np.unique(t, return_inverse=True); pz.append((nom, P[q], N[q], iv.reshape(-1, 3), c[q], .45, None, None))
    glb(f"{R}/modelos/animales/caiman.glb", pz)
if __name__ == "__main__": capibara(); caiman()
