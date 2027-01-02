# Motores de mapa

Cada carpeta es un motor completo, copiado del último vídeo que lo usó (de ahí que traiga sus escenas y su `README.md`). Para un vídeo nuevo: copiar la carpeta, cambiar `src/escenas.py` y renderizar.

![Un cuadro de cada motor](muestra.jpg)

| Carpeta | Para qué | Origen |
|---|---|---|
| **`plano/`** | **El mapa realista de siempre.** Foto aérea con relieve, países que se levantan, rótulos, barcos 3D. Es el motor más nuevo, con el mar quieto de un solo tono y el relieve mejorado | `costas-inutiles-video` |
| `globo/` | La Tierra redonda, del espacio a una cima en una sola toma, con nubes, nieve y temperatura | `montanas-frio-video` |
| `noche/` | Luces nocturnas reales | `caribe-noche-4-video` |
| `densidad_3d/` | Población en picos («esto no son montañas») | `densidad-america-video` |
| `torres_de_luces/` | Países que se levantan como edificios iluminados | `densidad-top10-video` |
| `tamano_real/` | Mapa plano que se vuelve globo; países que se mueven y enseñan su tamaño real | `tamanos-latam-video` |
| `tierra_por_dentro/` | La Tierra en corte: núcleo, manto, magma, lago de lava | `nucleo-magma-video` |
| `nivel_del_mar/` | El mar a cualquier altura, hielo antiguo | `nivel-del-mar-video` |
| `pangea/` | Continentes que se mueven, de Pangea al futuro | `pangea-video` |
| `planetas/` | Sol, Tierra, Luna, Marte, campo magnético, sistema solar | `escudo-video` |

Globo en three.js, para mezclar con modelos GLB: `codigo/threejs/portacontenedores/src/` (`globe.ts`, `mapa.ts`).

## Instalar

```
apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev
pip install moderngl shapely scipy pillow opencv-python-headless rasterio      # nivel_del_mar: además numba · densidad_3d: h3 · torres_de_luces: pyarrow
```

Los datos se descargan la primera vez a `cache/`, que no va en git.

## Sacar una imagen ya

```
cd plano
python3 src/foto.py peru.jpg -75 -9 24 0                              # lon, lat, ancho en grados, inclinación
LEVANTA=CHL python3 src/foto.py chile.jpg -70 -30 40 30               # un país levantado
FRONTERAS=.6 ESC=2 python3 src/foto.py grande.jpg -61 -22 62 0        # con fronteras, a 2160×3840
```

`COSTA_FINA=1` activa la costa a 10 m en las zonas de `src/costafina.py` (baja unos 3 GB).

## Preparar y ver cuadros de los demás

| Motor | Órdenes | Probado en enero de 2027 |
|---|---|---|
| `plano` | `python3 src/foto.py …` (arriba) | Sí: dos imágenes. La primera vez de una zona tarda 1–5 minutos; luego, segundos |
| `globo` | `python3 src/baja.py && tools/nubes.sh && tools/hojas.sh prueba "3 9" "38 53"` → `out/` | Sí: cuatro cuadros |
| `tamano_real` | `sh src/descarga.sh && python3 src/texturas.py && python3 src/geometria.py && ESC=.3 python3 src/render.py hoja out/h.jpg 2 8 20 40` | Sí: cuatro cuadros |
| `tierra_por_dentro` | `src/baja.sh && (cd src && python3 hornea.py) && python3 src/video.py hoja out/h.jpg 300 5 24 57 80` | Sí: cuatro cuadros |
| `planetas` | `src/baja.sh && (cd src && python3 hornea.py tierra otros montes) && python3 src/video.py hoja out/h.jpg 300 2.5 9 17 30` | Sí: cuatro cuadros |
| `pangea` | `bash tools/datos.sh && python3 src/video.py cache out/h.jpg 2 8 15 20` | Sí: cuatro cuadros |
| `densidad_3d` | `bash tools/datos.sh; for p in src/prep src/paises tools/cifras src/capas src/grupos; do python3 $p.py $PWD/cache; done; python3 src/render.py $PWD/cache hoja out/h.jpg 1 20 60` | Sí: tres cuadros |
| `torres_de_luces` | ver su `README.md`; hay que preparar los once sitios antes de ver nada (unos 10 minutos) | Sí: cuatro cuadros |
| `nivel_del_mar` | `bash tools/datos.sh && python3 src/video.py foto 27,43,58,71 out/h.jpg` (pide unos 10 GB de memoria libre) | Sí: cuatro cuadros |
| `noche` | `python3 src/capas.py base && python3 src/capas.py piramide`, `python3 src/render.py hoja out/h.jpg 3 20 60 120`. Con los parches de cerca de su `README.md`, unos 5 GB | Sí: cuatro cuadros, sin los parches |

Cada orden se lanza dentro de la carpeta del motor, después de `mkdir -p out`.
Van sin las voces ni la música de sus vídeos: para renderizar con sonido hay que poner las nuevas en `public/` (ver el `README.md` de cada uno).
