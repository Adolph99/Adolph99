# El mar no es plano
Reel vertical (1080×1920, 30 fps, ~77 s) sobre por qué el mar está más alto en unos sitios que en otros. Mezcla 3D (barco, globo con datos reales, Panamá, Tierra abierta), 2,5D (cortes del mar, mapa de papel) y 2D (personaje, pizarra, bocadillo).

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
- `src/scenes/S01…S13.ts`: una escena por archivo. `_abordo.ts` y `_corte.ts` son decorados compartidos.
- `src/engine.tsx`, `kit.ts`, `mar.ts`, `stick.ts`: motor, materiales, piezas del mar y personaje.
- `src/Overlay.tsx`: subtítulos y notas.
- `tools/datos.py`: prepara el geoide y las costas. Procedencia en `public/CREDITOS.md`.

## Cuidado con los datos
- El hueco del Índico: −106 m respecto al nivel de referencia (elipsoide). El relieve está muy exagerado, y se avisa en pantalla.
- La causa sigue en debate: por eso el guion dice «apunta a» y «habría hecho».
- Los 20 cm entre el Pacífico y el Caribe son una media.
