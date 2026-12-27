"""Geometría propia: Japón dibujado al oeste del antimeridiano, para que la cámara vaya a Colombia cruzando el Pacífico."""
import numpy as np, shapely, shapely.affinity
import geo
def zonas(): return {"JPN_": tuple(shapely.affinity.translate(q, -1.) for q in geo.countries()["JPN"])}
def todo(): return np.zeros((8, 8), np.uint8), np.zeros((8, 8, 4), np.uint8), np.zeros((8, 8, 2), np.float16), (0., 0., 1., 1.)
