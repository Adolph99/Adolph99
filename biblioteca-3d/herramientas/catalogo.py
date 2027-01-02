"""Une las miniaturas en hojas con su nombre y escribe CATALOGO.md (Pillow).  Antes: node herramientas/miniaturas.mjs"""
import os, sys, glob, math, json; from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); S = sys.argv[1] if len(sys.argv) > 1 else R + "/miniaturas"
def hoja(fs, sal, an=300, cols=6):
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15); n = math.ceil(len(fs) / cols); h = Image.new("RGB", (cols * an, n * (an + 30)), (24, 28, 33)); d = ImageDraw.Draw(h)
    for i, p in enumerate(fs): x, y = i % cols * an, i // cols * (an + 30); h.paste(Image.open(p).convert("RGB").resize((an - 4, an - 4), Image.LANCZOS), (x + 2, y + 2)); d.text((x + an / 2, y + an + 13), os.path.basename(p)[:-4], (235, 238, 240), f, "mm")
    h.save(sal, quality=88); print(sal, len(fs))
def md():
    """tabla con lo que midió miniaturas.mjs; un modelo sin ficha sale avisado"""
    from fichas import FICHAS
    D = {}; [D.update(json.load(open(f))) for f in sorted(glob.glob(R + "/out/datos_*.json"), key=os.path.getmtime)]; D = {k: v for k, v in D.items() if os.path.exists(f"{R}/{k}")}
    n = lambda v: f"{v:.3g}".replace(".", ",") if v < 1000 else f"{v:.0f}"; o = ["# Catálogo", "", "Medidas: ancho × alto × fondo, en metros salvo los barcos marcados con «≈1», que miden más o menos 1 de largo y se escalan al usarlos.", ""]; g = None
    for k in sorted(D, key=lambda k: (not k.startswith("modelos"), not k.startswith("pers"), k)):
        d, nom = os.path.split(k); b = nom.rsplit(".", 1)[0]
        if d != g: g = d; o += ["", f"## {d}/", "", "| | Archivo | Qué es | Medidas | Triángulos | Peso | Animaciones | Sale de |", "|---|---|---|---|---|---|---|---|"]
        q, v = D[k], FICHAS.get(b, ("**sin ficha en herramientas/fichas.py**", "")); u = " (≈1)" if d.endswith("barcos") and max(q["tam"]) < 2 else ""
        o.append(f"| <img src='miniaturas/{d}/{b}.jpg' width=110> | `{nom}` | {v[0]} | {' × '.join(map(n, q['tam']))}{u} | {q['tri']:,} | {n(q['kb'] / 1024) + ' MB' if q['kb'] > 1023 else str(q['kb']) + ' KB'} | {', '.join(c.split(':')[0] for c in q['clips']) or '—'} | `{v[1]}` |".replace(f"{q['tri']:,}", f"{q['tri']:,}".replace(",", ".")))
    open(R + "/CATALOGO.md", "w").write("\n".join(o) + "\n"); print("CATALOGO.md", len(D), "modelos;", [k for k in D if os.path.basename(k).rsplit(".", 1)[0] not in FICHAS])
if __name__ == "__main__":
    M = lambda c: sorted(glob.glob(f"{R}/miniaturas/{c}/**/*.jpg", recursive=True)); hoja(M("modelos") + M("personajes"), S + "/catalogo_modelos.jpg"); hoja(M("escenarios"), S + "/catalogo_escenarios.jpg", 360, 5); md()
