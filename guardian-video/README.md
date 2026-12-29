# El guardián (niño, perro y lobos)

Vertical 9:16, 24 fps, 52,8 s. Render 3D con Blender (Cycles, `pip install bpy`), pelo real por hebras y acabado en numpy/OpenCV. Sin diálogos.

- `src/animal.py`: perro (kangal con collar de púas) y lobos, con esqueleto, posturas y andares. `src/persona.py`: niño y papá. `src/mundo.py`: nieve, pinos, cabaña y luces.
- `src/planos.py`: los 18 planos. `src/planos_lista.py`: sus duraciones. `src/render.py`: cuadros EXR con profundidad.
- `src/post.py`: niebla, copos, vaho, ojos, color, textos e intermedios de los planos lentos. `src/sonido.py`: mezcla. `src/une.py`: vídeo.
- Sonido CC0 de opengameart.org: `fall-of-nightmares-epic-orchestral`, `emotional-piano-0`, `wind1` y los efectos de los otros vídeos. Aullidos, gruñidos, ladridos, pasos y latido son síntesis propia.

```
pip install bpy scikit-image scipy opencv-python-headless OpenEXR pillow
sh tools_ligera.sh            # versión ligera 540×960 en out/guardian_ligera.mp4
./tools_pre.sh hoja.jpg 05:20,65 10:40     # cuadros sueltos de prueba
```

## Ambiente

`penumbra` en `src/post.py` oscurece cielo, bosque y nieve vacía y deja la luz en los personajes. Es acabado: se cambia sin volver a renderizar (`python src/post.py cache/lig2/NN`).

## Música

`CANCION=archivo [CAE=segundo] python src/sonido.py out/mezcla.wav` pone una canción y cuadra su golpe con el choque (22,3 s); `SIN_MUSICA=1` deja solo efectos.

La que eligió el usuario es «Memory Reboot (Slowed)» de VØJ y Narvent; el archivo no se guarda en el repositorio. Se montó con `CANCION=archivo CAE=173.09 TONO=-1.7` (`TONO` baja el piano del final al tono de la canción).

## Marcha y músculos

- `src/musculo.py`: 21 músculos por lado (22 en el perro) como claves de forma. Cada uno se contrae según lo que se acorta entre sus dos anclajes y la carga de la pata, con rebote de la carne y respiración (`p['aire'] = 0` en los muertos).
- `src/animal.py`: `pata`, `patas`, `andar` (secuencia lateral, omóplato móvil) y `galope`.
- `python src/andares.py perro|negro|gris andar|galope carpeta ancho muestras a:b:paso lado|tres|frente|sinpelo`: prueba en cinta; imprime si alguna pata no llega al suelo.
