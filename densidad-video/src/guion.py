"""Guion: (clave, frase, pausa después). Sin voz, los tiempos se estiman; con publicar/palabras.json [[palabra, segundo], …] se usan los de la voz."""
import json, os, re
G = [("a1", "Esto no son montañas.", .35), ("a2", "Son personas.", .5), ("a3", "Cada pico es un lugar lleno de gente: cuanto más alto, más apretados viven.", .5),
     ("b1", "En este mapa viven 86 de cada 100 habitantes del planeta.", .8),
     ("c1", "Mira Egipto.", .4), ("c2", "El 95 % de su gente vive en el 4 % del territorio, casi toda junto al Nilo.", .5), ("c3", "Al lado está el Sáhara. Y ahí, casi nadie.", .7),
     ("d1", "Más al sur, las ciudades se pegan a la costa.", .3), ("d2", "Entre Abiyán y Lagos viven unos 65 millones de personas.", .7),
     ("e1", "Europa es distinta: muchas ciudades repartidas y pocos picos altos.", .7),
     ("f1", "¿Y esta fila que cruza Rusia? Sigue la ruta del tren Transiberiano.", .5), ("f2", "En el país más grande del mundo viven 144 millones de personas.", .8),
     ("g1", "Ahora mira esta isla: Java, en Indonesia.", .4), ("g2", "Aquí viven 153 millones.", .3), ("g3", "Más que en toda Rusia.", .8),
     ("h1", "Y este muro es la llanura del Ganges: más de 700 millones de personas.", .4), ("h2", "Justo detrás, el Himalaya y el Tíbet, casi vacíos.", .8),
     ("i1", "Ahora traza un círculo de 3500 kilómetros de radio.", .5), ("i2", "Dentro vive más de la mitad de la humanidad.", .5), ("i3", "Más gente que en todo el resto del mundo.", .9),
     ("j1", "¿Hacemos el mapa de América?", 2.6)]
VOZ = {"86": "ochenta y seis", "100": "cien", "95 %": "noventa y cinco por ciento", "4 %": "cuatro por ciento", "65": "sesenta y cinco", "144": "ciento cuarenta y cuatro", "153": "ciento cincuenta y tres", "700": "setecientos", "3500": "tres mil quinientos"}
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
