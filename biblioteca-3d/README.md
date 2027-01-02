# Biblioteca 3D

Todo lo reutilizable de los vídeos, en una sola carpeta: modelos 3D, personajes, escenarios, mapas, motores de mapa y texturas. Antes de modelar o dibujar algo, mirar aquí.

![Modelos y personajes](miniaturas/catalogo_modelos.jpg)
![Escenarios](miniaturas/catalogo_escenarios.jpg)

| Carpeta | Qué hay |
|---|---|
| `modelos/` | Animales, barcos, edificios, militar y objetos, en GLB. Medidas y animaciones de cada uno, en [`CATALOGO.md`](CATALOGO.md) |
| `personajes/` | Niño y papá (GLB, con «andar» y «sentado»); `el.vrm` y `ella.vrm`, los chicos anime; `movimientos_mixamo.glb`, los gestos de andar y respirar que usan |
| `escenarios/` | Calles, cuartos, andén, muelle, azotea, colinas, esclusas… enteros, en GLB |
| `mapas/motores/` | Diez motores de mapa listos para copiar: ver [su guía](mapas/motores/README.md) |
| `mapas/imagenes/` | Mapas ya hechos (mundo 8K, zonas, de noche, antiguo), relieves y banderas: ver [su guía](mapas/imagenes/README.md) |
| `texturas/materiales/` | Hierba, hojas, hormigón, roca, suelo y ondas de agua |
| `codigo/` | El código original de cada modelo, para cambiar formas o recuperar lo que un GLB no guarda |
| `VIDEOS.md` | En qué rama está cada vídeo y cómo traer su carpeta |
| `CREDITOS.md` | Procedencia y licencias: qué hay que citar |

## Cómo usar un modelo

**three.js / Remotion**: copiar el archivo a `public/` y

```js
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
const {scene, animations} = await new GLTFLoader().loadAsync(staticFile('perro_kangal.glb'));
const mezcla = new THREE.AnimationMixer(scene); mezcla.clipAction(animations.find(a => a.name === 'andar')).play();
mezcla.setTime(frame / fps);      // en vídeo, el tiempo se pone a mano en cada cuadro
```

**Blender**: `bpy.ops.import_scene.gltf(filepath='…/perro_kangal.glb')`, o Archivo → Importar → glTF.

**Motores de mapa en Python**: llevan sus propios barcos (`codigo/mallas/`). Para meter un GLB: `trimesh.load('petrolero.glb', force='mesh')` da vértices y caras.

- El eje Y va hacia arriba. Los barcos de Python, los militares, los animales y las personas de Blender miran a +X; el capibara, el caimán y los modelos de three.js, a +Z.
- «Andar» y «galope» son en el sitio: hay que avanzar el modelo. Perro y lobos: unos 0,74 m/s × su tamaño al andar.
- En los escenarios, la ciudad del fondo está a unos 90 m: la foto del catálogo dice dónde poner la cámara (`herramientas/vistas.mjs`).

## Qué pierde un GLB

Guarda forma, color, huesos y animación, pero no los sombreadores. Se quedan en `codigo/`:

- lluvia, cielos, halos y luces de los escenarios (hay que poner luz propia);
- el trazo anime (sombra en dos tonos y contorno): aquí los materiales son corrientes;
- el pelo fino: en animales y capuchas son mechones planos, bien a media distancia. Para primeros planos, `codigo/blender/guardian` y `codigo/aura`;
- músculos que se marcan al correr y piel mojada.

## Añadir algo nuevo

1. Guardar el GLB en su carpeta, o añadir una línea a `herramientas/escenas.js` (three.js) o `herramientas/exporta_blender.py` (Blender).
2. Poner su ficha en `herramientas/fichas.py` y su procedencia en `CREDITOS.md`.
3. `npm i && npm run miniaturas && npm run catalogo`, y mirar la miniatura.

| Programa | Qué saca |
|---|---|
| `node herramientas/exporta_escenas.mjs [filtro]` | Todo lo de three.js |
| `python herramientas/exporta_mallas.py` | Barcos, nao, lingotes, barriles, Burj Khalifa (`pip install numpy pygltflib`) |
| `python herramientas/exporta_blender.py todos` | Lo de Blender (Python 3.11, `pip install bpy==4.5.* scipy scikit-image`) |
| `python herramientas/exporta_aura.py` | Capibara, caimán y naranja |
