"""Inclinación (grados) de la gravedad en la cara del disco cada 5° de distancia al Polo Norte → src/inclinacion.json"""
import json,sys; sys.argv=['x']
src=open('tools/ciudades.py').read().split('rs=')[0]; exec(src)
import numpy as np
o=[round(float(np.degrees(np.arctan2(*campo(min(k*5/180,.995)*R,1400,700,10)))),2) for k in range(37)]; o[0]=0.; json.dump(o,open('src/inclinacion.json','w')); print(o)
