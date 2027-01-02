# ¿De qué está hecho el núcleo y por qué no se acaba el magma?
Vertical 9:16. Responde a un comentario de un seguidor. Una toma sobre la Tierra real abierta en corte (Hawái – dorsal del Pacífico – Andes), entre dos planos de un lago de lava; el último cuadro enlaza con el primero. Datos y bibliografía: `FUENTES.md`.

```
apt-get update && apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libegl-dev && pip install moderngl opencv-python-headless scipy pillow
src/baja.sh && (cd src && python3 hornea.py)          # texturas -> cache/ (no va en git)
python3 src/video.py plan                             # instantes y subtítulos
MARCO=1 tools/ver.sh out/h 360 5 24 57 80             # hojas de cuadros; avisa de textos fuera de la zona segura
python3 tools/mezcla.py && tools/render.sh publicar/nucleo_magma_ligera.mp4 540 30 1.25 1 20    # ligera (unos 6 min)
SEGUIR=1 TRAMOS=32 tools/render.sh out/final.mp4 1080 60 1.25 1 17   # final (1 h 43 min con 4 núcleos)
ffmpeg -i out/final.mp4 -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -c:a copy -movflags +faststart publicar/nucleo_magma_final_menos_peso.mp4
```
- Voz: sin ella los tiempos se estiman por sílabas. Con ella, `public/voz.wav`, `python3 tools/palabras.py carpeta_del_modelo` (modelo `sherpa-onnx-nemo-fast-conformer-ctc-es-1424`) escribe `datos/palabras.json` y todo se recoloca.
- `src/tierra.glsl`: globo con relieve, cuña y paredes (núcleo, manto, placas, magma). `src/lava.glsl`: lago de lava y hierro líquido. `src/escenas.py`: cámara e instantes. `src/video.py`: rótulos y render. El motor viene de `escudo-video`.
- Imagen: `src/costra.glsl` calcula el mapa de alturas del lago (placas con canto biselado y cuerdas) y `lava.glsl` lo recorre para dar relieve, sombras suaves y luz de las grietas. En `tierra.glsl`: materiales físicos (`ggx`, `ent`), sombra suave del hueco (`somb`), granos de peridotita con refracción, agua con transmisión (`agua`) y el hueco que deja el manto (`vidrio`, `techo`, `bola`). `src/foco.glsl`: desenfoque por profundidad. Partículas en `escenas.py` (`pavesas`, `particulas`). Resplandor y color en `revelado.glsl`.
- No cambiar nada de `src/` mientras `render.sh` trabaja: cada tramo vuelve a leer el código.
- La final en máxima calidad (`publicar/nucleo_magma_final.mp4`, 190 MB) no va en git porque pasa del límite de GitHub; la copia de menos peso (63 MB) sí.
