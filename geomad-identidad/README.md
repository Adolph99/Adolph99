# Identidad de Geomad (@geomad.mapas)

Lema: «Lo que el mapa no te cuenta». Mapa oscuro con relieve real, un solo color de acento (ámbar `#FFBA42`) y una sola letra (Barlow Condensed SemiBold).

- `foto-perfil.png`: 1080×1080, pensada para el recorte circular.
- `portadas/`: un ejemplo por serie (Esto no son montañas, Te lo creíste, El punto clave), 1080×1920.
- `cierre-ligera.mp4`: cierre de 3 s para revisar (540×960).
- `vista-previa-perfil.jpg`: cómo se ven juntas en la cuadrícula.

## Repetirlo (desde `src/`)

`mundo4.npz` (textura del globo) no está en git. Se genera con `textura.py`, que tarda unos 4 minutos y necesita al lado la carpeta `mapa-realista/` (rama `claude/sleepy-archimedes-l5lifq`; allí está la instalación).

```
python3 globo.py                                  # foto de perfil
python3 portada.py montanas mito punto_clave      # portadas; para otra, añadir una función con su fondo y llamar a texto()
python3 cierre.py ../cierre-final.mp4 1080 60     # cierre en buena calidad
```

`mapa.py` y `densidad.py` hacen los fondos de Ormuz y de la India (también con `mapa-realista/`; el segundo, con el r6 de Kontur en `kontur/` y las carpetas `out/` y `kontur/` creadas).

Datos: NASA Blue Marble (dominio público); relieve, Terrain Tiles de AWS; población, Kontur (CC BY). Nota de piano generada con earshot.
