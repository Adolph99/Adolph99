"""Guion: (clave, frase, pausa después). Sin voz, los tiempos se estiman; con publicar/palabras.json [[palabra, segundo], …] se usan los de la voz."""
import json, os, re
G = [("a1", "El pico más alto de América no es el Aconcagua.", .3), ("a2", "Es este: Bogotá.", .6), ("a3", "Porque esto no son montañas: son personas.", .3), ("a4", "Cuanto más alto, más apretados viven.", .6),
     ("b1", "Y mira esto: la mitad de América vive solo aquí, en menos del 1 % del suelo.", .9),
     ("c1", "Esto es Nunavut, en Canadá: tan grande como México. Y toda su gente cabe en un estadio de fútbol.", .6), ("c2", "¿Dónde están los demás? Seis de cada diez canadienses viven más al sur que Seattle.", .7),
     ("d1", "Entre Boston y Washington se aprietan casi 48 millones: más que en todo Canadá.", .7),
     ("e1", "En México, la mitad de la gente vive en esta franja. Son más que en toda Centroamérica.", .7),
     ("f1", "Y esta isla, La Española, tiene más habitantes que todo Chile.", .7),
     ("g1", "Este pico está en pleno desierto: es Lima. Ahí vive uno de cada tres peruanos.", .7),
     ("h1", "¿Y estas líneas en la Amazonia? Son ríos: la gente vive pegada a sus orillas.", .5), ("h2", "Ese pico solitario, en plena selva, es Manaus: dos millones de personas.", .7),
     ("k1", "Más de la mitad de Paraguay es esto: el Chaco. Y ahí viven menos de 4 de cada 100 paraguayos.", .8),
     ("i1", "Ahora súmalos a todos, de Alaska a la Patagonia: mil millones de personas.", .5), ("i2", "¿Te parece mucho? Esta es India.", .5), ("i3", "Ella sola tiene 1400 millones.", 1.0),
     ("j1", "¿Y tú? ¿Vives en un pico o en el vacío?", 2.6)]
VOZ = {"1 %": "uno por ciento", "48": "cuarenta y ocho", "4": "cuatro", "100": "cien", "1400": "mil cuatrocientos"}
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
    H = dict(F)                  # H: fin real de la voz; F: lo resaltado aguanta durante la pausa, hasta que la cámara sale
    for (a, *_), (b, *_) in zip(G, G[1:]): F[a] = min(max(F[a], T[b] - .6), T[b] - .05)
else: H = dict(F)
if __name__ == "__main__": print("\n\n".join(hablado(f) for _, f, _ in G)); print(FIN)
