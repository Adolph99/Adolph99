"""Los países del vídeo: centro del encuadre, ancho, giro y qué islas cuentan. Las cifras están en datos/densidad.json."""
import json, math, os
AQUI = os.path.dirname(os.path.abspath(__file__))
# código: (nombre, lon, lat, km de ancho del encuadre, giro, inclinación, detalle máximo del satélite)
P = {
    "MUS": ("Mauricio", 57.57, -20.28, 98, -18, 56, 11),
    "BRB": ("Barbados", -59.555, 13.175, 52, 20, 56, 12),
    "PSE": ("Palestina", 34.95, 31.86, 270, -8, 54, 10),
    "VAT": ("Ciudad del Vaticano", 12.4522, 41.9036, 2.35, -28, 57, 14),
    "BGD": ("Bangladés", 90.30, 23.75, 1180, -6, 52, 8),
    "MLT": ("Malta", 14.390, 35.935, 74, 24, 56, 12),
    "MDV": ("Maldivas", 73.500, 4.215, 27, -20, 56, 13),
    "BHR": ("Baréin", 50.560, 26.02, 100, 14, 56, 11),
    "SGP": ("Singapur", 103.82, 1.352, 96, -12, 57, 11),
    "MCO": ("Mónaco", 7.4245, 43.7385, 5.0, 38, 58, 14),
    "ESP": ("España", -3.6, 40.0, 3900, 0, 34, 6),
}
km2w = lambda km, lat: km / (40075.017 * math.cos(math.radians(lat)))
def casa(k): n, lo, la, km, b, p, z = P[k]; return lo, la, km2w(km, la), p, b
