# Top 10 de densidad: «el trozo de suelo que te toca»
Segunda forma de contar el mismo top 10 que `densidad-top10-video/`. Un cuadrado de luz enseña los m² que tocarían a cada persona en cada país, sobre un campo de fútbol real: el del Stade Louis-II de Mónaco.

Lado del cuadrado = 1000 / √densidad. Mundo 126 m · Mauricio 40,1 (el área grande mide 40,3) · Singapur 11,0 (punto de penalti, 11) · Mónaco 7,3 (la portería mide 7,32). Campo de 105 × 68 m: 132 personas a la densidad de Mónaco.

- `src/prepara.py` y `src/gente.py`: hornean la escena en `cache/`. Necesitan el `cache/` de `../densidad-top10-video` (satélite, relieve, edificios).
- `src/motor.py`: motor; `src/video.py`: guion, cámara y letras. Hoja de muestra: `python3 src/video.py hoja out/hoja.jpg 2 9.5 44`. Avisa con «FUERA» si un texto sale de la zona segura.
- Ligera: `tools/render.sh publicar/cancha_densidad_ligera.mp4`. Final: `ESC=1 FPS=60 CRF=18 tools/render.sh publicar/cancha_densidad.mp4`.
