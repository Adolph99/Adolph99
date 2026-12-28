"""Guion: (clave, frase, pausa después). Sin voz, los tiempos se estiman; con publicar/palabras.json [[palabra, segundo], …] se usan los de la voz."""
import json, os, re
G = [("a1", "El pico más alto de América no es el Aconcagua.", .3), ("a2", "Es este: Bogotá.", .6), ("a3", "Porque esto no son montañas: son personas.", .3), ("a4", "Cuanto más alto, más apretados viven.", .6),
     ("b1", "Y en todo este continente viven solo 13 de cada 100 habitantes del planeta.", .8),
     ("c1", "Mira Canadá: el segundo país más grande del mundo, casi vacío.", .4), ("c2", "Dos de cada tres viven a menos de 100 kilómetros de Estados Unidos.", .7),
     ("d1", "Ahora parte Estados Unidos en dos.", .4), ("d2", "Tres de cada cuatro viven de este lado.", .7),
     ("e1", "En México, la mitad de la gente se aprieta en esta franja.", .4), ("e2", "Son 66 millones: más que en toda Centroamérica.", .7),
     ("f1", "¿Y esta isla? La Española: Haití y República Dominicana.", .4), ("f2", "Aquí viven 23 millones. Más que en todo Chile.", .7),
     ("g1", "En los Andes, la gente vive en las alturas: Bogotá, Quito, La Paz.", .5), ("g2", "Y justo al lado, la Amazonia. Casi nadie.", .4), ("g3", "Ese pico solitario, en plena selva, es Manaus: dos millones de personas.", .7),
     ("h1", "Más de la mitad de Brasil vive pegada al mar.", .6), ("h2", "Y en Argentina, uno de cada tres vive en Buenos Aires y sus alrededores.", .8),
     ("i1", "Ahora súmalos a todos, de Alaska a la Patagonia: mil millones de personas.", .5), ("i2", "¿Te parece mucho? Esta es India.", .5), ("i3", "Ella sola tiene 1400 millones.", 1.0),
     ("j1", "¿Y tú? ¿Vives en un pico o en el vacío?", 2.6)]
VOZ = {"13": "trece", "100": "cien", "66": "sesenta y seis", "23": "veintitrés", "1400": "mil cuatrocientos"}
def hablado(f): return re.sub(r"\d+( %)?", lambda m: VOZ[m.group()], f)
def silabas(w): return max(1, len(re.findall(r"[aeiouáéíóú]+", hablado(w).lower())))
T, F, PAL = {}, {}, []            # inicio y fin de cada frase; palabras con su segundo
J = os.path.join(os.path.dirname(__file__), "../publicar/palabras.json"); voz = json.load(open(J)) if os.path.exists(J) else None
t = .5; k = 0
for c, f, p in G:
    ws = f.replace(" %", "\u00a0%").split(" "); T[c] = t if not voz else voz[k][1]
    for w in ws:
        if voz: t = voz[k][1]; k += 1
        PAL.append((w, t, c)); w2 = w.replace("\u00a0", " "); t += .155 * silabas(w2) + (.28 if w[-1] in ".:?," else .02)
    F[c] = t; t += p
FIN = t
if voz:                           # una frase no puede acabar después de que empiece la siguiente
    for (a, *_), (b, *_) in zip(G, G[1:]): F[a] = min(F[a], T[b] - .05)
if __name__ == "__main__": print("\n\n".join(hablado(f) for _, f, _ in G)); print(FIN)
