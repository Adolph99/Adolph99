"""Mallas hechas en Python (codigo/mallas/) -> GLB. Uso: python3 herramientas/exporta_mallas.py   (pip install numpy pygltflib)
Los colores van por vértice; lo que en el vídeo era una luz encendida sale como material emisivo. glTF usa Y hacia arriba, así que se gira desde Z."""
import os, sys, types, numpy as np, pygltflib as G
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, f"{R}/codigo/mallas")
for m in ("geo", "moderngl", "cv2"):      # solo hacen falta para dibujar en el mapa, no para la forma
    sys.modules.setdefault(m, types.ModuleType(m))
lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.clip(c, 0, 1) + .055) / 1.055) ** 2.4)
def glb(sal, piezas, escala=1., dobles=True):
    """piezas = [(nombre, pos, nor, color rgb como se ve en pantalla, metal, rugosidad, emite)]"""
    g = G.GLTF2(scene=0, scenes=[G.Scene(nodes=[])], asset=G.Asset(version="2.0", generator="biblioteca-3d")); b = b""
    def acc(a, tipo, comp, des=None, lim=False):
        nonlocal b; d = a.tobytes(); g.bufferViews.append(G.BufferView(buffer=0, byteOffset=len(b), byteLength=len(d), target=des)); b += d + b"\0" * (-len(d) % 4)
        g.accessors.append(G.Accessor(bufferView=len(g.bufferViews) - 1, componentType=comp, count=len(a), type=tipo, max=a.max(0).tolist() if lim else None, min=a.min(0).tolist() if lim else None)); return len(g.accessors) - 1
    for nom, p, n, c, me, ru, em in piezas:
        gi = lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1)
        d = np.concatenate([gi(p) * escala, gi(n), lin(np.asarray(c, "f8"))], 1).astype("f4"); _, ix, iv = np.unique(np.round(d, 5), axis=0, return_index=True, return_inverse=True); d = d[ix]; nn = d[:, 3:6]; nn = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        iv = iv.reshape(-1).astype("u4"); t = iv.reshape(-1, 3); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        v = d[:, :3]; f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); mal = (f * (nn[t].sum(1))).sum(1) < 0; t[mal] = t[mal][:, ::-1]      # caras hacia fuera, según la normal
        at = G.Attributes(POSITION=acc(v.copy(), "VEC3", 5126, 34962, True), NORMAL=acc(nn.astype("f4"), "VEC3", 5126, 34962), COLOR_0=acc(d[:, 6:9].copy(), "VEC3", 5126, 34962)); i = acc(t.reshape(-1).astype("u4"), "SCALAR", 5125, 34963)
        col = lin(np.asarray(c, "f8").mean(0)).tolist()
        g.materials.append(G.Material(name=nom, doubleSided=dobles, pbrMetallicRoughness=G.PbrMetallicRoughness(baseColorFactor=[1, 1, 1, 1], metallicFactor=me, roughnessFactor=ru), emissiveFactor=col if em else [0, 0, 0])); g.meshes.append(G.Mesh(name=nom, primitives=[G.Primitive(attributes=at, indices=i, material=len(g.materials) - 1)])); g.nodes.append(G.Node(name=nom, mesh=len(g.meshes) - 1)); g.scenes[0].nodes.append(len(g.nodes) - 1)
    g.buffers = [G.Buffer(byteLength=len(b))]; g.set_binary_blob(b); os.makedirs(os.path.dirname(sal), exist_ok=True); g.save_binary(sal); print(f"{os.path.relpath(sal, R)}: {sum(len(q[1]) for q in piezas) // 3} triángulos, {os.path.getsize(sal) // 1024} KB")
def pintada(a, nom, me=.05, ru=.6):
    """malla con color por vértice -> cuerpo + luces encendidas (color por encima de 1)"""
    l = a[:, 6:9].max(1) > 1; r = [(nom, a[~l, :3], a[~l, 3:6], a[~l, 6:9], me, ru, False)]
    if l.any(): r.append((nom + "_luces", a[l, :3], a[l, 3:6], a[l, 6:9] / a[l, 6:9].max(1, keepdims=True), 0., .5, True))
    return r
if __name__ == "__main__":
    M = f"{R}/modelos"; import barcos_petrodolar as P, barcos_costas as K, nao, oro_barriles as O, burj_khalifa as U
    gira = lambda a: np.concatenate([np.stack([a[:, 1], -a[:, 0], a[:, 2]], 1), np.stack([a[:, 4], -a[:, 3], a[:, 5]], 1), a[:, 6:]], 1)      # proa de +y a +x, como los demás
    for n in ("petrolero", "contenedores", "transatlantico"): glb(f"{M}/barcos/{n}.glb", pintada(getattr(P, n)(), n))
    glb(f"{M}/barcos/avion_de_carga.glb", pintada(P.avion() - np.array([0, 0, .2] + [0] * 7), "avion"))
    for n, k in (("carguero_sencillo", "carga"), ("rompehielos", "rompe"), ("pesquero_varado", "oxi")): glb(f"{M}/barcos/{n}.glb", pintada(gira(K._malla(*K.TIPOS[k], k)), n, .05, .9 if k == "oxi" else .6))
    glb(f"{M}/barcos/nao_siglo_xv.glb", pintada(nao.malla(), "nao", 0., .8))
    b = U.malla(); glb(f"{M}/edificios/burj_khalifa.glb", [("burj", b[:, :3], b[:, 3:6], np.tile([.62, .70, .78], (len(b), 1)), .6, .3, False)])
    L, T = O._lingotes(), O._barriles(); oro = lambda a: np.array([1., .78, .36]) * np.clip(a[:, 6:9], 0, 1)
    glb(f"{M}/objetos/lingotes_pila.glb", [(f"lingote_{i:02d}", a[:, :3], a[:, 3:6], oro(a), 1., .28, False) for i, a in enumerate(L)]); a = O._centra(L[0]); glb(f"{M}/objetos/lingote.glb", [("lingote", a[:, :3], a[:, 3:6], oro(a), 1., .28, False)])
    glb(f"{M}/objetos/barriles_pila.glb", [(f"barril_{i:02d}", a[:, :3], a[:, 3:6], a[:, 6:9], .35, .45, False) for i, a in enumerate(T)]); a = O._centra(T[0]); glb(f"{M}/objetos/barril.glb", [("barril", a[:, :3], a[:, 3:6], a[:, 6:9], .35, .45, False)])
