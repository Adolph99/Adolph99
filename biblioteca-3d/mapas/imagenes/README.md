# Mapas ya hechos

| Archivo | Qué es | Encuadre |
|---|---|---|
| `mundo/mundo_8k.jpg` | Mundo con relieve y fondo marino, 8192×3868 | no llega a los polos (de 85° N a 85° S) |
| `mundo/mundo8.jpg` | Mundo entero 2:1, 8192×4096: sirve tal cual para una esfera | 180° O–180° E, 90° N–90° S |
| `mundo/seco.jpg` | Mundo sin agua | 2:1 |
| `mundo/tierra_dia_2k.jpg`, `noche/tierra_noche_2k.jpg` | Tierra de día y de noche, ligeras | 2:1 |
| `mundo/climas_koppen.png` | Climas de Köppen, 12960×6480. Cada píxel es un número de clase, por eso se ve casi negro (paquete `kgcpy`) | 2:1 |
| `zonas/america_del_sur.jpg` | América del Sur, estilo foto aérea, 2160×3840 | vertical, limpia |
| `zonas/indico.jpg` | Del mar Rojo a Australia | 44–156° E, 36° S–36° N |
| `zonas/ny.jpg` | Este de Estados Unidos | 90–58° O, 30–50° N |
| `zonas/monte.jpg` | Montes submarinos Emperador, en el Pacífico | 157–180° E, 30–52° N |
| `zonas/placas.jpg` | África, Asia y Oceanía | 20° O–156° E, 62° S–62° N |
| `zonas/ormuz.jpg` | Estrecho de Ormuz | vertical |
| `zonas/globo_latam.png` | Mundo plano con los países de América Latina pintados con su bandera, para poner en una esfera | 2:1 |
| `zonas/densidad-*.{jpg,png}` | Población en picos 3D: India, Eurasia y África | |
| `noche/{america-central,norteamerica}.jpg` | Luces reales de noche, 2160×3840 | vertical |
| `antiguos/mapa_antiguo.jpg` | Mapa de estilo antiguo, dibujo propio | |
| `panama/` | Canal de Panamá en cinco escalas, con su relieve (`_h`) | |
| `relieve_y_mascaras/` | `*_h.bin`: alturas en metros (int16) de los mapas del mismo nombre; `*_m.png`: tierra y mar; `geoide.bin`: geoide EGM96; `contornos.json`, `paises.json`: costas y países | cómo leerlos: `codigo/threejs/portacontenedores/src/datos.ts` |
| `banderas/iso2/`, `banderas/iso3/` | 34 y 41 banderas en PNG (código de dos o tres letras) | |

Para otra zona u otro encuadre, sacarla con `mapas/motores/plano`.
