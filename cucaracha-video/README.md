# La cucaracha cuando prendes la luz (aura farming)

Vertical de 38,5 s en 2D. La cocina «de verdad» va en color plano y con la persona dibujada mal a propósito; lo que vive la cucaracha va en tinta de manga, con el rojo como acento. Para la chancla con una mano, sale andando del insecticida, sobrevive al meteorito y cruza las eras. En el silencio alguien ruega «que no vuele…» y en la segunda caída vuela. El final apaga la luz y enlaza con el principio.

- **Música:** «MONTAGEM SETHRON (Alt Version Super Slowed)», SASORIIXPP, DJ Javi26 y Zhanbxqq; archivo que mandó el usuario, del segundo 15,657 al 54,18. No se guarda aquí porque no es nuestra.
- **Ritmo:** 91,9 pulsos por minuto; `src/planos.js` está escrito en pulsos (primera caída en el 8, silencio en el 40, segunda caída en el 43).
- **Referencia de estilo:** la guía de @0pscur (`guia-estilo-0pscur/`, rama `claude/brave-einstein-o3lpql`). Todos los dibujos son propios, hechos por código en Canvas 2D.
- `src/tinta.js`: línea de grosor variable, planos, rayados. `src/heroe.js`: la guerrera de frente, de perfil y con alas. `src/cosas.js`: cocina, persona, chancla, aura, dinosaurios, eras. `src/video.js`: montaje y papel.

```
npm install
tools/pulsos.sh hoja.jpg 300 6 8.3 24 44                      # cuadros sueltos por pulsos (MARCO=1 pinta la zona segura)
tools/render.sh out/ligera 540 30 2 12                        # versión ligera, menos de un minuto
tools/render.sh out/final 1080 60 1.5 10                      # versión final
tools/une.sh out/ligera cancion.m4a out/cucaracha_ligera.mp4 23
```
