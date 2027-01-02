# Motores de mapa

Cada carpeta es un motor completo, copiado del último vídeo que lo usó (de ahí que traiga sus escenas y su `README.md`). Para un vídeo nuevo: copiar la carpeta, cambiar `src/escenas.py` y renderizar.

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
pip install moderngl shapely scipy pillow opencv-python-headless rasterio      # noche y nivel_del_mar: además numba · densidad_3d: h3 · torres_de_luces: pyarrow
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
@@
Van sin las voces ni la música de sus vídeos: para renderizar con sonido hay que poner las nuevas en `public/` (ver el `README.md` de cada uno).
