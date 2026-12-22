# El mar no es plano
Reel vertical (1080×1920, 30 fps, ~92 s) sobre por qué el mar está más alto en unos sitios que en otros. Estilo del canal ge0map: **siempre mapas vistos desde arriba**, con acercamientos, relieve real; el 3D (cortes, columnas de agua) sale del propio mapa y solo para explicar. Sin personajes ni maquetas; lo único modelado es el barco.

Tono de documental: un solo sol bajo y cálido (`src/luz.ts`), sombras reales del relieve, calima y desenfoque de cámara. Texto mínimo y en tiza; subtítulos pequeños en `src/Overlay.tsx`.

## Cuando llegue la voz
```bash
npm ci
python3 tools/sincronizar.py RUTA/AL/AUDIO   # crea public/voz.wav y src/tiempos.json (segundo exacto de cada palabra)
python3 tools/mezcla.py                      # voz + música + efectos → public/mezcla.wav
node tools/hoja.mjs out/hoja.png 0.3 S01 S08 # revisar fotogramas sueltos
node tools/render.mjs borrador               # out/mar_borrador.mp4
node tools/render.mjs final                  # out/mar_final.mp4
```
Nada lleva segundos escritos a mano: imágenes, subtítulos y efectos se enganchan a palabras (`cue('S05', 'pacífico')`), así que se recolocan solos.
Si en la grabación cambia alguna frase, hay que corregirla antes en `guion.json`. Sin audio, `sincronizar.py` estima los tiempos por sílabas.

## Qué hay en cada sitio
- `guion.json`: texto por escenas; `*así*` marca las palabras importantes.
- `src/scenes/toma.ts`: todo el vídeo. `_indico.ts` es el mapa del Índico con la ruta del barco; `_piezas.ts`, la bandera de Panamá, las columnas y las placas.
- `src/mapa.ts`: motor de mapas (`Mapa`, `vista` = cámara, `tiza` = texto sobre el mapa, `linea`, `nivel`, `pared` = corte vertical). 1 unidad = 1 grado.
- `src/nave.ts`: portacontenedores 3D (se ve diminuto, en la punta de la ruta).
- `src/datos.ts`: carga mapas, alturas y geoide. `src/engine.tsx`, `kit.ts`: motor y utilidades.
- `src/Overlay.tsx`: subtítulos y notas.
- `tools/datos.py`: prepara el geoide y las costas. `tools/mapas.py`: hornea los mapas de satélite con relieve (`public/datos/`). Procedencia en `public/CREDITOS.md`.

## Cuidado con los datos
- El hueco del Índico: −106 m respecto al nivel de referencia (elipsoide). El relieve está muy exagerado, y se avisa en pantalla.
- La causa sigue en debate: por eso el guion dice «apunta a» y «habría hecho».
- Los 20 cm entre el Pacífico y el Caribe son una media.

**Globo**: `Mapa.globo(k, lat, lon)` curva el mapa plano en una esfera (con halo de atmósfera). El viaje es una ruta discontinua con un barco 3D diminuto en la punta (`K.marca`, `ESLORA`), con el mundo visto desde arriba. Todo lo más a escala posible. Referencia de estilo: los reels del canal (globo Blue Marble, relieve contenido, sin desenfoque de maqueta).

En S04 el globo se deforma hasta el geoide EGM96 exagerado ×10.000 (`papa` en `mapa.ts`).

**Ritmo**: las escenas mandan. `audio/pausas.json` dice cuánto aire necesita cada escena tras cada frase; `python3 tools/pausar.py` abre la voz original en sus silencios y reescribe `public/voz.wav` y `src/tiempos.json`; después `python3 tools/mezcla.py`.

**Luz** (`mapa.ts`): la luz usa un relieve más marcado que la forma (`rs`), con sombras arrojadas (`sombra`), oclusión ambiental del terreno (`oclu`) y agua con rizado, brillo de sol y plataforma costera; así hay volumen sin exagerar el mapa.

**Una sola toma** (`src/scenes/toma.ts`): todo el vídeo es un único globo. No hay escenas: la cámara, la altura del mar, los cortes y los continentes son pistas continuas (`_pista.ts`) con puntos colocados por palabra. Los cortes (`corta` + `pared`) se abren en la propia esfera y las placas de hace 120 millones de años giran en el sombreador del globo (`placas` en `_piezas.ts`).


## Aspecto del mapa
Foto aérea, como la referencia de América del Sur que pasó Geomat (y como `mapa-realista/` de la rama de los desiertos). `tools/mapas.py` calcula en la propia textura la luz, la oclusión y la sombra de las cordilleras a varias escalas en kilómetros, y pasa el mar a azul acero; el shader del globo ya no añade sombras de relieve. Necesita `opencv-python-headless`.

## Movimiento
Las pistas de cámara se redondean con `suave()` y los viajes empiezan en la frase anterior. `engine.tsx` añade desenfoque de movimiento a partir de la cámara y del giro del globo (`OBTURADOR`).
